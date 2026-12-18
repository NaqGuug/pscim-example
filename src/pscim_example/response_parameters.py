from collections.abc import Set as AbstractSet
from typing import Any, Literal

from pydantic import (
    BaseModel,
    field_validator,
)

type IncExDict = dict[str, Literal[True] | "IncExDict"]
# TODO: Named tuple
type AttributeNotation = tuple[str, str | None, str | None]


# https://datatracker.ietf.org/doc/html/rfc7644#section-3.9
class ResponseParameters(BaseModel):
    """RFC 7644 section 3.9 parameters to include/exclude fields."""
    params: list[str]
    mode: Literal["include", "exclude"]

    @field_validator("params", mode="before")
    @classmethod
    def to_list(cls, value: Any) -> Any:
        if isinstance(value, str):
            return [v.strip() for v in value.lower().split(",") if v.strip()]
        return value

    def to_attribute_set(
        self,
        direct_attributes: AbstractSet[str],
        ignore_schema: str | None = None
    ) -> frozenset[AttributeNotation]:
        param_set: set[AttributeNotation] = set[AttributeNotation]()
        for param in self.params:
            if param in direct_attributes:
                param_set.add((param, None, None))
                continue

            extension, _, field = param.rpartition(":")
            attr, _, subattr = field.partition(".")
            extension = extension if extension != ignore_schema else None
            if extension and not attr:
                raise ValueError(f"Attribute missing from {param}")
            subattr = subattr or None
            param_set.add((
                extension or attr,
                attr if extension else subattr,
                subattr if extension else None
            ))
        return frozenset(param_set)
