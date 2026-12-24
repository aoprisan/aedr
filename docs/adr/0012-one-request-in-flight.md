# 12. One request in flight by default

Status: accepted

## Context
The guide gives 1 to 16 as the number of requests a client may have open. Some devices handle one at a time.

## Decision
`InFlightLimit` is a refined number from 1 to 16, and `Config` uses 1 unless told otherwise. At the limit, `submit` fails with `Busy`, and nothing is queued beyond it. Finished requests count until their results are taken.

## Consequences
Memory is bounded even if the application never takes its results. Higher throughput is one setting away, for servers known to allow it.
