import warnings
from collections.abc import Callable
from typing import Any, ClassVar, Literal, Self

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

from pscim_example.characteristics import (
    CharacteristicCache,
    ExchangeDirection,
    Mutability,
    MutabilityCache,
    Required,
    Returned,
    ReturnedCache,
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

    _validation_alias_cache: ClassVar[dict[str, str]]
    _characteristic_cache: ClassVar[CharacteristicCache]

    @classmethod
    def __pydantic_on_complete__(cls) -> None:
        # Validation alias -> field name
        validation_alias: dict[str, str] = {}

        # Mutability
        read_only: set[str] = set[str]()
        immutable: set[str] = set[str]()

        # Returned
        always: set[str] = set[str]()
        never: set[str] = set[str]()
        request: set[str] = set[str]()

        # Required
        required: set[str] = set[str]()

        for field_name, field_info in cls.model_fields.items():
            assert isinstance(field_info.validation_alias, str)
            validation_alias[field_info.validation_alias] = field_name

            alias = field_info.serialization_alias
            metadata = field_info.metadata
            assert alias is not None

            if Mutability.READ_ONLY in metadata:
                read_only.add(alias)
            elif Mutability.IMMUTABLE in metadata:
                immutable.add(alias)

            if Returned.ALWAYS in metadata:
                always.add(alias)
            elif Returned.NEVER in metadata:
                never.add(alias)
            elif Returned.REQUEST in metadata:
                request.add(alias)

            if Required.TRUE in metadata:
                required.add(alias)

        cls._validation_alias_cache = validation_alias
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
        elif scim_direction == ExchangeDirection.RESPONSE:
            # TODO: Always and Never manually, include and exclud by Pydantic
            pass

        return serialised

    def model_dump(
        self,
        scim_direction: ExchangeDirection | None = ExchangeDirection.NONE,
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
