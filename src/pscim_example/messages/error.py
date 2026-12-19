from enum import StrEnum

from .message import Message


# https://datatracker.ietf.org/doc/html/rfc7644#section-3.12
class ScimType(StrEnum):
    INVALID_FILTER = "invalidFilter"
    TOO_MANY = "tooMany"
    UNIQUENESS = "uniqueness"
    MUTABILITY = "mutability"
    INVALID_SYNTAX = "invalidSyntax"
    INVALID_PATH = "invalidPath"
    NO_TARGET = "noTarget"
    INVALID_VALUE = "invalidValue"
    INVALID_VERS = "invalidVers"
    SENSITIVE = "sensitive"


class Error(Message):
    __schema__ = "urn:ietf:params:scim:api:messages:2.0:Error"

    status: str | None = None
    """The HTTP status code expressed as a JSON string."""

    scim_type: ScimType | None = None
    """A SCIM detail error keyword."""

    detail: str | None = None
    """A detailed human-readable message."""
