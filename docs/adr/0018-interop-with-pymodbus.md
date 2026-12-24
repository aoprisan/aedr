# 18. Interop is tested against pymodbus

Status: accepted

## Context
The client and server share one codec. If it reads the specification wrongly in both directions, they still agree with each other. Only another implementation shows that.

## Decision
`tools/interop.sh` runs both against [pymodbus](https://github.com/pymodbus-dev/pymodbus), a widely used Python library, over real sockets on one machine.

- `interop/check.py` makes one list of operations: the smallest and largest request of each function at both ends of the tables, then random ones, with unknown units and undefined addresses among them. It works out the expected results itself, so neither library judges the other.
- aedr's client runs the list against a pymodbus server, once with one request in flight and once with eight. The server also has to see each write once and in order.
- Two pymodbus clients take turns to run it against aedr's server, which must also refuse functions it does not have.

pymodbus is pinned by version and hash. Only this script uses it, not `blood test`, and no library package depends on it.

## Consequences
The script needs Python, and the network the first time. pymodbus makes up undefined coils instead of refusing them, so the script refuses them for it; that is a matter of its storage, not of the protocol.

Agreement with one implementation says nothing about others, or about any device.
