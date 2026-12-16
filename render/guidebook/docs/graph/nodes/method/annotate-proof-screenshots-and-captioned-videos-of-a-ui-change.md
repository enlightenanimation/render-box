# Annotate proof screenshots and captioned videos of a UI change

Method · `method:annotate-proof-screenshots-and-captioned-videos-of-a-ui-change`

Prove a visual change with captured stills or a recording, marked with measured arrows, outlines, spacing brackets and burned-in captions, keeping the raw capture as evidence.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: PR screenshots, annotated video, visual proof
- 'visual proof' also names, in rank order: `skill:render-box-explainer`

## When to use

A change alters something visible (layout, state, motion) and a reviewer must see it.

## Decide

Stills when a state proves the claim; a recording only when motion is the claim; capture every changed error, empty and loading state.

## Inputs

Running build, list of changed states, element geometry from the page or native view.

## Method

Capture through the platform's normal path; measure target geometry and draw marks with one SVG renderer; composite marks before zoom, keep captions fixed in the viewport; re-measure after scroll or layout change; keep the raw file and attach the polished MP4; scan for private content before publishing.

## Expected artifact

Annotated PNGs and a captioned MP4 plus the raw capture.

## Check

Open the final file and confirm every mark sits on the element it names and no stale mark survives movement.

## Failure clue

Arrows pointing at moved elements, captions covering the claim, private data in the frame.

## Provenance

repo:openclaw/openclaw .agents/skills/proof-video/SKILL.md, .agents/skills/control-ui-e2e/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:annotate-proof-screenshots-and-captioned-videos-of-a-ui-change provenance names 'openclaw openclaw'
