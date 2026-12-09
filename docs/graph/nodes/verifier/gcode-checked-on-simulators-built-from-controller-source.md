# G-code checked on simulators built from controller source

Verifier · `verifier:gcode-checked-on-simulators-built-from-controller-source`

Every posted CAM program runs through simulators built from the real controllers' code (grbl, grblHAL, LinuxCNC) and is checked line by line (accepted, no alarm, no stray realtime characters) and by tool path extents and final position.

- Source: https://github.com/mitcad/mitcad/blob/e89ae06000df3ca2cff7d09dabbdfcc754cc840f/core/cam/tests/sim/controller_sim.rs
- Licence: MIT
- Also called: cam verification, cnc post processor test, grbl sim, linuxcnc sim

## Links

- part of [MitCad](../repo/mitcad--mitcad.md) (`repo:mitcad/mitcad`)
- verifies [G-code](../format/gcode.md) (`format:gcode`)
