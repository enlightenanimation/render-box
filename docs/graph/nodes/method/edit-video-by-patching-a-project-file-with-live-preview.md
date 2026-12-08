# Edit video by patching a project file with live preview

Method · `method:edit-video-by-patching-a-project-file-with-live-preview`

Let an agent edit a non-linear video timeline by patching one project JSON (or matching API calls) while the open browser editor reloads within a fraction of a second and preview and export share one compositor.

- Source: https://github.com/ronak-create/fablecut
- Also called: agent video editor, fablecut, mcp video editing, project.json timeline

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

- alternative to [Hand off a code-made cut as an editable editor draft](hand-off-a-code-made-cut-as-an-editable-nle-draft.md) (`method:hand-off-a-code-made-cut-as-an-editable-nle-draft`): both give an agent an editable timeline; this one edits a live schema instead of exporting a draft
- part of [FableCut](../repo/ronak-create--fablecut.md) (`repo:ronak-create/fablecut`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
