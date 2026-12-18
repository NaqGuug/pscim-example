import pytest
from pydantic import ValidationError

from pscim_example import (
    ExchangeDirection,
    Extension,
    Mandatory,
    Resource,
)


class Extension1(Extension):
    __schema__ = "urn:ietf:param:scim:extension:test:Extension1"
    string_attr: str | None = None


class Extension2(Extension):
    __schema__ = "urn:ietf:param:scim:extension:test:Extension2"
    int_attr: int | None = None


class Resource1(Resource):
    __schema__ = "urn:ietf:param:scim:test:Resource1"
    bool_attr: bool | None = None


class Resource2(Resource):
    __schema__ = "urn:ietf:param:scim:test:Resource2"
    float_attr: float | None = None


def test_extending_resource() -> None:
    """Extend resource with optional and required extensions."""

    Resource1[
        Mandatory[Extension1],
        Extension2
    ].model_validate(
        {
            "schemas": [
                "urn:ietf:param:scim:test:Resource1",
                "urn:ietf:param:scim:extension:test:Extension1",
                "urn:ietf:param:scim:extension:test:Extension2"
            ],
            "boolAttr": True,
            "urn:ietf:param:scim:extension:test:Extension1": {
                "stringAttr": "string"
            },
            "urn:ietf:param:scim:extension:test:Extension2": {
                "intAttr": 123
            }
        },
        scim_direction=ExchangeDirection.REQUEST
    )

    # Mainly test that caches between resources don't get mixed up
    Resource2[
        Mandatory[Extension1],
        Extension2
    ].model_validate(
        {
            "schemas": [
                "urn:ietf:param:scim:test:Resource2",
                "urn:ietf:param:scim:extension:test:Extension1",
                "urn:ietf:param:scim:extension:test:Extension2"
            ],
            "floatAttr": 123.456,
            "urn:ietf:param:scim:extension:test:Extension1": {
                "stringAttr": "string"
            },
            "urn:ietf:param:scim:extension:test:Extension2": {
                "intAttr": 123
            }
        },
        scim_direction=ExchangeDirection.REQUEST
    )


def test_mandatory_resource() -> None:
    """Check that extensions marked with 'Mandatory' are actually required."""

    with pytest.raises(ValidationError):
        Resource1[
            Mandatory[Extension1],
            Extension2
        ].model_validate(
            {
                "schemas": [
                    "urn:ietf:param:scim:test:Resource1",
                    "urn:ietf:param:scim:extension:test:Extension1",
                    "urn:ietf:param:scim:extension:test:Extension2"
                ],
                "boolAttr": False,
            },
            scim_direction=ExchangeDirection.REQUEST
        )


def test_invalid_extension() -> None:
    """Make sure resources cannot be extended with arbitary objects."""

    with pytest.raises(TypeError, match="<class 'str'> is not an extension."):
        _InvalidResource = Resource1[str]  # ty: ignore[invalid-argument-type]
