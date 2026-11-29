from dataclasses import dataclass
from enum import Enum, StrEnum, auto


class Required(Enum):
    TRUE = True
    FALSE = False


# TODO: Canonical values here or Pydantic examples block?


# TODO: Default values per type (binary and reference)
class CaseExact(Enum):
    TRUE = True
    FALSE = False


class Mutability(StrEnum):
    READ_ONLY = "readOnly"
    READ_WRITE = "readWrite"
    IMMUTABLE = "immutable"
    WRITE_ONLY = "writeOnly"


class Returned(StrEnum):
    ALWAYS = "always"
    NEVER = "never"
    DEFAULT = "default"
    REQUEST = "request"


class Uniqueness(StrEnum):
    NONE = "none"
    SERVER = "server"
    GLOBAL = "global"


class ExchangeDirection(Enum):
    NONE = auto()
    REQUEST = auto()
    RESPONSE = auto()


# Caches
@dataclass(frozen=True, slots=True)
class MutabilityCache:
    """Cache for mutability characteristics"""
    read_only: frozenset[str] = frozenset[str]()
    immutable: frozenset[str] = frozenset[str]()


@dataclass(frozen=True, slots=True)
class ReturnedCache:
    """Cache for returned characteristics"""
    always: frozenset[str] = frozenset[str]()
    never: frozenset[str] = frozenset[str]()
    request: frozenset[str] = frozenset[str]()


@dataclass(frozen=True, slots=True)
class CharacteristicCache:
    """Cache for handling characteristics.

    All sets contain serialisation aliases
    """
    mutability: MutabilityCache = MutabilityCache()
    required: frozenset[str] = frozenset[str]()
    returned: ReturnedCache = ReturnedCache()
