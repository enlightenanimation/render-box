# Take Verilog from testbench to iCE40 bitstream

Method · `method:take-verilog-from-testbench-to-ice40-bitstream`

Write synthesisable Verilog-2005, simulate with a testbench, synthesise with Yosys, place and route with nextpnr, pack a bitstream, and read utilisation and Fmax.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/yosys/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: fpga, ice40, nextpnr, verilog, yosys
- 'nextpnr' also names, in rank order: `tool:nextpnr`
- 'yosys' also names, in rank order: `tool:yosys`

## When to use

A digital circuit must run on a real FPGA.

## Decide

Use the synthesisable subset; non-blocking assignments in sequential logic; explicit reset.

## Inputs

RTL, testbench, pin constraints.

## Method

Simulate (iverilog) to a VCD with PASS/FAIL; synth_ice40; draw a schematic; nextpnr with constraints; icepack; read cell counts and Fmax.

## Expected artifact

sim.vcd, netlist JSON, schematic SVG, bitstream.

## Check

Testbench PASS; timing meets the clock; no inferred latches or multi-driven nets in the log.

## Failure clue

Inferred latches, blocking assignments in always @(posedge), missing reset.

## Provenance

github.com/autonomous-ai/openharness store/agents/yosys

## Links

- implements [VCD](../format/vcd.md) (`format:vcd`): method:take-verilog-from-testbench-to-ice40-bitstream method names 'vcd'
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:take-verilog-from-testbench-to-ice40-bitstream provenance names 'autonomous ai openharness'
- requires [nextpnr](../tool/nextpnr.md) (`tool:nextpnr`): method:take-verilog-from-testbench-to-ice40-bitstream method names 'nextpnr'
- uses [Yosys](../tool/yosys.md) (`tool:yosys`): method:take-verilog-from-testbench-to-ice40-bitstream summary names 'yosys'
