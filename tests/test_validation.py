from copy import deepcopy

import pytest
from pydantic import ValidationError
from pytest import WarningsRecorder
from pytest_benchmark.fixture import BenchmarkFixture

from pscim_example import EnterpriseUser, ExchangeDirection, User

from .fixtures import ENTERPRISE_USER_JSON, FULL_USER, FULL_USER_JSON


@pytest.mark.parametrize("direction", [
    None,
    ExchangeDirection.NONE,
    ExchangeDirection.REQUEST,
    ExchangeDirection.RESPONSE
])
def test_full_user_validation(
    benchmark: BenchmarkFixture,
    direction: ExchangeDirection,
    recwarn: WarningsRecorder
) -> None:
    """Test full user from RFC 7643 section 8.2 gets validated (python)."""
    full_user_object: User = benchmark(User.model_validate, FULL_USER, scim_direction=direction)

    # Check normal attributes
    assert full_user_object.user_name == "bjensen@example.com"
    assert full_user_object.name is not None
    assert full_user_object.name.given_name == "Barbara"
    assert full_user_object.emails is not None
    assert {email.value for email in full_user_object.emails} == {"bjensen@example.com", "babs@jensen.org"}

    # Check attributes based on characteristics
    if direction == ExchangeDirection.REQUEST:
        assert full_user_object.id is None
    else:
        assert full_user_object.id == "2819c223-7f76-453a-919d-413861904646"

    # Check warnings
    if direction == ExchangeDirection.RESPONSE:
        assert len(recwarn) == 1
        w = recwarn.pop(RuntimeWarning)
        assert issubclass(w.category, RuntimeWarning)
        assert str(w.message) == "Field 'password' with returned characteristic 'never' has value."


@pytest.mark.parametrize("direction", [
    None,
    ExchangeDirection.NONE,
    ExchangeDirection.REQUEST,
    ExchangeDirection.RESPONSE
])
def test_full_user_validation_json(
    benchmark: BenchmarkFixture,
    direction: ExchangeDirection,
    recwarn: WarningsRecorder
) -> None:
    """Test full user from RFC 7643 section 8.2 gets validated (json)."""
    full_user_object: User = benchmark(User.model_validate_json, FULL_USER_JSON, scim_direction=direction)

    # Check normal attributes
    assert full_user_object.user_name == "bjensen@example.com"
    assert full_user_object.name is not None
    assert full_user_object.name.given_name == "Barbara"
    assert full_user_object.emails is not None
    assert {email.value for email in full_user_object.emails} == {"bjensen@example.com", "babs@jensen.org"}

    # Check attributes based on characteristics
    if direction == ExchangeDirection.REQUEST:
        assert full_user_object.id is None
    else:
        assert full_user_object.id == "2819c223-7f76-453a-919d-413861904646"

    # Check warnings
    if direction == ExchangeDirection.RESPONSE:
        assert len(recwarn) == 1
        w = recwarn.pop(RuntimeWarning)
        assert issubclass(w.category, RuntimeWarning)
        assert str(w.message) == "Field 'password' with returned characteristic 'never' has value."


@pytest.mark.parametrize("direction", [
    None,
    ExchangeDirection.NONE,
    ExchangeDirection.REQUEST,
    ExchangeDirection.RESPONSE
])
def test_enterprise_user_validation_json(
    benchmark: BenchmarkFixture,
    direction: ExchangeDirection,
    recwarn: WarningsRecorder
) -> None:
    """Test enterprise user from RFC 7643 section 8.3 gets validated (json)."""
    full_user_object: User = benchmark(
        User[EnterpriseUser].model_validate_json,
        ENTERPRISE_USER_JSON,
        scim_direction=direction
    )

    # Check normal attributes
    assert full_user_object.user_name == "bjensen@example.com"
    assert full_user_object.name is not None
    assert full_user_object.name.given_name == "Barbara"
    assert full_user_object.emails is not None
    assert {email.value for email in full_user_object.emails} == {"bjensen@example.com", "babs@jensen.org"}

    # Check extension
    assert full_user_object[EnterpriseUser]["organization"] == "Universal Studios"
    assert full_user_object[EnterpriseUser]["division"] == "Theme Park"
    assert full_user_object[EnterpriseUser]["department"] == "Tour Operations"
    assert full_user_object["urn:ietf:params:scim:schemas:extension:enterprise:2.0:User:manager.value"] == "26118915-6090-4610-87e4-49d8ca9f808d"

    # Check attributes based on characteristics
    if direction == ExchangeDirection.REQUEST:
        assert full_user_object.id is None
        assert full_user_object["urn:ietf:params:scim:schemas:extension:enterprise:2.0:User:manager.displayName"] is None
    else:
        assert full_user_object.id == "2819c223-7f76-453a-919d-413861904646"
        assert full_user_object["urn:ietf:params:scim:schemas:extension:enterprise:2.0:User:manager.displayName"] == "John Smith"

    # Check warnings
    if direction == ExchangeDirection.RESPONSE:
        assert len(recwarn) == 1
        w = recwarn.pop(RuntimeWarning)
        assert issubclass(w.category, RuntimeWarning)
        assert str(w.message) == "Field 'password' with returned characteristic 'never' has value."


def test_extra_fields_forbidden() -> None:
    """Test for extra field error."""
    full_user = deepcopy(FULL_USER)
    full_user["ExtraField"] = "OH NO!"
    with pytest.raises(ValidationError):
        User.model_validate(full_user)


def test_schemas_missing() -> None:
    """Test for missing schemas"""
    full_user = deepcopy(FULL_USER)
    full_user["schemas"] = []
    with pytest.raises(ValidationError):
        User.model_validate(full_user)


def test_schemas_extra() -> None:
    """Test for extra schemas"""
    full_user = deepcopy(FULL_USER)
    full_user["schemas"].append("urn:ietf:param:extraschema")
    with pytest.raises(ValidationError):
        User.model_validate(full_user)
