# 4. Request errors map to the specification's exceptions

Status: accepted

## Context
The state diagrams in the Application Protocol Specification V1.1b3, section 6, check the function code (01), then quantity and byte count (03), then the address range (02).

## Decision
`Request.decode` checks in that order and returns a typed `RequestError`. `RequestError.exception` gives the response to send:

| Error | Exception |
|---|---|
| Unsupported function | 01 |
| Wrong length, count or single coil value | 03 |
| Address + count past 65536 | 02 |
| Function code 0 or 128 to 255 | none |

A PDU that is too short or too long counts as 03, because section 7 says of 03 that "the implied length is incorrect".

The specification does not say how to answer function codes 0 and 128 to 255. Setting the top bit of those codes gives no valid exception function code, so we send nothing.

## Consequences
The server does not have to choose codes for malformed requests. Exception codes without a name in the specification are kept as `Unnamed`.
