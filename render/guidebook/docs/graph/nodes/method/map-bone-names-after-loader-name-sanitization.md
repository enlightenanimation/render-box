# Map bone names after the loader sanitizes them

Method · `method:map-bone-names-after-loader-name-sanitization`

Canonical-skeleton retargeting must match the names the runtime actually sees; three.js strips characters like ":" from node names, so map the sanitized spelling too, and make gates and diagnostics use the same view.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/116-forge-hardening-16-trellis2-lane-diagnosis.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: HumanIK Character1:Hips, bone name canonicalization, sanitizeNodeName retarget

## When to use

Retargeting a shared clip library onto user rigs from many DCC conventions (Mixamo, HumanIK, Maya, VRM).

## Decide

Normalize names after the loader's sanitization, not from raw glTF text; one name map shared by runtime, gates and diagnostics.

## Inputs

Rig node names as loaded at runtime; canonical bone map.

## Method

Load each test rig through the real loader; record sanitized names; extend the canonical map for each convention; run the coverage gate and diagnostic tool against the same loaded names; audit a corpus for systematic misses.

## Expected artifact

A canonicalization table and a coverage report per convention.

## Check

Every convention in the corpus maps its core bones and plays idle and walk; gates and diagnostic tool agree.

## Failure clue

Avatar stands in bind pose with no error; a gate passes while the runtime maps nothing.

## Provenance

nirholas/three.ws@3c76d24 prompts/finish/_context/plan-specs/avatar-humanik-sanitized-bone-names.md; incomplete/751-plan-forge-quality-bench-fleet-ceilings-remeasure.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:map-bone-names-after-loader-name-sanitization provenance names 'nirholas three ws'
- uses [three](../tool/three.md) (`tool:three`): method:map-bone-names-after-loader-name-sanitization summary names 'three'

## Linked from

- [Idle and walk limb-motion sweep across bone conventions](../verifier/idle-walk-limb-motion-sweep-across-bone-conventions.md) (`verifier:idle-walk-limb-motion-sweep-across-bone-conventions`) verifies this
