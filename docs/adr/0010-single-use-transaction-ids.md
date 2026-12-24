# 10. A transaction id is used once per connection

Status: accepted

## Context
The guide asks for ids that are unique among the pending requests. An id used again after a timeout would let a late reply complete the wrong request. For a write, the late reply can look exactly right.

## Decision
Ids count up from 0 on each connection and are never used twice on it. When all 65536 are used, the connection is retired and the client connects again. Replies that match no sent request are dropped, as the guide says.

## Consequences
A late or repeated reply can never match, whatever its delay. The cost is one reconnect every 65536 requests, about every 11 minutes at 100 requests a second.
