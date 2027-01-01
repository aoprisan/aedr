# aedr

A Modbus TCP library in pure [Blood](https://github.com/anomalyco/blood).

> **Experimental. Not for controlling real equipment.**

It has a client, a server and a simulated device:

- `aedr.codec` reads and writes Modbus TCP frames, functions 01 to 06, 15 and 16, and exception responses. Its `Decoder` takes frames out of a byte stream, however it was split. It does no I/O.
- `aedr.session` holds the client's rules: transaction ids, deadlines and outcomes. It does no I/O either.
- `aedr.client` runs a session over one TCP connection.
- `aedr.registers` defines the service a server asks for its registers. It does no I/O.
- `aedr.server` accepts connections and answers their requests.
- `aedr.tank` is a simulated water tank to serve as an example.

## Try it

Needs Blood 0.0.30 and Clang 16 or newer (18 on arm64). Start the simulated tank, then fill it from a second terminal:

```sh
blood run aedr.demo.server.main
blood run aedr.demo.client.main
```

The pump fills the tank until it reaches its highest level, and the open valve then drains it:

```
Close the valve and pump in 10 L/s:
  level 50.0%, in 10.0 L/s, out 0.0 L/s
  ...
  level 90.0%, in 0.0 L/s, out 0.0 L/s
Stop the pump and open the valve:
  level 89.9%, in 0.0 L/s, out 5.0 L/s
```

The code is in [`demo`](demo).

## Client

```blood
let client = aedr.client.Client.new(aedr.client.Config { address: std.sys.SocketAddr.localhost(1502) })
defer { let _ = client.close() }

let range = aedr.codec.ReadRegisterRange.new(0, 4)?
let response = client.call(0xFF, aedr.codec.Request.ReadHoldingRegisters(range))?
```

A package that uses the client grants it network and clock access: `Dep { name: "aedr.client", caps: [.Net, .Clock] }`. The server needs the same.

`call` sends one request and waits. `submit` and `poll` handle several at once.

### When there is no answer

The client never repeats a request. Its errors say what is known:

- `NotSent`: the server never got the request.
- `NoReply`: a read got no usable answer. Asking again is safe.
- `WriteOutcomeUnknown`: the write may or may not have happened. Read the values back before writing again, and keep checking: the old write may still arrive, even after a newer one.

An exception response is not an error here: `call` returns it as a `Response`.

## Server

This serves the simulated tank, which the client above can read. The [table in `pkg/tank/registers.blood`](pkg/tank/registers.blood) lists its registers.

```blood
provide { std.sys.Net.Live, std.sys.Poll.Live, std.sys.Clock.Live, aedr.tank.Simulated(aedr.tank.Config {}) } {
    let server = aedr.server.Server.open(aedr.server.Config { address: std.sys.SocketAddr.localhost(1502) })?
    defer server.close()
    while true { let _ = server.poll(std.time.seconds(1))? }
}
```

To serve something else, write a layer for `aedr.registers.RegisterMap`. The server has no authentication, so anyone who can reach its port can write.

## Check it

```sh
blood check && blood test && tools/check-purity.sh
tools/interop.sh
```

The second line runs the client and server [against pymodbus](docs/adr/0018-interop-with-pymodbus.md). It needs Python 3.11 or newer and fetches pymodbus the first time.

The tests include random network faults and a [model of the client](docs/adr/0017-client-model.md), checked in every order of events for a small number of requests.

The design decisions are in [`docs/adr`](docs/adr). RTU, TLS and functions other than those above are not supported. The behavior follows the public [Modbus specifications](https://www.modbus.org/).
