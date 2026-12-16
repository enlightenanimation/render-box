# Route and gate auto-rigging by subject class

Method · `method:route-and-gate-auto-rigging-by-subject-class`

Classify a model before rigging (humanoid, quadruped, limbless object, multi-piece), refuse unriggable input before any worker call, prepare compressed input, then check the rigged result.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/130-forge-hardening-30-rig-tool.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: auto rig, draco decode before rig, rig routing, unriggable refusal
- 'auto rig' also names, in rank order: `skill:render-box-rigged-character-and-motion-cycle`, `method:image-to-3d-character`, `repo:jasongzy/make-it-animatable`, `repo:yfde/anymate`

## When to use

An automatic rig step receives arbitrary user GLBs.

## Decide

Humanoid to the humanoid rigger, creature to the non-human rigger, limbless or disconnected pieces refused with a reason; already-rigged and oversized files answered directly.

## Inputs

A GLB, the prompt or label that produced it, size limits.

## Method

Decode Draco and meshopt before the worker reads the file; detect existing skins; classify subject from the prompt head noun or a classifier; refuse objects before spending; on return, check skeleton presence, valid skin weights, and that a standard clip retargets without the mesh exploding; failed calls do not consume allowance.

## Expected artifact

A rigged GLB that plays a stock animation, or a refusal sentence with an alternative.

## Check

Tests: limbless object refused pre-worker; compressed input decoded before send; live runs on a humanoid, a quadruped, an object and a multi-piece model.

## Failure clue

Bind pose with no motion after rigging; vertices flying on the first frame; worker errors surfacing as an unrelated "not configured" message.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/130-forge-hardening-30-rig-tool.md; 944-best3d-03-rig-anything.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:route-and-gate-auto-rigging-by-subject-class provenance names 'nirholas three ws'
- part of [UniRig](../repo/vast-ai-research--unirig.md) (`repo:vast-ai-research/unirig`): read in nirholas/three.ws at 3c76d2481b49: prompts/awaiting-owner/130-forge-hardening-30-rig-tool.md names 'unirig'

## Linked from

- [Rigged result check: skeleton, weights, retarget](../verifier/rigged-result-skeleton-weights-retarget-check.md) (`verifier:rigged-result-skeleton-weights-retarget-check`) verifies this
