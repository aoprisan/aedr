# 3. Responses are decoded against their request

Status: accepted

## Context
A read response carries a byte count, not a coil count: 3 coils and 8 coils look the same. Write responses repeat fields of the request.

## Decision
`Response.decode` takes the request. It checks the function code, the exact length and the echo, and returns exactly the number of coils asked for.

## Consequences
A mismatched response is a `ResponseError`, not data. Tools that see only responses, such as a sniffer, must pair them with requests first.
