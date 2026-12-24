# 17. The client's rules are checked in every order of events

Status: accepted

## Context
Random fault tests reach many orders of events, not all of them. Two promises should hold in every one: a reply never completes the wrong request, and every request ends exactly once.

## Decision
`pkg/session/model_tests.blood` describes the client as a small state machine and lets `verify` visit every state it can reach.

- **Setting:** three requests, each a read or a write, two in flight, and two transaction ids per connection.
- **Events:** connecting, sending a frame in two parts, replies (right, repeated, late or with wrong contents), garbage, a hang-up, one or all deadlines passing, and closing.
- **Checked in every state:** a request ends at most once, only its own reply answers it, it is offered to a connection at most once, its error says no more than is known, and the limit holds.
- **Checked over every run:** a submitted request ends. The one assumption is that the client notices deadlines, which it does when the application keeps calling `poll` or `call`.

The same test then takes the real `Session` through every step of the model and compares the two after each one. The bytes come from a small server that decodes what the session sent. The real session starts each connection at transaction id 65534, so it runs out of ids as the model does.

## Consequences
The result is exhaustive for this setting, not a proof for any number of requests. It covers `Session`, which makes all these decisions; the socket code in `aedr.client` is covered by the fault tests (ADR 16).

The server only replies on the connection that carried the request. A reply to one request under another's transaction id, on the same connection, cannot be recognised if its contents fit; Modbus has nothing else to tell them apart.

A change to the client's rules has to be made in the model too.
