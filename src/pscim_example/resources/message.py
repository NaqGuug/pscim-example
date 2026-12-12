from .attributes import SCIMObjectBase


class Message(SCIMObjectBase):
    """Base for SCIM messages"""

    @classmethod
    def __pydantic_init_subclass__(cls, **_kwargs) -> None:
        if getattr(cls, "__schema__", None) is None:
            raise ValueError("Base schema not defined.")
        cls._schemas = frozenset(cls.__schema__)
        cls._schemas_lower = frozenset(cls.__schema__.lower())
