# Edit video by patching a project file with live preview

Method · `method:edit-video-by-patching-a-project-file-with-live-preview`

Let an agent edit a non-linear video timeline by patching one project JSON (or matching API calls) while the open browser editor reloads within a fraction of a second and preview and export share one compositor.

- Source: https://github.com/ronak-create/fablecut/blob/4b8570074cc90f46316016120f11b6cf2d157944/app.js
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/ronak-create/FableCut)
- Also called: agent video editor, fablecut, mcp video editing, project.json timeline
- 'fablecut' also names, in rank order: `repo:ronak-create/fablecut`

## When to use

An agent must cut, caption, grade and export video in an editor a person can watch.

## Decide

Use small patch operations for token efficiency; keep preview and export on the same path.

## Inputs

Media, project schema, the editor's MCP or REST surface.

## Method

Read the schema; apply timeline patches (add, trim, move, transitions, keyframes, speed ramps, captions); watch the live reload; export through the same compositor.

## Expected artifact

project.json and the exported MP4.

## Check

Exported frames match the preview at sampled times.

## Failure clue

Rewriting the whole project for one change; schema edits without updating the manual.

## Provenance

ronak-create/fablecut CLAUDE.md, AGENTS.md, skills/edit-video

## Links

- part of [FableCut](../repo/ronak-create--fablecut.md) (`repo:ronak-create/fablecut`): method:edit-video-by-patching-a-project-file-with-live-preview provenance names 'ronak create fablecut'
- verifies [MP4](../format/mp4.md) (`format:mp4`): method:edit-video-by-patching-a-project-file-with-live-preview expected_artifact names 'mp4'
