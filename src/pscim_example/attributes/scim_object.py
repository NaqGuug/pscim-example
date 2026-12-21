from typing import Annotated, ClassVar

from pydantic import field_serializer, field_validator

from pscim_example.base import SCIMBaseModel
from pscim_example.base_types import URN
from pscim_example.characteristics import Returned


class SCIMObjectBase(SCIMBaseModel):
    """Base for resources and messages."""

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
