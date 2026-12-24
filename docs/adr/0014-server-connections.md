# 14. How the server bounds its connections

Status: accepted

## Context
A server has to survive clients that are slow, silent, broken or many. The messaging guide recommends closing the oldest unused connection when all are taken.

## Decision
One thread serves all connections, inside `Server.poll`.

- When `max_connections` are open, a new connection replaces the one unused the longest. Requests that have already arrived are answered first.
- A connection without a whole request for `idle_timeout` is closed. Part of a request does not count.
- Requests on a connection are answered in order. While responses wait to be sent, nothing more is read from that connection.
- After a bad header, or a function code that allows no exception response, the connection is closed once the earlier responses are sent.

## Consequences
Memory is bounded for each connection, and so in total. A flood of new clients can push out a working one, whose client then has to reconnect. The server does not limit who may connect.
