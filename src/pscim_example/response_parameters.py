from typing import Any, Literal

from pydantic import (
    BaseModel,
    field_validator,
)

type IncExDict = dict[str, Literal[True] | "IncExDict"]


# https://datatracker.ietf.org/doc/html/rfc7644#section-3.9
class ResponseParameters(BaseModel):
    """RFC 7644 section 3.9 parameters to include/exclude fields."""
    param: list[str]
    mode: Literal["include", "exclude"] = "include"

    @field_validator("param", mode="before")
    @classmethod
    def to_list(cls, value: Any) -> Any:
        if isinstance(value, str):
            return [v.strip() for v in value.lower().split(",") if v.strip()]
        return value

    @classmethod
    def update_fields(cls, target: IncExDict, additions: IncExDict) -> None:
        for key, value in additions.items():
            if value is True or target.get(key) is True:
                target[key] = True
            else:
                children = target.setdefault(key, {})
                cls.update_fields(children, value)  # ty: ignore[invalid-argument-type]

    @classmethod
    def delete_fields(cls, target: IncExDict, deletions: IncExDict) -> None:
        for key, value in deletions.items():
            if key not in target:
                continue

            if value is True:
                del target[key]
            elif isinstance(value, dict) and isinstance(target[key], dict):
                cls.delete_fields(target[key], value)  # ty: ignore[invalid-argument-type]
                if not target[key]:
                    del target[key]
