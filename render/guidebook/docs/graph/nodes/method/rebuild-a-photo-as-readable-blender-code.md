# Rebuild a photo as readable Blender code

Method · `method:rebuild-a-photo-as-readable-blender-code`

Have an agent write a Blender script that reproduces a photo's scene, then compare renders with the photo before rendering new views.

- Source: https://github.com/chingswy/unrender/blob/9b9a61d69f242a5b1cee5bbc949e0aaed88e5065/SKILL.md
- First published 2026-12-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/chingswy/unrender)
- Also called: inverse graphics by code, photo-matched historical reconstruction, unrender, 老照片对点复原建筑
- 'unrender' also names, in rank order: `repo:chingswy/unrender`, `project:unrender`

## When to use

New camera views of a photographed scene are needed and the result must stay editable.

## Decide

Write the scene as code (primitives, materials, lights, camera) instead of running a reconstruction or world model.

## Inputs

One photo, Blender, a camera guess.

## Method

Agent drafts a bpy script; render from the matched camera; compare with the photo side by side; edit geometry, materials and light; then move the camera for new views. For a lost building, solve each period photograph's camera from named matched points before judging geometry.

## Expected artifact

A readable .py scene script, matched render, new-view renders.

## Check

Matched-camera render overlaid on the photo (op:measure.visual or a side-by-side sheet) shows aligned layout and similar lighting.

## Failure clue

New views reveal missing back sides or flat cards, since only the photographed side was modelled.

## Provenance

saved reference; github.com/chingswy/unrender

## Links

- part of [unrender](../repo/chingswy--unrender.md) (`repo:chingswy/unrender`): method:rebuild-a-photo-as-readable-blender-code provenance names 'chingswy unrender'
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): method:rebuild-a-photo-as-readable-blender-code check names measure.visual

## Linked from

- [Generate an orthographic view sheet first, then each view alone at full resolution](generate-an-orthographic-view-sheet-then-full-resolution-single-views.md) (`method:generate-an-orthographic-view-sheet-then-full-resolution-single-views`) uses this
