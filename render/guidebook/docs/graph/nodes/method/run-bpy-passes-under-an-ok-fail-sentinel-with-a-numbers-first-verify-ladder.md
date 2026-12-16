# Run bpy passes under an OK/FAIL sentinel with a numbers-first verify ladder

Method · `method:run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder`

Split Blender work into small single-purpose pass files; each ends by printing an OK or FAIL sentinel with postconditions that fail on a silent no-op; verify with numbers before previews, sheets and turntables.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/.agents/skills/blender-agent-core/SKILL.md
- First published 2026-09-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/jangtrinh/design-os-3d-blender)
- Also called: AGENT_OK AGENT_FAIL, blender agent loop, bpy pass sentinel, headless blender verification ladder

## When to use

Any agent-driven Blender build or edit, over MCP, a socket bridge or headless.

## Decide

State purpose (render-only, print or both) first; decide success only from the last sentinel line; spend an image only when no number answers the question.

## Inputs

Spec or fidelity contract, the scene file, one pass script per step.

## Method

Write the contract; decompose the scene graph into passes of about 80 lines; end each pass with an OK line carrying postconditions (exists, triangle count, world bbox, material, keys) and FAIL with the traceback; checkpoint before booleans and applies; check framing and a flat-frame statistic before a cheap preview; after two failures on one step change approach class, after three ask the owner; a timeout after a mutation means read state before resending.

## Expected artifact

Per-pass logs ending in one sentinel line, a checkpointed .blend, cheap previews and a gate report.

## Check

Exit code follows the sentinel; a payload that prints OK after failing or prints nothing must be read as failure.

## Failure clue

A pass reports success but the scene is unchanged; flat preview (stdev near 0); NameError on a helper inside a run that said it executed.

## Provenance

jangtrinh/design-os-3d-blender .agents/skills/blender-agent-core/SKILL.md, references/hard-rules.md, references/recipes.md, AGENTS.md

## Links

- alternative to [Gate every Blender asset with numbers, then pictures](gate-every-blender-asset-with-numbers-then-pictures.md) (`method:gate-every-blender-asset-with-numbers-then-pictures`): both gate Blender output numerically before images; this one adds a per-pass stdout sentinel contract and failure-escalation rules
- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): method:run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder provenance names 'jangtrinh design os 3d blender'
- uses [blender](../tool/blender.md) (`tool:blender`): method:run-bpy-passes-under-an-ok-fail-sentinel-with-a-numbers-first-verify-ladder summary names 'blender'

## Linked from

- [Sentinel contract tests with lying and silent payloads](../verifier/agent-sentinel-liar-payload-tests.md) (`verifier:agent-sentinel-liar-payload-tests`) verifies this
