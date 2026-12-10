from typing import Any, Literal

from pydantic import (
    BaseModel,
    field_validator,
)

type IncExDict = dict[str, Literal[True] | "IncExDict"]
# TODO: Named tuple
type AttributeNotation = tuple[str, str | None]


# https://datatracker.ietf.org/doc/html/rfc7644#section-3.9
class ResponseParameters(BaseModel):
    """RFC 7644 section 3.9 parameters to include/exclude fields."""
    param: frozenset[AttributeNotation]
    mode: Literal["include", "exclude"]

    @field_validator("param", mode="before")
    @classmethod
    def to_tuple_set(cls, value: Any) -> Any:
        if isinstance(value, str):
            param_set: set[AttributeNotation] = set[AttributeNotation]()
            for v in value.lower().split(","):
                if stripped := v.strip():
                    attr, _, subattr = stripped.partition(".")
                    param_set.add((attr, subattr or None))
            return frozenset(param_set)
        return value
