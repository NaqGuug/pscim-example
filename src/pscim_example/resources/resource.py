from datetime import datetime
from typing import Annotated, ClassVar

from pydantic import field_validator

from pscim_example import (
    URI,
    CaseExact,
    Mutability,
    Returned,
    SCIMBaseModel,
    Uniqueness,
)
from pscim_example.base_types import URN
from pscim_example.resources import ComplexAttribute


class Meta(ComplexAttribute):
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


class Resource(SCIMBaseModel):
    """Base model for resources"""

    __schema__: ClassVar[URI]
    """Main schema of the resource"""

    schemas: Annotated[
        list[URN],
        Returned.ALWAYS,
    ]
    """List of schemas"""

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

    @field_validator("schemas", mode="after")
    @classmethod
    def validate_and_populate_schemas(cls, value: list[URI]) -> list[URI]:
        # TODO: Inclue extensions.
        # Probably cache in __pydantic_on_complete__
        if getattr(cls, "__schema__", None) is None:
            raise ValueError("Base schema not defined.")
        if cls.__schema__.lower() not in value:
            raise ValueError("Base schema missing.")
        return [cls.__schema__]
