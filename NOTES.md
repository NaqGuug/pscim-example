# Notes while developing library

## Main notes

- RFC 7643 does not define primary field for User addresses.
    - See errata [6005](https://errata.rfc-editor.org/eid6005/)
- Use caches for validation/serialisation
    - Benchmark for-loop vs cache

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
    - TODO: Update
    - Using `EmailStr` adds 75 microseconds
    - https://regex101.com/r/3uvtNl/1
    - https://www.geeksforgeeks.org/javascript/how-to-validate-email-address-using-regexp-in-javascript/
        - Invalid, extra backslash
    - https://stackoverflow.com/questions/20771794/mailrfc822address-regex
