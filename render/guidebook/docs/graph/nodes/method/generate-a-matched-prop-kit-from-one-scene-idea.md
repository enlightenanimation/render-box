# Generate a matched prop kit from one scene idea

Method · `method:generate-a-matched-prop-kit-from-one-scene-idea`

Turn a scene sentence into 4-12 object proposals sharing one style line and size hints, generate each, then deliver GLBs, a zip, one USD stage laid out by size, and a Blender import.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/873-nvidia-23-scene-kit-from-one-prompt.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: matched asset set, prop kit from prompt, scene kit

## When to use

A user wants a coherent set of props for one scene rather than single objects.

## Decide

An LLM proposes names, prompts, metre sizes and one shared style line; strict JSON validation, dedupe, no invented objects on failure.

## Inputs

Scene idea; per-object text-to-3D lane; USD export worker.

## Method

Brainstorm and validate proposals; let the user edit; submit jobs one at a time under the fairness rule; persist kit state server side; on finish lay objects on a ground plane at their size hints in one USD stage and import into Blender.

## Expected artifact

Per-object GLBs, zip, a validated USD stage, a Blender scene.

## Check

USD stage validates with zero errors; Blender imports every object; honest time estimate vs actual recorded.

## Failure clue

Objects at mismatched scales or styles; kit blocks interactive users.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/873-nvidia-23-scene-kit-from-one-prompt.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:generate-a-matched-prop-kit-from-one-scene-idea provenance names 'nirholas three ws'
- requires [blender](../tool/blender.md) (`tool:blender`): method:generate-a-matched-prop-kit-from-one-scene-idea method names 'blender'
