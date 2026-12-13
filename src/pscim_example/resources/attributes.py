from typing import Annotated, ClassVar

from pydantic import field_serializer, field_validator

from pscim_example import Returned
from pscim_example.base import SCIMBaseModel
from pscim_example.base_types import URN


class Complex(SCIMBaseModel):
    """Complex attribute type"""


class Extension(SCIMBaseModel):
    """Extension"""

    __schema__: ClassVar[URN]
    """Schema of the extension"""

    @classmethod
    def __pydantic_init_subclass__(cls, **_kwargs) -> None:
        if getattr(cls, "__schema__", None) is None:
            raise ValueError("Base schema not defined.")


class SCIMObjectBase(SCIMBaseModel):
    """Base for resources, messages and extensions."""

    __schema__: ClassVar[URN]
    """Main schema of the resource"""

    _schemas: ClassVar[frozenset[URN]]
    """List of schemas stored for serialisation"""

    _schemas_lower: ClassVar[frozenset[URN]]
    """Lowercased schemas list for validation."""

    schemas: Annotated[
        frozenset[URN],
        Returned.ALWAYS,
    ]
    """List of schemas"""

    @field_validator("schemas", mode="after")
    @classmethod
    def validate_and_populate_schemas(cls, value: frozenset[URN]) -> frozenset[URN]:
        if value != cls._schemas_lower:
            missing = cls._schemas_lower - value
            extra = value - cls._schemas_lower
            raise ValueError(f"Missing schemas: {missing}, extra schemas: {extra}")
        return cls._schemas

    @field_serializer("schemas", when_used="json")
    def sort_schemas(self, value: frozenset[str]) -> list[str]:
        return sorted(value)
