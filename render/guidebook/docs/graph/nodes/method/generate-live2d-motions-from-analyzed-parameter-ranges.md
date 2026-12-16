# Generate Live2D motions from analyzed parameter ranges

Method · `method:generate-live2d-motions-from-analyzed-parameter-ranges`

Add motions to a Live2D model with JSON only: analyze its parameters, safe ranges and physics outputs, write per-model motion definitions, generate and register, validate with an independent checker, then screenshot playback headless.

- Source: https://github.com/shinshin86/live2d-add-motion-sample-web-ui/blob/55307c861e8b463109075416acee25b880a8e4a3/README.md
- First published 2026-07-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/shinshin86/live2d-add-motion-sample-web-ui)
- Also called: Live2D motion, model3.json, motion3.json
- 'motion3 json' also names, in rank order: `format:live2d-motion-json`

## When to use

A user asks an agent to add expressions or motions to a Live2D model.

## Decide

The agent decides what to animate from the analysis; tools do the mechanical generation; definitions are per model, never copied.

## Inputs

Model zip or folder with model3.json.

## Method

Set up a working copy; run the analyzer for parameters, ranges, physics outputs and base pose; write motion definitions within safe ranges; generate motion JSON and register it idempotently; run a validator written separately from the generator until it exits 0; render screenshots in headless Chrome and confirm poses differ from the base pose; serve the web UI for the user.

## Expected artifact

Motion JSON files registered in model3.json and verified screenshots.

## Check

Validator exit 0; screenshots show the character leaving its base pose.

## Failure clue

Parameters the model lacks; values outside safe ranges; playback silently stuck in base pose.

## Provenance

repo:shinshin86/live2d-add-motion-sample-web-ui AGENTS.md

## Links

- part of [live2d-add-motion-sample-web-ui](../repo/shinshin86--live2d-add-motion-sample-web-ui.md) (`repo:shinshin86/live2d-add-motion-sample-web-ui`): method:generate-live2d-motions-from-analyzed-parameter-ranges provenance names 'shinshin86 live2d add motion sample web ui'
- uses [Live2D motion JSON](../format/live2d-motion-json.md) (`format:live2d-motion-json`): format:live2d-motion-json summary names 'live2d motion'
