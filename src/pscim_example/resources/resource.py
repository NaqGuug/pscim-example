from datetime import datetime
from typing import Annotated

from pscim_example import (
    URI,
    URN,
    CaseExact,
    Mutability,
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
    # TODO: __class_getitem__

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
