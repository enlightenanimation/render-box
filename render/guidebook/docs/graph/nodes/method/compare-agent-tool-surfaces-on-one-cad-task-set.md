# Compare agent tool surfaces on one CAD task set

Method · `method:compare-agent-tool-surfaces-on-one-cad-task-set`

Run the same model on the same CAD tasks through different tool surfaces (plain MCP, a scripting DSL, a Python package with a change report) in clean folders, and score only the final design with one checker.

- Source: https://github.com/tangency-labs/solidcraft/blob/3ccfe251c9463648fb1b5e9bd82434a1770e7d87/python/bench/run.py
- First published 2026-10-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/tangency-labs/solidcraft)
- Also called: cad agent benchmark, mcp vs python api benchmark, tool surface ablation

## When to use

Deciding which interface (MCP tools, a DSL, a scripting package) to give an agent for a CAD or engine task.

## Decide

Hold model, tasks and checker fixed and vary only the tool surface; run each setup with no user settings, memory or skills.

## Inputs

a task set with expected bodies, the setups as separate tool bundles, a headless model runner

## Method

Write one prompt per setup that names only its tools (for the Python package: one session, as few scripts as possible, read the printed change report instead of re-measuring). Run each task several times per setup in an empty folder. A proxy or the session daemon measures the design after the run. Report pass rate, calls and tokens per setup.

## Expected artifact

a results table per setup: pass rate, calls, tokens, time

## Check

every expected body within 0.1 percent volume and 0.05 mm bounding box, and nothing extra

## Failure clue

a setup that passes by leaving extra bodies (checker must reject extras); comparing setups run with different models or reps

## Provenance

tangency-labs/solidcraft@3ccfe251c9 python/bench/; tangency-labs/solidcraft@3ccfe251c9 python/bench/prompts/d.md; tangency-labs/solidcraft@3ccfe251c9 python/bench/prompts/e.md; tangency-labs/solidcraft@3ccfe251c9 python/bench/tasks/

## Links

- part of [SolidCraft](../repo/tangency-labs--solidcraft.md) (`repo:tangency-labs/solidcraft`): method:compare-agent-tool-surfaces-on-one-cad-task-set provenance names 'tangency labs solidcraft'
- verifies [Model CAD parts numbers-first in a few batches, checked against your own values](model-cad-parts-numbers-first-in-few-batches-checked-against-own-values.md) (`method:model-cad-parts-numbers-first-in-few-batches-checked-against-own-values`): read in tangency-labs/solidcraft at 3ccfe251c946: docs/scx-hybrid/CHANGELOG.md, docs/scx-hybrid/README.md

## Linked from

- [CAD agent final-design volume and bounding-box checker](../verifier/cad-agent-final-design-volume-and-bbox-checker.md) (`verifier:cad-agent-final-design-volume-and-bbox-checker`) verifies this
