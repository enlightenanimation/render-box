# Model CAD parts numbers-first in a few batches, checked against your own values

Method · `method:model-cad-parts-numbers-first-in-few-batches-checked-against-own-values`

Work a part out as numbers before any call, build it in three or four large batched command calls, and after each stage compare measured volume and bounds with values you computed yourself.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/skills/solidcraft-modeling/SKILL.md
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: cad agent workflow, mcp cad batch, parametric part through mcp, sheet metal through mcp

## When to use

An agent must build or edit a solid part (bracket, enclosure, flange, sheet-metal part) through a CAD MCP server and calls or tokens are piling up.

## Decide

Plan geometry as numbers first; batch the build; edit existing designs by changing parameters, not rebuilding; sheet metal starts from a rule (thickness, K-factor, radius).

## Inputs

part description with dimensions; CAD session with batch, execute, measure and inspect tools; the command reference next to the skill

## Method

Read the command reference once instead of exploring the catalogue. Inspect the session (it may not be empty). Compute every expected volume, bounding box and position by hand. Build in about three or four batch calls. After each batch measure and compare with your numbers. For edits, map the design in three or four compact calls and send parameter changes together in one batch. Sheet metal: base then flanges, check the flat pattern and bend table.

## Expected artifact

a parametric design file plus measured volume and bounds that match the computed values

## Check

measured volume and bounding box equal the hand-computed values within tolerance; for sheet metal the flat pattern and bend table agree with the planned flat size

## Failure clue

a drive or command reports success but the measured value did not change; far more than about 13 calls for a simple part; rebuilding a design to change one value

## Provenance

tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-modeling/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-editing/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-sheetmetal/SKILL.md; tangency-labs/solidcraft@3ccfe251c9 skills/solidcraft-checking/SKILL.md

## Links

- alternative to [Model editable parametric CAD through MCP with intent and per-change verification](model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification.md) (`method:model-editable-parametric-cad-through-mcp-with-intent-and-per-change-verification`): SolidCraft optimises for few tool calls and self-computed checks; the mitcad skill optimises for editability and per-change status checks
- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:model-cad-parts-numbers-first-in-few-batches-checked-against-own-values provenance names 'tangency labs solidcraft'
- uses [STEP (ISO 10303)](../format/step.md) (`format:step`): read in tangency-labs/solidcraft at 3ccfe251c946: skills/solidcraft-checking/SKILL.md names 'step'

## Linked from

- [Compare agent tool surfaces on one CAD task set](compare-agent-tool-surfaces-on-one-cad-task-set.md) (`method:compare-agent-tool-surfaces-on-one-cad-task-set`) verifies this
