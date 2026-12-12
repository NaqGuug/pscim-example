from datetime import datetime
from types import UnionType
from typing import (
    Annotated,
    Any,
    Self,
    Union,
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
from pscim_example.resources import Complex, Extension

from .attributes import SCIMObjectBase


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


class Resource(SCIMObjectBase):
    """Base model for resources"""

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
        if getattr(cls, "__schema__", None) is None:
            raise ValueError("Base schema not defined.")

        schemas: set[URN] = {
            fc.base_type.__schema__
            for fc in cls._field_cache.values()
            if issubclass(fc.base_type, Extension)
        }
        schemas.add(cls.__schema__)

        cls._schemas = frozenset(schemas)
        cls._schemas_lower = frozenset(s.lower() for s in schemas)

    @classmethod
    def __class_getitem__(
        cls, typevar_values: TypeForm[Extension | None] | tuple[TypeForm[Extension | None], ...]
    ) -> type[Self]:
        extensions = (
            (typevar_values,)
            if not isinstance(typevar_values, tuple)
            else typevar_values
        )
        fields: dict[str, Any] = {}
        class_name: str = cls.__name__

        for extension in extensions:
            is_required: bool = True
            if get_origin(extension) in (Union, UnionType):
                extension, *metadata = get_args(extension)
                if metadata != [type(None)]:
                    raise TypeError("Extension can only be unioned with None")
                is_required = False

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
                    alias=extension.__schema__.lower(),
                )
            )

            class_name += "_" + extension.__name__

        extended_class = create_model(
            class_name,
            __base__=cls,
            **fields
        )

        return extended_class
