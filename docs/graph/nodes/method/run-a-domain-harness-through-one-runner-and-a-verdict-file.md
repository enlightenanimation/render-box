# Run a domain harness through one runner and a verdict file

Method · `method:run-a-domain-harness-through-one-runner-and-a-verdict-file`

Each domain workspace keeps an editable project file, one runner that validates controls, records provenance and writes per-run artifacts, and a verdict file the agent may not hand-edit.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/README.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: DSH, domain-specific harness, studio.json runner, verdict.json

## When to use

An agent must produce a real artifact in a domain (music, simulation, CAD, robotics) and the person must be able to trust that the run happened.

## Decide

Put every tunable in one project file with declared ranges; let only the runner write results and the verdict; never let the agent claim success itself.

## Inputs

project file of controls (studio.json), a config of control ranges, the domain toolchain, an output folder per run.

## Method

Edit the project file; call the single runner verb (render, simulate, build, train); the runner checks controls against ranges, runs the tool, stores outputs and measurements under out/runs/<id>/, points out/latest.json at the newest success, and writes .harness/verdict.json; inspect the artifact before describing it; a failed run keeps the last good result.

## Expected artifact

out/runs/<id>/ with artifacts and measurements, out/latest.json, .harness/verdict.json with pass or fail and findings.

## Check

The verdict was written by the runner after this edit (timestamps/run id match), and the agent opened the artifact it describes.

## Failure clue

A verdict edited by hand, a viewer still showing the previous run, or controls outside declared ranges silently clamped.

## Provenance

github.com/autonomous-ai/openharness store/agents/*/AGENTS.md and skills (template shared by ableton-ai, comfy-mcp, dimos, foam-agent, simskill, juce, bonsai, autoresearch-mlx)

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:run-a-domain-harness-through-one-runner-and-a-verdict-file provenance names 'autonomous ai openharness'
