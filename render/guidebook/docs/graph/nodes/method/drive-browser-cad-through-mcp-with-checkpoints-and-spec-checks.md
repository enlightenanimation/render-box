# Drive browser CAD through MCP with checkpoints and spec checks

Method · `method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks`

An agent builds parts in a browser CAD app through tool calls in millimetres, checkpoints before risky steps, then proves the part with a written spec, body inspection, print and collision checks before exporting STL/STEP/3MF.

- Source: https://github.com/MaxSikorski/jumpstart-3d/blob/a66184c42872a9c9b6d4c7831cbb654a5d05613e/mcp/skills/jumpstart-3d/SKILL.md
- First published 2026-10-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/MaxSikorski/jumpstart-3d)
- Also called: agent cad skill, mcp cad, text to cad checks
- 'mcp cad' also names, in rank order: `method:model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification`

## When to use

A user asks an agent for a bracket, enclosure or other part, or an edit to an open design.

## Decide

Never guess ids; wait for background builds; holes are cutters that act only when grouped; an unverified spec check is not a pass.

## Inputs

Request or drawing, units in mm, printer bed if printing.

## Method

1) Checkpoint. 2) Add shapes or sketch features using ids returned by the tools. 3) wait_ready before reading volume or bbox. 4) Group cutters with solids. 5) Write a part spec and run check_spec; fix fails, review unverified. 6) inspect_bodies, measure wall thickness, check_print, check_collisions, section_view. 7) Diff the checkpoint or roll back. 8) Export.

## Expected artifact

Exported part file plus a passing spec report.

## Check

check_spec passes and measured sizes match the request.

## Failure clue

null bbox read before build finished; holes left ungrouped so nothing is cut.

## Provenance

MaxSikorski/jumpstart-3d mcp/skills/jumpstart-3d/SKILL.md

## Links

- alternative to [cad.build](../op/cad.build.md) (`op:cad.build`): tool-call CAD in a browser app instead of build123d scripts
- part of [JumpStart 3D](../repo/maxsikorski--jumpstart-3d.md) (`repo:maxsikorski/jumpstart-3d`): method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks summary names 'browser cad'
- uses [3MF](../format/3mf.md) (`format:3mf`): method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks summary names '3mf'
- uses [STEP (ISO 10303)](../format/step.md) (`format:step`): method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks summary names 'step'
- uses [STL](../format/stl.md) (`format:stl`): method:drive-browser-cad-through-mcp-with-checkpoints-and-spec-checks summary names 'stl'

## Linked from

- [Model editable parametric CAD through MCP with intent and per-change verification](model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification.md) (`method:model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification`) alternative to this
- [Drawbench picture-to-CAD scorer](../verifier/drawbench-picture-to-cad-scorer.md) (`verifier:drawbench-picture-to-cad-scorer`) verifies this
