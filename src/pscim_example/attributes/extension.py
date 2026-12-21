from typing import ClassVar

from pscim_example.base import SCIMBaseModel
from pscim_example.base_types import URN


class Extension(SCIMBaseModel):
    """Extension"""

    __schema__: ClassVar[URN]
    """Schema of the extension"""

    @classmethod
    def __pydantic_init_subclass__(cls, **_kwargs) -> None:
        if not hasattr(cls, "__schema__"):
            raise ValueError("Base schema not defined.")
