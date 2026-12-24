# aedr

A Modbus TCP library in pure [Blood](https://github.com/anomalyco/blood).

> **Experimental. Not for controlling real equipment.**

Only the codec exists so far: `aedr.codec` reads and writes Modbus TCP frames, functions 01 to 06, 15 and 16, and exception responses. Its `Decoder` takes frames out of a byte stream, however it was split. It does no I/O.

```blood
let range = aedr.codec.ReadRegisterRange.new(107, 3)?
let request = aedr.codec.Request.ReadHoldingRegisters(range)
let frame = aedr.codec.Frame { transaction: 1, unit: 0xFF, pdu: request.encode() }
let bytes = frame.encode()
```

## Check it

Needs Blood 0.0.22 and Clang 16 or newer.

```sh
blood check && blood test && tools/check-codec-purity.sh
```

The design decisions are in [`docs/adr`](docs/adr). The behavior follows the public [Modbus specifications](https://www.modbus.org/).
