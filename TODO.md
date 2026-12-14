# TODO

## MISC
- Resource[Extension] is not a valid type

## Extensions
- EnterpriseUser
- ResponseParameters

## Filter
- Parser a separate module
- Pyparsing

## Patch
- Custom message
- Method to apply patch operations

## Message objects
- Patch
- Error
- Mainly ListResponse, how do we handle returned characteristics
    - Probably some class var which set_to_inc_ex will read.
    - Lambda?

## Full tests
- Extensions
    - Create mandatory and optional extensions
    - Test success
    - Test type errors (wrong classes and unions)
    - Test requirement
    - ResponseParameters
    - Full user (EnterpriseUser)
- Validation
    - Wrong schemas
    - Extra fields
- __getitem__, __setitem__, __delitem__
    - Plain extension
    - Plain attr
    - Attr + subattr
    - Extension + attr + subattr
    - Invalid extension
    - Invalid attr
    - Invalid subattr
    - Attr not subattr
    - Invalid value
- Dump
- CRUD
- Patch
- Filters

## Documentation
- README

## Canonical values???
- Canonical values are only suggestions, so enums alone can't work
- It's service provider's choice to restrict it or not 


from pscim_example import Extension, Resource, ExchangeDirection, Mandatory


class Jee1(Extension):
    __schema__ = "urn:ietf:param:scim:extension:Jee1"

    ok1: str | None = None


class Jee2(Extension):
    __schema__ = "urn:adf:asdf:asdf"

    ok2: str | None = None


class Jee3(Extension):
    __schema__ = "urn:adf:asdf:asdf"


class Ok(Resource):
    __schema__ = "urn:ieft:param:scim:Ok"


class Nais(Resource):
    __schema__ = "urn:ieft:param:scim:Nais"


ExtendedOk = Ok[Mandatory[Jee1], Jee2]
ok = ExtendedOk.model_validate(
    {
        "schemas": [
            "urn:ieft:param:scim:Ok",
            "urn:ietf:param:scim:extension:Jee1",
            "urn:adf:asdf:asdf",
        ],
        "urn:ietf:param:scim:extension:Jee1": {
            "ok1": "Ok"
        }
    },
    scim_direction=ExchangeDirection.REQUEST
)
# print(ok.model_dump())
ok["urn:ietf:param:scim:extension:Jee1:ok1"] = "OK"
print(ok[Jee1])
del ok["urn:ietf:param:scim:extension:Jee1:ok1"]
print(ok[Jee1])
