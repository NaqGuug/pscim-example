import pytest
from pytest_benchmark.fixture import BenchmarkFixture

from pscim_example import (
    Complex,
    Extension,
    Resource,
)


class AttributeComplex(Complex):
    string_sub_attr: str | None = None


class AttributeExtension(Extension):
    __schema__ = "urn:ietf:param:scim:extension:test:AttributeExtension"
    string_attr_ext: str | None = None
    string_attr_comp: AttributeComplex | None = None


class AttributeResource(Resource):
    __schema__ = "urn:ietf:param:scim:test:AttributeResource"
    string_attr: str | None = None
    string_attr_comp: AttributeComplex | None = None


@pytest.fixture
def attribute_resource() -> AttributeResource:
    resource = {
        "schemas": [
            "urn:ietf:param:scim:extension:test:AttributeExtension",
            "urn:ietf:param:scim:test:AttributeResource"
        ],
        "stringAttr": "String",
        "stringAttrComp": {
            "stringSubAttr": "SubString"
        },
        "urn:ietf:param:scim:extension:test:AttributeExtension": {
            "stringAttrExt": "ExtString",
            "stringAttrComp": {
                "stringSubAttr": "ExtSubString"
            }
        }
    }
    return AttributeResource[AttributeExtension].model_validate(resource)


class TestAttributeAccessSuccess:
    """Test attribute access (success)"""

    def test_direct_attr_access(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test direct attribute access"""
        value: str = benchmark(
            attribute_resource.__getitem__,
            "stringAttr"
        )
        assert value == "String"

    def test_direct_extension_access(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test direct extension access"""
        value: AttributeExtension = benchmark(
            attribute_resource.__getitem__,
            AttributeExtension
        )
        assert value.model_dump() == {
            "stringAttrExt": "ExtString",
            "stringAttrComp": {
                "stringSubAttr": "ExtSubString"
            }
        }

    def test_subattribute_access(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test accessing values from complex attribute"""
        value: str = benchmark(
            attribute_resource.__getitem__,
            "stringAttrComp.stringSubAttr"
        )
        assert value == "SubString"

    def test_subattribute_in_extension_access(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test accessing values from complex attribute"""
        value: str = benchmark(
            attribute_resource.__getitem__,
            "urn:ietf:param:scim:extension:test:AttributeExtension:stringAttrComp.stringSubAttr"
        )
        assert value == "ExtSubString"

    def test_self_schema_ignored(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test accessing values from complex attribute"""
        value: str = benchmark(
            attribute_resource.__getitem__,
            "urn:ietf:param:scim:test:AttributeResource:stringAttrComp.stringSubAttr"
        )
        assert value == "SubString"

    def test_updating_value_direct(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test updating value"""
        benchmark(
            attribute_resource.__setitem__,
            "stringAttr",
            "NewString"
        )
        assert attribute_resource.string_attr == "NewString"

    def test_updating_value_in_extension(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test updating value"""
        benchmark(
            attribute_resource.__setitem__,
            "urn:ietf:param:scim:extension:test:AttributeExtension:stringAttrComp.stringSubAttr",
            "NewString"
        )
        assert attribute_resource[AttributeExtension]["stringAttrComp"]["stringSubAttr"] == "NewString"

    def test_updating_value_ignore_self_schema(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Test updating value"""
        benchmark(
            attribute_resource.__setitem__,
            "urn:ietf:param:scim:test:AttributeResource:stringAttr",
            "NewString"
        )
        assert attribute_resource.string_attr == "NewString"

    def test_deleting_value_direct(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Blabla I'm lazy"""
        benchmark(
            attribute_resource.__delitem__,
            "stringAttr"
        )
        assert attribute_resource.string_attr is None

    def test_deleting_value_extension(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Blabla I'm lazy"""
        benchmark(
            attribute_resource.__delitem__,
            AttributeExtension
        )
        assert attribute_resource[AttributeExtension] is None

    def test_deleting_value_subattr(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Blabla I'm lazy"""
        benchmark(
            attribute_resource.__delitem__,
            "urn:ietf:param:scim:test:AttributeResource:stringAttrComp.stringSubAttr"
        )
        assert attribute_resource.string_attr_comp is not None
        assert attribute_resource.string_attr_comp.string_sub_attr is None


class TestAttributeAccessFailure:
    """Test attribute access (failures)"""

    def test_invalid_attribute(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Why are you reading this?"""
        with pytest.raises(KeyError, match="Invalid key: 'something'"):
            benchmark(
                attribute_resource.__getitem__,
                "Something"
            )

    def test_invalid_subattribute(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Why are you reading this?"""
        with pytest.raises(KeyError, match="'something'"):
            benchmark(
                attribute_resource.__getitem__,
                "stringAttrComp.Something"
            )

    def test_invalid_extension(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Why are you reading this?"""
        with pytest.raises(AttributeError, match="'AttributeResource_AttributeExtension' object has no attribute 'urn:ietf:param:blabla'"):
            benchmark(
                attribute_resource.__getitem__,
                "urn:ietf:param:blabla:stringAttr"
            )

    def test_attr_not_complex(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Why are you reading this?"""
        with pytest.raises(KeyError, match="'stringattr' is not complex"):
            benchmark(
                attribute_resource.__getitem__,
                "stringAttr.ThisDoesntMatter"
            )

    def test_wrong_value_type(
        self,
        benchmark: BenchmarkFixture,
        attribute_resource: AttributeResource
    ) -> None:
        """Why are you reading this?"""
        with pytest.raises(ValueError, match="Expected value of type <class 'str'>"):
            benchmark(
                attribute_resource.__setitem__,
                "stringAttr",
                123
            )
