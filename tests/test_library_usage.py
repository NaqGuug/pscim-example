import pytest

from pscim_example import Extension, Resource


def test_resource_schema_missing() -> None:
    with pytest.raises(ValueError, match="Base schema not defined"):
        class NoSchemaResource(Resource):
            """Oh no we are missing the schema"""
            string_attr: str | None = None


def test_extension_schema_missing() -> None:
    with pytest.raises(ValueError, match="Base schema not defined"):
        class NoSchemaResource(Extension):
            """Oh no we are missing the schema"""
            string_attr: str | None = None
