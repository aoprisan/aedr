# aedr

A Modbus TCP library in pure [Blood](https://github.com/anomalyco/blood).

> **Experimental. Not for controlling real equipment.**

So far there is a codec and a client. There is no server yet.

- `aedr.codec` reads and writes Modbus TCP frames, functions 01 to 06, 15 and 16, and exception responses. Its `Decoder` takes frames out of a byte stream, however it was split. It does no I/O.
- `aedr.session` holds the client's rules: transaction ids, deadlines and outcomes. It does no I/O either.
- `aedr.client` runs a session over one TCP connection.

```blood
let client = aedr.client.Client.new(aedr.client.Config { address: std.sys.SocketAddr.localhost(1502) })
defer { let _ = client.close() }

let range = aedr.codec.ReadRegisterRange.new(107, 3)?
let response = client.call(0xFF, aedr.codec.Request.ReadHoldingRegisters(range))?
```

A package that uses the client grants it network and clock access: `Dep { name: "aedr.client", caps: [.Net, .Clock] }`.

`call` sends one request and waits. `submit` and `poll` handle several at once.

## When there is no answer

The client never repeats a request. Its errors say what is known:

- `NotSent`: the server never got the request.
- `NoReply`: a read got no usable answer. Asking again is safe.
- `WriteOutcomeUnknown`: the write may or may not have happened. Read the values back before writing again.

An exception response is not an error here: `call` returns it as a `Response`.

## Check it

Needs Blood 0.0.22 and Clang 16 or newer.

```sh
blood check && blood test && tools/check-purity.sh
```

The design decisions are in [`docs/adr`](docs/adr). The behavior follows the public [Modbus specifications](https://www.modbus.org/).
