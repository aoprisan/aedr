"""Runs aedr's client and server against pymodbus. Usage: check.py PATH_TO_INTEROP_PROGRAM [SEED]

One list of operations goes both ways: aedr's client to a pymodbus server, and pymodbus clients to
aedr's server. The expected results come from the model below, not from either library.
"""

import asyncio
import logging
import random
import subprocess
import sys

from pymodbus.client import AsyncModbusTcpClient
from pymodbus.constants import ExcCodes
from pymodbus.server import ModbusTcpServer
from pymodbus.simulator import DataType, SimData, SimDevice

PROGRAM = sys.argv[1]
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
OPERATIONS = 1500
UNITS = (1, 2)
# No unit has the addresses from the first of these up to the second.
GAP = (1008, 2000)
READ_LIMIT = {1: 2000, 2: 2000, 3: 125, 4: 125}
WRITE_LIMIT = {5: 1, 6: 1, 15: 1968, 16: 123}


def pattern(unit, address):
    return (address * 31 + unit * 7) % 65536


class Model:
    """What both servers hold: see interop/memory.blood."""

    def __init__(self):
        self.coils = {u: [0] * 65536 for u in UNITS}
        self.holding = {u: [0] * 65536 for u in UNITS}
        self.writes = []

    def run(self, op):
        unit, function, address, arg = op
        count = arg if function in READ_LIMIT else len(arg)
        if unit not in UNITS:
            return "exception 11"
        if address + count > 65536 or (address < GAP[1] and address + count > GAP[0]):
            return "exception 2"
        if function in WRITE_LIMIT:
            self.writes.append((unit, function, address, arg))
            table = self.coils if function in (5, 15) else self.holding
            table[unit][address : address + count] = arg
            return "ok"
        cells = range(address, address + count)
        values = {
            1: lambda: self.coils[unit][address : address + count],
            2: lambda: [int(pattern(unit, a) % 3 == 0) for a in cells],
            3: lambda: self.holding[unit][address : address + count],
            4: lambda: [pattern(unit, a) for a in cells],
        }[function]()
        return " ".join(["ok", *map(str, values)])


def operations(rng):
    """The largest and smallest requests at both ends of the tables, then random ones."""

    def make(unit, function, address, count):
        if function in READ_LIMIT:
            return (unit, function, address, count)
        top = 1 if function in (5, 15) else 65535
        return (unit, function, address, [rng.choice((0, top, rng.randint(0, top))) for _ in range(count)])

    ops = []
    for function, limit in {**WRITE_LIMIT, **READ_LIMIT}.items():
        for count in {1, min(7, limit), min(8, limit), min(9, limit), limit}:
            for address in (GAP[1], 65536 - count):
                ops.append(make(1, function, address, count))
        ops += [make(1, function, GAP[0] - 1, 1), make(1, function, GAP[0], 1), make(3, function, 0, 1)]
    while len(ops) < OPERATIONS:
        function = rng.choice((1, 2, 3, 4, 5, 6, 15, 16))
        limit = {**READ_LIMIT, **WRITE_LIMIT}[function]
        count = rng.randint(1, rng.choice((1, min(20, limit), limit)))
        # Most land in a small area, so that reads see earlier writes.
        address = rng.choice((rng.randint(0, 40), rng.randint(2000, 2100), rng.randint(0, 65536 - count)))
        ops.append(make(rng.choice((1, 1, 1, 2, 2, 3)), function, address, count))
    return ops


def compare(title, ops, expected, actual):
    for i, (op, want, got) in enumerate(zip(ops, expected, actual, strict=True)):
        if want != got:
            sys.exit(f"FAIL {title}, operation {i} {str(op)[:200]}\n  expected {want[:200]}\n  got      {got[:200]}")
    failures = sum(r.startswith("exception") for r in expected)
    print(f"ok   {title}: {len(ops)} operations, {failures} of them answered with an exception")


def pymodbus_device(unit, writes):
    async def record(function, _start, address, count, _registers, values):
        # pymodbus refuses undefined registers by itself, but makes undefined coils up. It counts
        # them here in groups of 16.
        if function in (1, 2, 5, 15) and address // 16 < GAP[1] // 16 and address // 16 + count > GAP[0] // 16:
            return ExcCodes.ILLEGAL_ADDRESS
        if values is not None:
            writes.append((unit, function, address, [int(v) for v in values]))
        return None

    def table(datatype, value):
        return [
            SimData(0, values=[value(a) for a in range(GAP[0])], datatype=datatype),
            SimData(GAP[1], values=[value(a) for a in range(GAP[1], 65536)], datatype=datatype),
        ]

    return SimDevice(
        unit,
        simdata=(
            table(DataType.BITS, lambda _: False),
            table(DataType.BITS, lambda a: pattern(unit, a) % 3 == 0),
            table(DataType.REGISTERS, lambda _: 0),
            table(DataType.REGISTERS, lambda a: pattern(unit, a)),
        ),
        action=record,
    )


async def aedr_client(ops, in_flight):
    writes = []
    server = ModbusTcpServer([pymodbus_device(u, writes) for u in UNITS], address=("127.0.0.1", 0))
    await server.serve_forever(background=True)
    port = server.transport.sockets[0].getsockname()[1]
    lines = []
    for unit, function, address, arg in ops:
        rest = arg if isinstance(arg, list) else [arg]
        lines.append(" ".join(map(str, [unit, function, address, *rest])))
    process = await asyncio.create_subprocess_exec(
        PROGRAM, "client", str(port), str(in_flight), stdin=subprocess.PIPE, stdout=subprocess.PIPE
    )
    out, _ = await asyncio.wait_for(process.communicate("\n".join(lines).encode()), 60)
    await server.shutdown()
    if process.returncode != 0:
        sys.exit("FAIL aedr's client did not finish")
    model = Model()
    expected = [model.run(op) for op in ops]
    compare(f"aedr client, pymodbus server, {in_flight} in flight", ops, expected, out.decode().splitlines())
    if writes != model.writes:
        sys.exit("FAIL the pymodbus server did not see each write once and in order")


async def pymodbus_call(client, op):
    unit, function, address, arg = op
    if function in READ_LIMIT:
        read = {1: client.read_coils, 2: client.read_discrete_inputs, 3: client.read_holding_registers, 4: client.read_input_registers}
        reply = await read[function](address, count=arg, device_id=unit)
    elif function in (5, 6):
        write = {5: client.write_coil, 6: client.write_register}[function]
        reply = await write(address, bool(arg[0]) if function == 5 else arg[0], device_id=unit)
    elif function == 15:
        reply = await client.write_coils(address, [bool(v) for v in arg], device_id=unit)
    else:
        reply = await client.write_registers(address, arg, device_id=unit)
    if reply.isError():
        return f"exception {reply.exception_code}"
    if function in WRITE_LIMIT:
        return "ok"
    values = [int(b) for b in reply.bits[:arg]] if function in (1, 2) else reply.registers
    return " ".join(["ok", *map(str, values)])


async def aedr_server(ops):
    process = await asyncio.create_subprocess_exec(PROGRAM, "server", stdout=subprocess.PIPE)
    try:
        port = int(await asyncio.wait_for(process.stdout.readline(), 10))
        # Two connections take turns, so each reads what the other wrote.
        clients = [AsyncModbusTcpClient("127.0.0.1", port=port, retries=0) for _ in range(2)]
        for client in clients:
            if not await client.connect():
                sys.exit("FAIL pymodbus could not connect to aedr's server")
        model = Model()
        expected = [model.run(op) for op in ops]
        actual = [await pymodbus_call(clients[i % 2], op) for i, op in enumerate(ops)]
        compare("pymodbus clients, aedr server", ops, expected, actual)

        first = clients[0]
        refused = {
            "past the last address": (await first.read_holding_registers(65535, count=2, device_id=1), 2),
            "function 22": (await first.mask_write_register(address=1, and_mask=0, or_mask=0, device_id=1), 1),
            "function 23": (await first.readwrite_registers(read_address=0, read_count=1, write_address=0, values=[1], device_id=1), 1),
            "function 43": (await first.read_device_information(device_id=1), 1),
        }
        for what, (reply, code) in refused.items():
            if not reply.isError() or reply.exception_code != code:
                sys.exit(f"FAIL {what}: expected exception {code}, got {reply}")
        print(f"ok   aedr server refuses: {', '.join(refused)}")
        for client in clients:
            client.close()
    finally:
        process.kill()
        await process.wait()


async def main():
    # pymodbus logs each request for an unknown unit, which this test makes on purpose.
    logging.getLogger("pymodbus").setLevel(logging.CRITICAL)
    print(f"seed {SEED}")
    ops = operations(random.Random(SEED))
    await aedr_client(ops, 1)
    await aedr_client(ops, 8)
    await aedr_server(ops)


asyncio.run(main())
