# 16. Fault tests compare reports with what happened

Status: accepted

## Context
A client can look right in a test and still report something false, such as "not sent" for a write that arrived. Only the server side knows what really happened.

## Decision
The fault tests run on std.sim, from numbered seeds, in virtual time.

- `pkg/server/fault_tests.blood` runs the real client, server and tank through delays, short reads and writes, resets, failed connects, lost messages, partitions and server restarts. A ledger under the server records each write that reached the tank.
- `pkg/client/fault_tests.blood` runs the client against a server that answers late, repeatedly, out of order or never, and sends answers nobody asked for. TCP cannot do this to a stream, so SimNet does not either.

After each run: every request ended exactly once and on time, no answer went to another request, no request was sent twice, no write reported as not sent had happened, every answered write had happened once and in order, and the client recovered without help. Each test also requires a minimum number of each outcome, so that it cannot pass by never reaching a fault.

A message that SimNet drops is gone, while TCP would send it again or end the connection. Lost messages are therefore never combined with short writes: whole frames go missing, never part of one.

## Consequences
In a normal build a failure prints its seed, which repeats it exactly. Release builds leave the seed out. SimNet has no limit on unsent data, so a full socket is tested on a real one instead.
