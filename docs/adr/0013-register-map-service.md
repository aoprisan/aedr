# 13. The application is a Blood service

Status: accepted

## Context
A server must ask its application for values. Blood has a language feature for this: a service, with layers that provide it.

## Decision
`aedr.registers` defines the service `RegisterMap`, with one operation for each table that can be read and two for writes. Writes of a single coil or register arrive as writes of one value. An operation that a layer leaves out answers exception 01. A layer refuses with an exception code, and a write happens completely or not at all.

`answer` turns a request into a response. If the application returns the wrong number of values, the client gets exception 04. Function codes 0 and 128 to 255 have no valid exception response, so they get none.

## Consequences
The package does no I/O, and tests can ask a register map without a network. An application cannot tell function 05 from 15, or 06 from 16.

Operations answer at once, so a slow one holds up every connection. The server never needs exception 06 (busy).
