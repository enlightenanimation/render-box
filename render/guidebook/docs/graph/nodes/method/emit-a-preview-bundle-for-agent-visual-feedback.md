# Emit a preview bundle for agent visual feedback

Method · `method:emit-a-preview-bundle-for-agent-visual-feedback`

Intermediate results from any tool harness are written as a directory with a machine manifest, a human summary and small real artifacts (hero still, gallery, short clip, diff JSON) so one viewer and the agent loop can inspect them.

- Source: https://github.com/hkuds/cli-anything/blob/34f519533bc175d2fe287ab8316b0dd99bb9cc43/cli-anything-plugin/guides/preview-methodology.md
- First published 2026-03-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/CLI-Anything)
- Also called: intermediate preview, live session trajectory, manifest.json summary.json, preview bundle, preview protocol

## When to use

An agent edits a video, CAD part, 3D scene or GPU capture and needs to look at progress cheaply between edits.

## Decide

Standardise the preview artifact, not the renderer: previews still come from the real software, low resolution and cacheable.

## Inputs

Harness session state; the app's own thumbnail/screenshot/render path.

## Method

1) Render small previews with the real backend. 2) Write bundle_dir/manifest.json (contract: artifacts, roles, source state hash), summary.json (what changed), artifacts/. 3) For live work append each step to trajectory.json beside the session. 4) The host decides which artifacts to attach back to model context.

## Expected artifact

A preview bundle directory per step, plus an append-only trajectory for live sessions.

## Check

Bundle validates headless against the manifest schema; artifacts open and match the recorded source state.

## Failure clue

Previews drawn by a reimplementation that drifts from the final render; bundles too large for an agent loop.

## Provenance

https://github.com/HKUDS/CLI-Anything/tree/34f519533bc175d2fe287ab8316b0dd99bb9cc43/docs/PREVIEW_PROTOCOL.md

## Links

- part of [CLI-Anything](../repo/hkuds--cli-anything.md) (`repo:hkuds/cli-anything`): method:emit-a-preview-bundle-for-agent-visual-feedback provenance names 'hkuds cli anything'
- uses [JSON](../format/json.md) (`format:json`): method:emit-a-preview-bundle-for-agent-visual-feedback summary names 'json'
- uses [MP4](../format/mp4.md) (`format:mp4`): read in hkuds/cli-anything at 34f519533bc1: cli-anything-plugin/guides/auto-save-dry-run.md names 'mp4'
