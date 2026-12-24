# 8. The client's rules do no I/O

Status: accepted

## Context
Matching replies, deadlines and outcomes are where a client goes wrong, and they are hard to test through sockets.

## Decision
`aedr.session` (`caps: []`) holds all of those rules. It takes bytes, times and connection events, and says what to send, when to connect or close, and how each request ended. `aedr.client` runs a session over std.sys Net, Poll and Clock, and decides only when to dial.

A request leaves the session's pending list in one function, `finish`, which also records its completion.

## Consequences
The rules are tested with plain values, and milestone 6 can check the session itself. The client has no background thread: requests move forward only inside `poll` and `call`, so an application that stops polling also stops its deadlines from being noticed.
