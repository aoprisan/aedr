# 2. Limits live in types, so encoding cannot fail

Status: accepted

## Context
The protocol limits counts, and address + count must not pass 65536. In Blood 0.0.22, `.check` works only on refinements of scalars. Refined structs have only the form that traps.

## Decision
Counts and function codes are refined scalars, checked with `.check`. Rules over several fields use structs with `priv` fields and a `new` that fails with `LimitError`: the ranges, `CoilWrite`, `RegisterWrite`, `CoilValues` and `RegisterValues`. `Pdu` is opaque and holds 1 to 253 bytes.

## Consequences
Every `Request`, `Response` and `Frame` can be encoded, so `encode` has no `fails`. Users read fields through functions. If a later Blood supports `.check` on structs, this can be simplified.
