# Export ComfyUI history as replayable API prompts

Method · `method:export-comfyui-history-as-replayable-api-prompts`

Read a running ComfyUI server's history and write each executed job as an API prompt file in run order, exactly as it ran, so any job can be dropped back in and re-run.

- Also called: ComfyUI history export, replayable workflow

## When to use

Generations must be kept as reproducible records or training data.

## Decide

Store the exact executed graph, not the editable UI graph.

## Inputs

ComfyUI URL, output folder.

## Method

Query history; filter to the wanted workflows; order by execution; write one JSON per job with node ids, classes, inputs and titles.

## Expected artifact

A folder of API prompt files.

## Check

Queue one exported file and get the same output files.

## Failure clue

Exported graph referencing inputs that were moved or deleted.

## Provenance

ainvfx/ainvfx-paintaplate tests/upscale_prompts.py

## Links

- part of [ainvfx-paintaplate](../repo/ainvfx--ainvfx-paintaplate.md) (`repo:ainvfx/ainvfx-paintaplate`)
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)

## Linked from

- [Texture a mesh from ordered cameras with per-view prompts](texture-a-mesh-from-ordered-cameras-with-per-view-prompts.md) (`method:texture-a-mesh-from-ordered-cameras-with-per-view-prompts`) uses this
