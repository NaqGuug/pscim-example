import pytest
from pyparsing import ParseException
from pytest_benchmark.fixture import BenchmarkFixture

from pscim_filter_parser import scim_filter, scim_path
from pscim_filter_parser.filter_ast import Filter, ValuePath


@pytest.mark.parametrize("filter_", [
    'userName eq "bjensen"',
    'name.familyName co "O\'Malley"',
    'userName sw "J"',
    'urn:ietf:params:scim:schemas:core:2.0:User:userName sw "J"',
    'title pr',
    'title eq true',
    'title eq false or title eq null',
    'meta.lastModified gt "2011-05-13T04:42:34Z"',
    'meta.lastModified ge "2011-05-13T04:42:34Z"',
    'meta.lastModified lt "2011-05-13T04:42:34Z"',
    'meta.lastModified le "2011-05-13T04:42:34Z"',
    'title pr and userType eq "Employee"',
    'title pr or userType eq "Intern"',
    'schemas eq "urn:ietf:params:scim:schemas:extension:enterprise:2.0:User"',
    'userType eq "Employee" and (emails co "example.com" or emails.value co "example.org")',
    'userType ne "Employee" and not (emails co "example.com" or emails.value co "example.org")',
    'userType eq "Employee" and (emails.type eq "work")',
    'userType eq "Employee" and emails[type eq "work" and value co "@example.com"]',
    'emails[type eq "work" and value co "@example.com"] or ims[type eq "xmpp" and value co "@foo.com"]',

    'amount eq 0',
    'amount eq 12345',
    'amount eq 1.5',
    'amount eq -12.3e+10',

    'emails[type eq "work" or (type eq "home" and value ew "@example.com")]',
])
def test_filter_parse_valid(benchmark: BenchmarkFixture, filter_: str) -> None:
    """Parse valid filters"""
    result = benchmark(scim_filter.parse_string, filter_, parse_all=True)[0]
    assert isinstance(result, Filter.__value__)


@pytest.mark.parametrize("filter_", [
    '',
    'Sometext',
    'More text with spaces',

    'userName eq',
    'eq "x"',
    'userName "x"',
    'userName foo "x"',
    'userName eq "x" and',
    'userName eq "x" eq "y"',

    '(userName eq "x"',
    'userName eq "x")',
    'emails[type eq "work"',
    'emails type eq "work"]',

    'emails [type eq "work"]',
    'emails[typeeq"work"]',
    'type   eq   "work"',
    'emails[type eq "work"] .value eq "x"',
    'emails .value[type eq "work"]',
    'emails [ ]',

    'emails[]',
    '()',

    'not userName eq "x"',
    'userName eq "x" not active eq true',

    'emails[ims[type eq "work"]]',
    'emails[type eq "work" and emails[type eq "home"]]',

    'name.first.last eq "x"',
    'emails[type eq "work"].value.deeper eq "x"',
    'emails.value[type eq "work"].value eq "x"',

    'urn:foo eq "x"',
    'urn: eq "x"',

    'userName eq "unclosed',
    'userName eq 12abc',

    '123name eq "x"',
    '-name eq "x"',
    '.userName eq "x"',

    'amount eq 05',
    'amount eq 007',
    'amount eq +5',
    'amount eq 5.',
    'amount eq .5',
    'amount eq -',
    'amount eq 00',
])
def test_filter_parse_invalid(benchmark: BenchmarkFixture, filter_: str) -> None:
    """Parse invalid filters"""
    with pytest.raises(ParseException):
        benchmark(scim_filter.parse_string, filter_, parse_all=True)


@pytest.mark.parametrize("path", [
    'emails[type eq "work"]',
    'emails[type eq "work"].value',
    'emails[type eq "work" and primary eq true]',
    'emails[type eq "work" and value co "@example.com"].value',
    'emails[type eq "work" or type eq "home"].value',
    'members[value eq "2819c223-7f76-453a-919d-413861904646"]',
    'members[value eq "2819c223-7f76-453a-919d-413861904646"].display',
    'urn:ietf:params:scim:schemas:core:2.0:User:emails[type eq "work"].value',
])
def test_path_parse_valid(benchmark: BenchmarkFixture, path: str) -> None:
    """Parse valid paths"""
    result = benchmark(scim_path.parse_string, path, parse_all=True)[0]
    assert isinstance(result, ValuePath)


@pytest.mark.parametrize("path", [
    '',
    'userName eq "work"',
    'emails[type eq "work"].value eq "x"',
    'emails[type eq "work"',
    'emails type eq "work"]',
    'emails [type eq "work"]',
    'emails[]',
    '[type eq "work"]',
    'emails[type eq "work"].value.deeper',
    'emails.value[type eq "work"].value',
])
def test_path_parse_invalid(benchmark: BenchmarkFixture, path: str) -> None:
    """Parse invalid paths"""
    with pytest.raises(ParseException):
        benchmark(scim_path.parse_string, path, parse_all=True)
