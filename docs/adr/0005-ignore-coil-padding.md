# 5. Nonzero coil padding is ignored

Status: accepted

## Context
The specification says unused bits in the last coil byte are zero. A device may still send others, and the coil values are clear either way.

## Decision
Decoding ignores padding bits. Encoding always writes zeros.

## Consequences
Decoding then encoding such a message changes its padding. The round trip that holds is on values: decoding an encoded message gives an equal message.
