# 9. A write that got no answer has an unknown outcome

Status: accepted

## Context
When a write times out or its connection fails, the server may have done it, may still do it, or may never have seen it. The client cannot tell. Repeating it could do it twice, or undo a later change.

## Decision
A request without a usable answer ends in one of three errors: `NotSent`, `NoReply` (reads) or `WriteOutcomeUnknown` (writes). Each carries its cause. An unusable reply, such as one with a wrong echo, counts as no answer.

A request counts as possibly delivered once any of its bytes were offered to the socket. The client never sends a request twice, reads included. A request that was never offered may wait for the next connection until its deadline.

## Consequences
`NotSent` can be trusted. `WriteOutcomeUnknown` is sometimes given for a write that certainly did not arrive, for example when the socket refused every byte.

An exception response is a normal `Response`: the server answered. The application decides what to repeat, usually after reading the values back.
