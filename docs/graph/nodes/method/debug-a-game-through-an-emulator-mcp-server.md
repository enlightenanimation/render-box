# Debug a game through an emulator MCP server

Method · `method:debug-a-game-through-an-emulator-mcp-server`

Let an agent drive an emulator as a tool server: check the server is connected, pause, step and break, read CPU and hardware registers, disassemble and trace, read or patch memory, and capture screenshots to confirm each hypothesis.

- Source: https://github.com/drhelius/gearboy/blob/b3636f3acf2f7ba3d0165e39a18a6ed2b913f903/skills/gearboy-debugging/SKILL.md
- Licence: GPL-3.0-only
- First published 2012-07-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/drhelius/Gearboy)
- Also called: emulator mcp, game boy debugging, rom hacking agent

## When to use

Investigating rendering, audio, timing or logic bugs, or modifying a ROM.

## Decide

Verify the connection before installing anything; prove each claim with a breakpoint, trace or screenshot.

## Inputs

ROM, emulator MCP server, symbol files if any.

## Method

1) Check status. 2) Load and run to the symptom. 3) Set breakpoints or watchpoints. 4) Step and trace; read registers and hardware state. 5) Patch memory or ROM. 6) Screenshot before and after.

## Expected artifact

A located cause or a patched ROM with evidence captures.

## Check

The symptom disappears in a fresh run and screenshots match.

## Failure clue

Fix inferred from disassembly without a reproducing breakpoint.

## Provenance

drhelius/gearboy skills/gearboy-debugging and gearboy-romhacking SKILL.md

## Links

- part of [Gearboy](../repo/drhelius--gearboy.md) (`repo:drhelius/gearboy`): method:debug-a-game-through-an-emulator-mcp-server inputs names 'mcp'
- requires [GPL-3.0](../licence/gpl-3.0.md) (`licence:gpl-3.0`): licence field: GPL-3.0-only
