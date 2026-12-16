# Iterate an engine scene from cheap stills to a measured final render

Method · `method:iterate-a-vork-scene-from-cheap-stills-to-measured-final-render`

Keep a session open, inspect one cheap still after each scene edit, judge materials with a path-traced profile, check animation on a contact sheet, measure the approved still against each request item.

- Source: https://github.com/voyager-so/vork/blob/ec1eccc87a21fdc5abbf95e117cdfb89a34fc6a6/skills/vork/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/voyager-so/vork)
- Also called: contact audit, render iteration, vork scene

## When to use

An agent renders stills, animation or VFX with a scripted engine.

## Decide

Use previs profiles for framing and blocking, path/final profiles for look; scanned or licensed assets for natural things, primitives only for blocking.

## Inputs

scene.json, render profiles, licensed assets, the request checklist.

## Method

Read matching references first; edit; render a cheap still; for contact (feet, hands, props) compute positions per frame in the touched object's frame; start fog at optical depth about 0.2 and compare with a no-fog frame; review a contact sheet; crop and measure colour against expected light before approving; render parallel chunks from frame zero and stitch; require exit zero and fresh metadata; report omissions.

## Expected artifact

Approved still, contact sheet and final MP4 with render metadata.

## Check

Exit code zero; metadata fresher than the scene; measured crops match the lighting the request implies; no penetration in contact audit.

## Failure clue

Trusting an impression of your own picture; fog density guessed without the optical-depth rule; silently dropping a request item.

## Provenance

voyager-so/vork skills/vork/SKILL.md and docs/help/*.md

## Links

- part of [vork](../repo/voyager-so--vork.md) (`repo:voyager-so/vork`): method:iterate-a-vork-scene-from-cheap-stills-to-measured-final-render provenance names 'voyager so vork'
- uses [JSON](../format/json.md) (`format:json`): method:iterate-a-vork-scene-from-cheap-stills-to-measured-final-render inputs names 'json'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:iterate-a-vork-scene-from-cheap-stills-to-measured-final-render expected_artifact names 'mp4'

## Linked from

- [Render benchmarks against Eevee, Remotion and 2D engines](../verifier/vork-render-benchmarks-against-eevee-remotion-and-2d-engines.md) (`verifier:vork-render-benchmarks-against-eevee-remotion-and-2d-engines`) verifies this
