from enum import StrEnum
from typing import Any, Self

from pydantic import field_validator, model_validator

from pscim_example.resources import Complex

from .message import Message


class Op(StrEnum):
    ADD = "add"
    REMOVE = "remove"
    REPLACE = "replace"


class Operation(Complex):
    op: Op
    """Main operation"""

    path: str | None = None
    """A String containing an attribute path describing the target of the operation."""

    value: Any | None = None
    """The value path will be replaced with."""

    # Value is case-insensitive because of Microsoft Entra ID
    @field_validator("op", mode="before")
    @classmethod
    def case_insensitive_op(cls, value: Any) -> Any:
        if isinstance(value, str):
            return value.lower()
        return value

    @model_validator(mode="after")
    def check_path_requirement(self) -> Self:
        if self.op == Op.REMOVE and self.path is None:
            raise ValueError("Path is required for 'remove' operation.")
        return self


class PatchOp(Message):
    __schema__ = "urn:ietf:params:scim:api:messages:2.0:PatchOp"

    operations: list[Operation]
    """An array of one or more PATCH operations."""
