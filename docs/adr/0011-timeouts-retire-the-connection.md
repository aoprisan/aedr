# 11. A timeout retires the connection

Status: accepted

## Context
After a timeout the connection may be dead, and TCP can take many minutes to say so.

## Decision
When a sent request times out, the connection takes no new requests. Those already sent may still finish. Then the client closes it and connects again if there is work.

If the request had been sent only in part, the connection is closed at once and every sent request ends. Sending the rest could still make the write happen, and nothing after a partial frame can be read.

Connections are at least `reconnect_delay_min` apart. The delay doubles after each failed attempt, up to `reconnect_delay_max`.

## Consequences
The client recovers from a dead connection after one timeout. Behind a gateway, one silent device causes reconnects for all of them.
