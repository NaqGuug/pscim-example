from datetime import datetime
from typing import (
    Annotated,
    Any,
    ClassVar,
    Self,
    get_args,
    get_origin,
)

from pydantic import Field, create_model
from typing_extensions import TypeForm

from pscim_example import (
    URI,
    URN,
    CaseExact,
    Mutability,
    Required,
    Returned,
    Uniqueness,
)
from pscim_example.attributes import Complex, Extension
from pscim_example.attributes.scim_object import SCIMObjectBase


class Mandatory[T: Extension]:
    """Wrapper for marking extensions mandatory."""


type ExtensionType = Mandatory[Extension] | Extension


class Meta(Complex):
    resource_type: Annotated[
        str | None,
        CaseExact.TRUE,
        Mutability.READ_ONLY
    ] = None
    """The name of the resource type of the resource."""

    created: Annotated[datetime | None, Mutability.READ_ONLY] = None
    """The "DateTime" that the resource was added to the service provider."""

    last_modified: Annotated[datetime | None, Mutability.READ_ONLY] = None
    """The most recent DateTime that the details of this resource were updated at the service provider."""

    location: Annotated[URI | None, Mutability.READ_ONLY] = None
    """The URI of the resource being returned."""

    version: Annotated[
        str | None,
        CaseExact.TRUE,
        Mutability.READ_ONLY
    ] = None
    """The version of the resource being returned."""


# TODO: Resource[Extension] is not a valid type. Support it
class Resource(SCIMObjectBase):
    """Base model for resources"""

    _extended_classes: ClassVar[
        dict[
            frozenset[TypeForm[ExtensionType]],
            type[Self]
        ]
    ]
    """Cache for extended classes"""

    id: Annotated[
        str | None,
        CaseExact.TRUE,
        Mutability.READ_ONLY,
        Returned.ALWAYS,
        Uniqueness.GLOBAL  # Or server
    ] = None
    """A unique identifier for a SCIM resource as defined by the service provider."""

    external_id: Annotated[str | None, CaseExact.TRUE] = None
    """A String that is an identifier for the resource as defined by the provisioning client."""

    meta: Annotated[Meta | None, Mutability.READ_ONLY] = None
    """A complex attribute containing resource metadata."""

    @classmethod
    def __pydantic_init_subclass__(cls, **_kwargs) -> None:
        if not hasattr(cls, "__schema__"):
            raise ValueError("Base schema not defined.")

        schemas: set[URN] = {
            fc.base_type.__schema__
            for fc in cls._field_cache.values()
            if issubclass(fc.base_type, Extension)
        }
        schemas.add(cls.__schema__)

        cls._schemas = frozenset(schemas)
        cls._schemas_lower = frozenset(s.lower() for s in schemas)

        cls._extended_classes = {}

    def __getitem__(self, key: str | type[Extension]) -> Any:
        if isinstance(key, str):
            return super().__getitem__(key)
        return super().__getitem__(key.__schema__)

    def __setitem__(self, key: str | type[Extension], value: Any) -> None:
        if isinstance(key, str):
            return super().__setitem__(key, value)
        return super().__setitem__(key.__schema__, value)

    def __delitem__(self, key: str | type[Extension]) -> None:
        if isinstance(key, str):
            return super().__delitem__(key)
        return super().__delitem__(key.__schema__)

    @classmethod
    def __class_getitem__(
        cls, typevar_values: TypeForm[ExtensionType] | tuple[TypeForm[ExtensionType], ...]
    ) -> type[Self]:
        extensions = (
            (typevar_values,)
            if not isinstance(typevar_values, tuple)
            else typevar_values
        )

        # Cache lookup
        cache_key = frozenset(extensions)
        ext_cached = cls._extended_classes.get(cache_key)
        if ext_cached is not None:
            return ext_cached

        # Create new model
        fields: dict[str, Any] = {}
        class_name: str = cls.__name__

        for extension in extensions:
            is_required: bool = False
            if get_origin(extension) is Mandatory:
                extension = get_args(extension)[0]
                is_required = True

            if not (
                isinstance(extension, type)
                and issubclass(extension, Extension)
            ):
                raise TypeError(f"{extension} is not an extension.")

            extension_optional: Any = extension | None
            extension_annotation: Any = (
                Annotated[extension_optional, Required.TRUE]
                if is_required
                else extension_optional
            )

            fields[extension.__schema__.lower()] = (
                extension_annotation,
                Field(
                    default=None,
                    validation_alias=extension.__schema__.lower(),
                    serialization_alias=extension.__schema__
                )
            )

            class_name += "_" + extension.__name__
            if is_required:
                class_name += "Req"

        extended_class = create_model(
            class_name,
            __base__=cls,
            **fields
        )
        cls._extended_classes[cache_key] = extended_class

        return extended_class
