from typing import Annotated, Any

import pytest
from pytest_benchmark.fixture import BenchmarkFixture

from pscim_example import (
    Complex,
    Extension,
    Resource,
    ResponseParameters,
    Returned,
    User,
)

from .fixtures import FULL_USER


class ReturnedComplex(Complex):
    always:  Annotated[bool | None, Returned.ALWAYS ] = None
    never:   Annotated[bool | None, Returned.NEVER  ] = None
    request: Annotated[bool | None, Returned.REQUEST] = None
    default: Annotated[bool | None, Returned.DEFAULT] = None


class ReturnedNested(Resource):
    __schema__ = "urn:ietf:params:scim:schemas:test:ReturnedNested"
    always_comp:  Annotated[ReturnedComplex | None, Returned.ALWAYS ] = None
    never_comp:   Annotated[ReturnedComplex | None, Returned.NEVER  ] = None
    request_comp: Annotated[ReturnedComplex | None, Returned.REQUEST] = None
    default_comp: Annotated[ReturnedComplex | None, Returned.DEFAULT] = None


class ReturnedExtension(Extension):
    __schema__ = "urn:ietf:params:scim:schemas:extension:test:ReturnedNested"
    always_ext:  Annotated[ReturnedComplex | None, Returned.ALWAYS ] = None
    never_ext:   Annotated[ReturnedComplex | None, Returned.NEVER  ] = None
    request_ext: Annotated[ReturnedComplex | None, Returned.REQUEST] = None
    default_ext: Annotated[ReturnedComplex | None, Returned.DEFAULT] = None


@pytest.fixture
def returned_resource() -> ReturnedNested:
    returned_complex: dict[str, bool] = {
        "always":  True,
        "never":   True,
        "request": True,
        "default": True
    }
    returned_nested = {
        "schemas": ["urn:ietf:params:scim:schemas:test:ReturnedNested"],
        "alwaysComp":  returned_complex,
        "neverComp":   returned_complex,
        "requestComp": returned_complex,
        "defaultComp": returned_complex
    }
    return ReturnedNested.model_validate(returned_nested)


@pytest.fixture
def returned_resource_extended() -> ReturnedNested:
    returned_complex: dict[str, bool] = {
        "always":  True,
        "never":   True,
        "request": True,
        "default": True
    }
    returned_nested_ext = {
        "schemas": [
            "urn:ietf:params:scim:schemas:test:ReturnedNested",
            "urn:ietf:params:scim:schemas:extension:test:ReturnedNested"
        ],
        "alwaysComp":  returned_complex,
        "neverComp":   returned_complex,
        "requestComp": returned_complex,
        "defaultComp": returned_complex,
        "urn:ietf:params:scim:schemas:extension:test:ReturnedNested": {
            "alwaysExt": returned_complex,
            "neverExt": returned_complex,
            "requestExt": returned_complex,
            "defaultExt": returned_complex,
        }
    }
    return ReturnedNested[ReturnedExtension].model_validate(returned_nested_ext)


def test_default(returned_resource: ReturnedNested) -> None:
    assert returned_resource.model_dump() == {
        "schemas": ["urn:ietf:params:scim:schemas:test:ReturnedNested"],
        "alwaysComp":  {"always": True, "default": True},
        "defaultComp": {"always": True, "default": True},
    }


def test_include(returned_resource: ReturnedNested) -> None:
    assert returned_resource.model_dump(
        # BUG: alwaysComp.default and default.always shouldn't be here
        response_parameters=ResponseParameters(
            params="requestComp,neverComp",
            mode="include"
        )
    ) == {
        "schemas": ["urn:ietf:params:scim:schemas:test:ReturnedNested"],
        "alwaysComp":  {"always": True, "default": True},
        "requestComp": {"always": True, "default": True},
        "defaultComp": {"always": True}
    }


def test_exclude(returned_resource: ReturnedNested) -> None:
    assert returned_resource.model_dump(
        response_parameters=ResponseParameters(
            params="alwaysComp,defaultComp",
            mode="exclude"
        )
    ) == {
        "schemas": ["urn:ietf:params:scim:schemas:test:ReturnedNested"],
        "alwaysComp":  {"always": True, "default": True},
    }


def test_include_nested(returned_resource: ReturnedNested) -> None:
    assert returned_resource.model_dump(
        # BUG: Nested 'request' attributes cannot be requested
        # without explicitly requesting the parent.
        # BUG: All fields are included for 'always' complex attributes.
        # For example here "alwaysComp.default" shouldn't be in the response.
        response_parameters=ResponseParameters(
            params="alwaysComp.request,requestComp.request,defaultComp.never,neverComp.always,requestComp",
            mode="include"
        )
    ) == {
        "schemas": ["urn:ietf:params:scim:schemas:test:ReturnedNested"],
        "alwaysComp":  {"always": True, "default": True, "request": True},
        "requestComp": {"always": True, "default": True, "request": True},
        "defaultComp": {"always": True}
    }


def test_exclude_nested(returned_resource: ReturnedNested) -> None:
    assert returned_resource.model_dump(
        response_parameters=ResponseParameters(
            params="alwaysComp,alwaysComp.always,alwaysComp.default,defaultComp.default",
            mode="exclude"
        )
    ) == {
        "schemas": ["urn:ietf:params:scim:schemas:test:ReturnedNested"],
        "alwaysComp":  {"always": True},
        "defaultComp": {"always": True},
    }


def test_default_extended(returned_resource_extended: ReturnedNested) -> None:
    assert returned_resource_extended.model_dump() == {
        "schemas": [
            "urn:ietf:params:scim:schemas:extension:test:ReturnedNested",
            "urn:ietf:params:scim:schemas:test:ReturnedNested",
        ],
        "alwaysComp":  {"always": True, "default": True},
        "defaultComp": {"always": True, "default": True},
        "urn:ietf:params:scim:schemas:extension:test:ReturnedNested": {
            "alwaysExt":  {"always": True, "default": True},
            "defaultExt": {"always": True, "default": True},
        }
    }


def test_include_extended(returned_resource_extended: ReturnedNested) -> None:
    assert returned_resource_extended.model_dump(
        response_parameters=ResponseParameters(
            params="urn:ietf:params:scim:schemas:extension:test:ReturnedNested:defaultExt.request",
            mode="include"
        )
    ) == {
        "schemas": [
            "urn:ietf:params:scim:schemas:extension:test:ReturnedNested",
            "urn:ietf:params:scim:schemas:test:ReturnedNested",
        ],
        "alwaysComp":  {"always": True, "default": True},
        "defaultComp": {"always": True},
        "urn:ietf:params:scim:schemas:extension:test:ReturnedNested": {
            "alwaysExt":  {"always": True, "default": True},
            "defaultExt": {"always": True, "request": True},
        }
    }


def test_exclude_extended(returned_resource_extended: ReturnedNested) -> None:
    assert returned_resource_extended.model_dump(
        response_parameters=ResponseParameters(
            params="urn:ietf:params:scim:schemas:extension:test:ReturnedNested:defaultExt.default",
            mode="exclude"
        )
    ) == {
        "schemas": [
            "urn:ietf:params:scim:schemas:extension:test:ReturnedNested",
            "urn:ietf:params:scim:schemas:test:ReturnedNested",
        ],
        "alwaysComp":  {"always": True, "default": True},
        "defaultComp": {"always": True, "default": True},
        "urn:ietf:params:scim:schemas:extension:test:ReturnedNested": {
            "alwaysExt":  {"always": True, "default": True},
            "defaultExt": {"always": True},
        }
    }


def test_user_include(benchmark: BenchmarkFixture) -> None:
    """Test basic including fields"""
    user: User = User.model_validate(FULL_USER)
    user_dump: dict[str, Any] = benchmark(
            user.model_dump,
            response_parameters=ResponseParameters(
                params="userName,displayName,name.givenName,emails.value,ims",
                mode="include"
            )
    )

    assert user_dump == {
        "schemas": ["urn:ietf:params:scim:schemas:core:2.0:User"],
        "id": "2819c223-7f76-453a-919d-413861904646",
        "userName": "bjensen@example.com",
        "displayName": "BabsJensen",
        "name": {"givenName": "Barbara"},
        "emails": [{"value": "bjensen@example.com"}, {"value": "babs@jensen.org"}],
        "ims": [
            {
              "value": "someaimhandle",
              "type": "aim"
            }
        ],
    }


def test_user_exclude(benchmark: BenchmarkFixture) -> None:
    """Test basic including fields"""
    user: User = User.model_validate(FULL_USER)
    user_dump: dict[str, Any] = benchmark(
            user.model_dump,
            response_parameters=ResponseParameters(
                params="schemas,id,userName,displayName,name.givenName,emails.value,ims,addresses,X509Certificates,groups,photos,phoneNumbers",
                mode="exclude"
            )
    )

    assert user_dump == {
        "schemas": ["urn:ietf:params:scim:schemas:core:2.0:User"],
        "id": "2819c223-7f76-453a-919d-413861904646",
        "externalId": "701984",
        "nickName": "Babs",
        "profileUrl": "https://login.example.com/bjensen",
        "userType": "Employee",
        "title": "TourGuide",
        "preferredLanguage": "en-US",
        "locale": "en-US",
        "timezone": "America/Los_Angeles",
        "active": True,
        # "password": "t1meMa$heen",
        "name": {
            "formatted": "Ms.BarbaraJJensen,III",
            "familyName": "Jensen",
            "middleName": "Jane",
            "honorificPrefix": "Ms.",
            "honorificSuffix": "III"
        },
        "emails": [
            {
              "type": "work",
              "primary": True
            },
            {
              "type": "home"
            }
        ],
        "meta": {
            "resourceType": "User",
            "created": "2010-01-23T04:56:22Z",
            "lastModified": "2011-05-13T04:42:34Z",
            "version": "W/\"a330bc54f0671c9\"",
            "location": "https://example.com/v2/Users/2819c223-7f76-453a-919d-413861904646"
        }
    }
