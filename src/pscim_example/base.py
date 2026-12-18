import warnings
from collections.abc import Callable
from types import UnionType
from typing import (
    Annotated,
    Any,
    ClassVar,
    Literal,
    Self,
    TypeAliasType,
    Union,
    get_args,
    get_origin,
)

from pydantic import (
    AliasGenerator,
    BaseModel,
    ConfigDict,
    SerializationInfo,
    SerializerFunctionWrapHandler,
    ValidationInfo,
    model_serializer,
    model_validator,
)
from pydantic.config import ExtraValues
from pydantic.main import IncEx

from pscim_example.caches import (
    CharacteristicCache,
    FieldCache,
    MutabilityCache,
    ResponseParametersCache,
    ReturnedCache,
)
from pscim_example.characteristics import (
    ExchangeDirection,
    Mutability,
    Required,
    Returned,
)
from pscim_example.response_parameters import (
    AttributeNotation,
    IncExDict,
    ResponseParameters,
)


def snake_to_camel(string: str) -> str:
    if not string:
        return string
    words = string.split("_")
    return words[0].lower() + "".join(word.capitalize() for word in words[1:])


class SCIMBaseModel(BaseModel):
    """Base model for SCIM data"""

    model_config = ConfigDict(
        extra="forbid",
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
        alias_generator=AliasGenerator(
            validation_alias=lambda s: s.replace("_", "").lower(),
            serialization_alias=snake_to_camel,
        ),
        use_attribute_docstrings=True,
        allow_inf_nan=False,
    )

    _field_cache: ClassVar[dict[str, FieldCache]]
    """Validation alias -> Field info"""
    _characteristic_cache: ClassVar[CharacteristicCache]
    """Cache for characteristics"""
    _response_parameters_cache: ClassVar[ResponseParametersCache]
    """Cache for handling response parameters"""

    @classmethod
    def __pydantic_on_complete__(cls) -> None:
        field_cache: dict[str, FieldCache] = {}

        # Mutability
        read_only: set[str] = set[str]()
        immutable: set[str] = set[str]()

        # Returned
        always: set[str] = set[str]()
        never: set[str] = set[str]()
        request: set[str] = set[str]()

        # Required
        required: set[str] = set[str]()

        # Response parameters
        always_res: set[AttributeNotation] = set[AttributeNotation]()
        never_res: set[AttributeNotation] = set[AttributeNotation]()
        request_res: set[AttributeNotation] = set[AttributeNotation]()

        for field_name, field_info in cls.model_fields.items():
            assert isinstance(field_info.validation_alias, str), "Validation alias must be string."

            # Get field base type
            # FIXME: This doesn't handle all possbile cases, like nested alias types.
            # We are just assuming the fields are annotated in certain way.
            field_type = field_info.annotation
            if get_origin(field_type) in (Union, UnionType):
                field_type = get_args(field_type)[0]
            is_multivalued = get_origin(field_type) in (list, tuple, set, frozenset)
            base_type = get_args(field_type)[0] if is_multivalued else field_type
            base_type = base_type.__value__ if isinstance(base_type, TypeAliasType) else base_type
            base_type = get_args(base_type)[0] if get_origin(base_type) is Annotated else base_type
            assert isinstance(base_type, type), "Field base type is not type. Fix me!"

            # Field cache
            field_cache[field_info.validation_alias] = FieldCache(
                field_name=field_name,
                base_type=base_type,
                is_multivalued=is_multivalued,
            )

            # Characteristics cache
            alias = field_info.serialization_alias
            metadata = field_info.metadata
            assert alias is not None

            if Mutability.READ_ONLY in metadata:
                read_only.add(alias)
            elif Mutability.IMMUTABLE in metadata:
                immutable.add(alias)

            if Returned.NEVER in metadata:
                never.add(alias)
                never_res.add((field_info.validation_alias, None, None))
            elif Returned.REQUEST in metadata:
                request.add(alias)
                request_res.add((field_info.validation_alias, None, None))
            elif Returned.ALWAYS in metadata:
                always.add(alias)
                always_res.add((field_info.validation_alias, None, None))
            if issubclass(base_type, SCIMBaseModel):
                child_cache = base_type._response_parameters_cache
                if child_cache.always:
                    always_res |= {(field_info.validation_alias, cc[0], cc[1]) for cc in child_cache.always}
                if child_cache.never:
                    never_res |= {(field_info.validation_alias, cc[0], cc[1]) for cc in child_cache.never}
                if child_cache.request:
                    request_res |= {(field_info.validation_alias, cc[0], cc[1]) for cc in child_cache.request}

            if Required.TRUE in metadata:
                required.add(alias)

        cls._field_cache = field_cache
        cls._characteristic_cache = CharacteristicCache(
            mutability=MutabilityCache(
                read_only=frozenset(read_only),
                immutable=frozenset(immutable)
            ),
            required=frozenset(required),
            returned=ReturnedCache(
                always=frozenset(always),
                never=frozenset(never),
                request=frozenset(request)
            )
        )
        cls._response_parameters_cache = ResponseParametersCache(
            always=frozenset(always_res),
            never=frozenset(never_res),
            request=frozenset(request_res)
        )

    def __getitem__(self, key: str) -> Any:
        key_lower = key.lower()
        if key_lower in self._field_cache:
            return getattr(self, self._field_cache[key_lower].field_name)

        extension, _, field = key_lower.rpartition(":")
        attr, _, subattr = field.partition(".")

        value: Any = self
        if extension:
            schema: str | None = getattr(self, "__schema__", None)
            if schema is None or extension != schema.lower():
                value = getattr(self, extension)

        if attr not in value._field_cache:
            raise KeyError(f"Invalid key: '{attr}'")
        value = getattr(value, value._field_cache[attr].field_name)

        if subattr:
            if not issubclass(type(value), SCIMBaseModel):
                raise KeyError(f"'{attr}' is not complex")
            value = getattr(value, value._field_cache[subattr].field_name)

        return value

    def __setitem__(self, key: str, value: Any) -> None:
        key_lower = key.lower()
        obj: SCIMBaseModel = self
        final_attr: str

        if key_lower in self._field_cache:
            final_attr = key_lower
        else:
            extension, _, field = key_lower.rpartition(":")
            attr, _, subattr = field.partition(".")
            final_attr = attr

            if extension:
                schema: str | None = getattr(self, "__schema__", None)
                if schema is None or extension != schema.lower():
                    obj = getattr(self, extension)
            if subattr:
                if attr not in obj._field_cache:
                    raise KeyError(f"Invalid key: '{attr}'")
                obj = getattr(obj, obj._field_cache[attr].field_name)
                final_attr = subattr

            if not issubclass(type(obj), SCIMBaseModel):
                raise KeyError(f"'{attr}' is not complex")
            elif final_attr not in obj._field_cache:
                raise KeyError(f"Invalid key: '{final_attr}'")

        cache = obj._field_cache[final_attr]
        if type(value) is not cache.base_type:
            raise ValueError(f"Expected value of type {cache.base_type}")

        setattr(obj, cache.field_name, value)

    def __delitem__(self, key: str) -> None:
        key_lower = key.lower()
        obj: SCIMBaseModel = self
        final_attr: str

        if key_lower in self._field_cache:
            final_attr = key_lower
        else:
            extension, _, field = key_lower.rpartition(":")
            attr, _, subattr = field.partition(".")
            final_attr = attr

            if extension:
                schema: str | None = getattr(self, "__schema__", None)
                if schema is None or extension != schema.lower():
                    obj = getattr(self, extension)
            if subattr:
                if attr not in obj._field_cache:
                    raise KeyError(f"Invalid key: '{attr}'")
                obj = getattr(obj, obj._field_cache[attr].field_name)
                final_attr = subattr

            if not issubclass(type(obj), SCIMBaseModel):
                raise KeyError(f"'{attr}' is not complex")
            elif final_attr not in obj._field_cache:
                raise KeyError(f"Invalid key: '{final_attr}'")

        setattr(obj, obj._field_cache[final_attr].field_name, None)

    @classmethod
    def _response_params_to_inc_ex(
        cls,
        response_parameters: ResponseParameters | None
    ) -> tuple[IncExDict | None, IncExDict | None]:
        def _set_to_inc_ex(inc_ex_set: frozenset[AttributeNotation]) -> IncExDict:
            inc_ex_filter: IncExDict = {}
            for parts in inc_ex_set:
                parts = [part for part in reversed(parts) if part is not None]
                current_model: type[SCIMBaseModel] = cls
                current_filter: IncExDict = inc_ex_filter
                while True:
                    field = parts.pop()

                    if field not in current_model._field_cache:
                        raise ValueError(f"Field '{field}' doesn't exist.")

                    field_cache = current_model._field_cache[field]
                    field_name = field_cache.field_name
                    field_type = field_cache.base_type
                    is_multivalued = field_cache.is_multivalued

                    if not parts:
                        current_filter[field_name] = True
                        break
                    if current_filter.get(field_name) is True:
                        break

                    if not issubclass(field_type, SCIMBaseModel):
                        raise TypeError(f"Field '{field}' is not complex or extension.")
                    current_model = field_type
                    current_filter = current_filter.setdefault(field_name, {})  # ty: ignore[invalid-assignment]
                    if is_multivalued:
                        current_filter = current_filter.setdefault("__all__", {})  # ty: ignore[invalid-assignment]

            return inc_ex_filter

        response_cache = cls._response_parameters_cache
        if response_parameters is None:
            return None, _set_to_inc_ex(response_cache.never | response_cache.request)

        include_incex: IncExDict | None = None
        exclude_incex: IncExDict | None = None
        schema: str | None = getattr(cls, "__schema__", None)
        schema = schema.lower() if isinstance(schema, str) else None
        param = response_parameters.to_attribute_set(cls._field_cache.keys(), schema)

        if response_parameters.mode == "include":
            include_incex = _set_to_inc_ex((param - response_cache.never) | response_cache.always)
            exclude_incex = _set_to_inc_ex(
                response_cache.never | (response_cache.request - param)
            )
        elif response_parameters.mode == "exclude":
            exclude_incex = _set_to_inc_ex(
                (response_cache.never | response_cache.request | param) - response_cache.always
            )

        return include_incex, exclude_incex

    @model_validator(mode="before")
    @classmethod
    def validate_characteristics(cls, data: Any, info: ValidationInfo) -> Any:
        # Normalise incoming fields for case insensitivity
        if not isinstance(data, dict):
            return data
        normalised_data = {key.lower(): value for key, value in data.items()}

        if not isinstance(info.context, dict):
            return normalised_data

        scim_direction = info.context.get("scim_direction", None)
        if scim_direction in (None, ExchangeDirection.NONE):
            return normalised_data

        if scim_direction == ExchangeDirection.REQUEST:
            for serialisation_alias in cls._characteristic_cache.mutability.read_only:
                normalised_data.pop(serialisation_alias.lower(), None)
            for serialisation_alias in cls._characteristic_cache.required:
                if normalised_data.get(serialisation_alias.lower(), None) is None:
                    raise ValueError(f"Field '{serialisation_alias}' is required.")
        elif scim_direction == ExchangeDirection.RESPONSE:
            for serialisation_alias in cls._characteristic_cache.returned.never:
                if normalised_data.get(serialisation_alias.lower(), None) is not None:
                    warnings.warn(
                        f"Field '{serialisation_alias}' with returned "
                        "characteristic 'never' has value.",
                        RuntimeWarning
                    )
            for serialisation_alias in cls._characteristic_cache.returned.always:
                if normalised_data.get(serialisation_alias.lower(), None) is None:
                    warnings.warn(
                        f"Field '{serialisation_alias}' with returned "
                        "characteristic 'always' doesn't have a value.",
                        RuntimeWarning
                    )

        return normalised_data

    @model_serializer(mode="wrap")
    def serialise_characteristics(
        self,
        handler: SerializerFunctionWrapHandler,
        info: SerializationInfo
    ) -> dict[str, Any]:
        serialised: dict[str, Any] = handler(self)

        if not isinstance(info.context, dict):
            return serialised

        scim_direction = info.context.get("scim_direction", None)
        if scim_direction in (None, ExchangeDirection.NONE):
            return serialised

        if scim_direction == ExchangeDirection.REQUEST:
            for serialisation_alias in self._characteristic_cache.mutability.read_only:
                if info.exclude_none:
                    serialised.pop(serialisation_alias, None)
                else:
                    serialised[serialisation_alias] = None
            for serialisation_alias in self._characteristic_cache.required:
                if serialised.get(serialisation_alias, None) is None:
                    raise ValueError(f"Field '{serialisation_alias}' is required.")

        return serialised

    def model_dump(
        self,
        scim_direction: ExchangeDirection | None = ExchangeDirection.NONE,
        response_parameters: ResponseParameters | None = None,
        *,
        mode: Literal['json', 'python'] | str = 'python',
        include: IncEx | None = None,
        exclude: IncEx | None = None,
        context: dict[str, Any] | None = None,
        by_alias: bool | None = None,
        exclude_unset: bool = False,
        exclude_defaults: bool = False,
        exclude_none: bool = False,
        exclude_computed_fields: bool = False,
        round_trip: bool = False,
        warnings: bool | Literal['none', 'warn', 'error'] = True,
        fallback: Callable[[Any], Any] | None = None,
        serialize_as_any: bool = False,
        polymorphic_serialization: bool | None = None,
    ) -> dict[str, Any]:
        if scim_direction is not None:
            context = context or {}
            context["scim_direction"] = scim_direction
            mode = "json"
            exclude_none = True
            include, exclude = self._response_params_to_inc_ex(response_parameters)
        return super().model_dump(
            mode=mode,
            include=include,
            exclude=exclude,
            context=context,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
            exclude_computed_fields=exclude_computed_fields,
            round_trip=round_trip,
            warnings=warnings,
            fallback=fallback,
            serialize_as_any=serialize_as_any,
            polymorphic_serialization=polymorphic_serialization
        )

    def model_dump_json(
        self,
        scim_direction: ExchangeDirection | None = ExchangeDirection.NONE,
        response_parameters: ResponseParameters | None = None,
        *,
        indent: int | None = None,
        ensure_ascii: bool = False,
        include: IncEx | None = None,
        exclude: IncEx | None = None,
        context: dict[str, Any] | None = None,
        by_alias: bool | None = None,
        exclude_unset: bool = False,
        exclude_defaults: bool = False,
        exclude_none: bool = False,
        exclude_computed_fields: bool = False,
        round_trip: bool = False,
        warnings: bool | Literal['none', 'warn', 'error'] = True,
        fallback: Callable[[Any], Any] | None = None,
        serialize_as_any: bool = False,
        polymorphic_serialization: bool | None = None,
    ) -> str:
        if scim_direction is not None:
            context = context or {}
            context["scim_direction"] = scim_direction
            exclude_none = True
            include, exclude = self._response_params_to_inc_ex(response_parameters)
        return super().model_dump_json(
            indent=indent,
            ensure_ascii=ensure_ascii,
            include=include,
            exclude=exclude,
            context=context,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
            exclude_computed_fields=exclude_computed_fields,
            round_trip=round_trip,
            warnings=warnings,
            fallback=fallback,
            serialize_as_any=serialize_as_any,
            polymorphic_serialization=polymorphic_serialization
        )

    @classmethod
    def model_validate(
        cls,
        obj: Any,
        scim_direction: ExchangeDirection | None = ExchangeDirection.NONE,
        *,
        strict: bool | None = None,
        extra: ExtraValues | None = None,
        from_attributes: bool | None = None,
        context: dict[str, Any] | None = None,
        by_alias: bool | None = None,
        by_name: bool | None = None,
    ) -> Self:
        if scim_direction is not None:
            context = context or {}
            context["scim_direction"] = scim_direction
            by_name = False
        return super().model_validate(
            obj=obj,
            strict=strict,
            extra=extra,
            from_attributes=from_attributes,
            context=context,
            by_alias=by_alias,
            by_name=by_name
        )

    @classmethod
    def model_validate_json(
        cls,
        json_data: str | bytes | bytearray,
        scim_direction: ExchangeDirection | None = ExchangeDirection.NONE,
        *,
        strict: bool | None = None,
        extra: ExtraValues | None = None,
        context: dict[str, Any] | None = None,
        by_alias: bool | None = None,
        by_name: bool | None = None,
    ) -> Self:
        if scim_direction is not None:
            context = context or {}
            context["scim_direction"] = scim_direction
            by_name = False
        return super().model_validate_json(
            json_data=json_data,
            strict=strict,
            extra=extra,
            context=context,
            by_alias=by_alias,
            by_name=by_name
        )
