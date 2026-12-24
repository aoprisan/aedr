# 1. One package per capability boundary

Status: accepted

## Context
The codec must stay pure. The client and server need `.Net` and `.Clock`. In Blood, `caps` belong to a package.

## Decision
aedr is a workspace. `aedr.codec` declares `caps: []`. The client, server and simulated battery get their own packages when they are built. `workspace.blood` pins Blood 0.0.22.

`caps: []` stops a package from providing a service, but in 0.0.22 its functions may still declare `needs`. `tools/check-purity.sh` fails if a public function of the codec or the session does. Private functions are covered too: the compiler refuses a caller that hides their `needs`.

## Consequences
Code that only parses frames depends on nothing that can do I/O. The purity check has to be run beside `blood check` and `blood test`.
