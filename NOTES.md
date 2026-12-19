# Notes while developing library

## Main notes

- RFC 7643 does not define primary field for User addresses.
    - See errata [6005](https://errata.rfc-editor.org/eid6005/)
- Use caches for validation/serialisation
    - Benchmark for-loop vs cache


## Returned characteristic

- Maybe best way to handle is with tree structure?
    - One by one figure our if this field should be included/excluded
    or if some child attributes should be included/excluded.
    - Should be embeded into JSON parser/serialiser

### Normal dump
- Always + default
- So exclude all complex and scalar request and never fields.

### ?Attributes=<attributes>
1. Only include scalar always
    - If scalar 'always' is in complex attribute, include only if parent is included.
2. Include user defined attributes
    - If attribute is complex, include whole object (always+default)
    - If attibute is sub-field of complex, only include it and any always fields inside the complex attribute
        - This doesn't apply if the sub-field is 'never'
3. Exclude all 'never' fields and remaining 'request' fields
    - Basically for excluding sub-fields from included complex attributes

### ?excludedAttributes=<attributes>
1. Calculate 'never' + 'request' + 'client_attributes'
2. For above remove any always attribute
    - If excluding 'always' complex attribute holding always fields, only return the always fields


## Filtering

### Errata links
- https://errata.rfc-editor.org/eid4690/
- https://errata.rfc-editor.org/eid7322/
- https://errata.rfc-editor.org/eid7319/


## Performance

### Validation
My tests are not good enough, need bigger json to see actual difference

- Raw Pydantic validation (full user json+python): 80 microseconds (median)
- URI regex: +100us
- Lowercase normalisation: +80us
- For-loop characteristic validation
    - Responses: +180us
    - Others land in error marginal

- Email validation
    - TLDR: `EmailStr` is slow, simple regex can work
    - https://regex101.com/r/3uvtNl/1
    - https://www.geeksforgeeks.org/javascript/how-to-validate-email-address-using-regexp-in-javascript/
