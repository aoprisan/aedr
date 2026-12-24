# 15. A water tank as the example device

Status: accepted

## Context
The library needs a device to serve in tests and in the demo. It should have a state, a setpoint and limits, use all four tables, and have nothing to do with any real product.

## Decision
`aedr.tank` simulates a tank with a pump and an outlet valve. Its register map was made up for aedr. The model is exact integer arithmetic on the time that has passed, with no steps, so how often it is read makes no difference.

Holding registers accept any value and read back as written. The limits act on the actual flows, which are input registers. The specification says exception 03 does not mean that a register value is outside what the application expects.

The tank answers every unit id. The guide calls the id useless for a server addressed directly by IP.

## Consequences
A successful write of the setpoint does not mean that the pump delivers it: a client has to read the actual inflow. Any combination of limits is accepted. If the lowest level is above the highest, both flows stop between them.
