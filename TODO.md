# TODO

## Schemas attribute
- Resources build schemas list during model validation or init
- Editing schemas is not necessary

## Context (GET, POST differences on characteristics)
Response
- Serialisation: Returned characteristics
    - "Always" always retured
    - "Never" never retured
    - "Default" returned except excluded
    - "Request" not returned except included

- ResponseParameters[Resource]???
    - That way we could validate the incoming list of attributes?
    - Take generic type -> field cache -> Validate and transform
- OR pass comma separated list to model_dump, validate there?
    - Above probably doesn't work

- https://pydantic.dev/docs/validation/latest/concepts/serialization/#field-inclusion-and-exclusion
- Include: always + include - never
- Exclude: never + exclude - always
- Default: always + default - request - never (exclude: never + request)

## Extensions
- How to add/remove extensions as inheritance doesn't work?

## Filter
- Parser a separate module
- Pyparsing

## Patch
- Custom message
- Method to apply patch operations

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
