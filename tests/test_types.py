import pytest
from pytest_benchmark.fixture import BenchmarkFixture

from pscim_example.base_types import (
    re_python_rfc2141_URN_syntax,
    re_python_rfc3986_URI_reference,
)


@pytest.mark.parametrize("uri", [
    "http://helloworld.com/",
    "foo+://example.com:8042/over/there?name=ferret#nose",
    "foo+://andrewj:myPassword:mySecondPassword@example.com:8042/over/there?name=ferret#nose",
    "http://10.15.20.73/",
    "http://user.@com/",
    "urn:example:animal:ferret:nose",
    "Users/2819c223-7f76-453a-919d-413861904646",
])
def test_uri_validation(benchmark: BenchmarkFixture, uri: str) -> None:
    match = benchmark(re_python_rfc3986_URI_reference.match, uri)
    assert match is not None
    assert match.string == uri
    assert match.endpos == len(uri)


# https://en.wikipedia.org/wiki/Uniform_Resource_Name#Examples
@pytest.mark.parametrize("urn", [
    "urn:isbn:0451450523",
    "urn:isan:0000-0000-2CEA-0000-1-0000-0000-Y",
    "urn:ISSN:0167-6423",
    "urn:ietf:rfc:2648",
    "urn:mpeg:mpeg7:schema:2001",
    "urn:oid:2.16.840",
    "urn:uuid:6e8bc430-9c3a-11d9-9669-0800200c9a66",
    "urn:nbn:de:bvb:19-146642",
    "urn:lex:eu:council:directive:2010-03-09;2010-19-UE",
    "urn:lsid:zoobank.org:pub:CDC8D258-8F57-41DC-B560-247E17D3DC8C",
    "urn:epc:class:lgtin:4012345.012345.998877",
    "urn:epc:id:sgtin:0614141.112345.400",
    "urn:epc:id:sscc:0614141.1234567890",
    "urn:epc:id:sgln:0614141.12345.400",
    "urn:epc:id:bic:CSQU3054383",
    "urn:epc:id:imovn:9176187",
    "urn:epc:id:gdti:0614141.12345.400",
    "urn:mrn:iala:aton:us:1234.5",
    "urn:mrn:iala:vts:ca:ecareg",
    "urn:mrn:iala:wwy:us:atl:chba:potri",
    "urn:mrn:iala:pub:g1143",
    "urn:microsoft:adfs:claimsxray",
    "urn:eic:10X1001A1001A450",
    "urn:ietf:params:scim:schemas:core:2.0:User",
])
def test_urn_validation(benchmark: BenchmarkFixture, urn: str) -> None:
    match = benchmark(re_python_rfc2141_URN_syntax.match, urn)
    assert match is not None
    assert match.string == urn
    assert match.endpos == len(urn)
