from dataclasses import dataclass

from pscim_example.response_parameters import AttributeNotation


@dataclass(frozen=True, slots=True)
class FieldCache:
    """Cache for fields"""
    field_name: str
    base_type: type
    is_multivalued: bool


# Characteristics
@dataclass(frozen=True, slots=True)
class MutabilityCache:
    """Cache for mutability characteristics"""
    read_only: frozenset[str]
    immutable: frozenset[str]


@dataclass(frozen=True, slots=True)
class ReturnedCache:
    """Cache for returned characteristics"""
    always: frozenset[str]
    never: frozenset[str]
    request: frozenset[str]


@dataclass(frozen=True, slots=True)
class CharacteristicCache:
    """Cache for handling characteristics.

    All sets contain serialisation aliases
    """
    mutability: MutabilityCache
    required: frozenset[str]
    returned: ReturnedCache


@dataclass(frozen=True, slots=True)
class ResponseParametersCache:
    """Cache for response parameters"""
    always: frozenset[AttributeNotation]
    never: frozenset[AttributeNotation]
    request: frozenset[AttributeNotation]
