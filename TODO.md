# TODO

## MISC
- URN Regex
- Email regex

## Extensions
- __class_getitem__ cache classes
- __getitem__ for accessing extensions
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
- URN
- Dump
- CRUD
- Patch
- Filters

## Documentation
- README

## Canonical values???
- Canonical values are only suggestions, so enums alone can't work
- It's service provider's choice to restrict it or not 

## Custom __getitem__, alias
- __setitem__, delitem???
- Plus extensions, base schema -> create_model
- Is this necessary?
