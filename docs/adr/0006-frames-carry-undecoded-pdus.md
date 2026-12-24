# 6. Frames carry undecoded PDUs

Status: accepted

## Context
The MBAP header can be valid while the PDU is not. A server still needs the transaction and unit to answer with an exception, and a client needs the transaction to find the request.

## Decision
`Frame.decode` checks only the header and the size: protocol 0, length 2 to 254, and exactly one frame. It returns the PDU as an opaque `Pdu`, which `Request.decode` or `Response.decode` reads next.

## Consequences
Header errors and PDU errors have separate types. The PDU is copied out of the frame once. Splitting a byte stream into frames is left to the incremental decoder.
