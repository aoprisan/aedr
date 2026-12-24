# 7. One bad header ends the stream

Status: accepted

## Context
TCP delivers bytes in pieces of any size. The messaging guide says a message with another protocol identifier is "simply discarded", but not how to find where the next message starts. Modbus TCP has no marker to search for. The only guide is the length field of a header that is already wrong.

## Decision
`Decoder` buffers bytes and returns whole frames. `push` cannot fail, and `next` returns a frame, `.None` when it needs more bytes, or a `FrameError`.

A bad header fails as soon as its bytes arrive, and every later call to `next` fails the same way. The caller closes the connection. Frames before the bad header are still returned first.

The decoder and `Frame.decode` use the same header check.

## Consequences
We never read the middle of a message as a new one, which matters most when that message could be a write. A peer that mixes another protocol into the connection is disconnected, although its length field might have been good enough to skip the message.

A caller that drains after each push holds fewer than 260 unused bytes, whatever the peer sends. `pending` shows whether a stream ended inside a frame.
