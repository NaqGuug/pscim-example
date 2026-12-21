from typing import Annotated

from pydantic import Field

from pscim_example import (
    URI,
    Mutability,
    Required,
)
from pscim_example.attributes import Complex, Extension


class Manager(Complex):
    value: Annotated[str | None, Required.TRUE] = None
    """The id of the SCIM resource representing the User's manager."""

    ref: URI | None = Field(None, alias="$ref")
    """The URI of the SCIM resource representing the User's manager."""

    display_name: Annotated[str | None, Mutability.READ_ONLY] = None
    """The displayName of the User's manager."""


class EnterpriseUser(Extension):
    __schema__ = "urn:ietf:params:scim:schemas:extension:enterprise:2.0:User"

    employee_number: str | None = None
    """Numeric or alphanumeric identifier assigned to a person."""

    cost_center: str | None = None
    """Identifies the name of a cost center."""

    organization: str | None = None
    """Identifies the name of an organization."""

    division: str | None = None
    """Identifies the name of a division."""

    department: str | None = None
    """Identifies the name of a department."""

    manager: Manager | None = None
    """The User's manager."""
