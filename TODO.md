# TODO

## Extensions
- How to add/remove extensions as inheritance doesn't work?
    - Probably classmethod
- During cache buildup collect schemas to list.
    - During validation check if lists match and return CACHE list

## Filter
- Parser a separate module
- Pyparsing

## Patch
- Custom message
- Method to apply patch operations

## Message objects
- Mainly ListResponse, how do we handle returned characteristics
    - Probably some class var which set_to_inc_ex will read.
    - Lambda?

## Full tests
- Validation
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
