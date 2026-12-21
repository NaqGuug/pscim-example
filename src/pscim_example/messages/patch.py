from enum import StrEnum
from typing import Any, Self

# from pydantic._internal._forward_ref import PydanticRecursiveRef
# from typing_extensions import TypeForm
from pydantic import Field, field_validator, model_validator

from pscim_example.attributes import Complex
from pscim_filter_parser import Filter, scim_path

from .message import Message


class Op(StrEnum):
    ADD = "add"
    REMOVE = "remove"
    REPLACE = "replace"


# class Operation[R: Resource](Complex):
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

    @property
    def path_ast(self) -> Filter | None:
        if self.path is None:
            return None
        return scim_path.parse_string(self.path, parse_all=True)[0]

    # TODO: Support generics when Pydantic supports TypeVarTuples
    # @classmethod
    # def __class_getitem__(
    #     cls,
    #     typevar_values: TypeForm[R] | tuple[TypeForm[R], ...]
    # ) -> type[BaseModel] | PydanticRecursiveRef:
    #     super_cls = super().__class_getitem__(typevar_values)
    #     if isinstance(super_cls, type) and issubclass(super_cls, BaseModel):
    #         print(super_cls.__pydantic_generic_metadata__)
    #     return super_cls


class PatchOp(Message):
    __schema__ = "urn:ietf:params:scim:api:messages:2.0:PatchOp"

    operations: list[Operation] = Field(..., fail_fast=True)
    """An array of one or more PATCH operations."""
