# Cycle generated variants of a selected element in the live page

Method · `method:cycle-generated-variants-of-a-selected-element-in-the-live-page`

Select an element in the running page, name a direction and count, and get model-written HTML+CSS variants hot-swapped through the dev server so the user flips between them in the browser and accepts one into source.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/CLAUDE.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: hmr variants, in-browser variants, live mode

## When to use

A user wants to explore alternatives for one element visually rather than by description.

## Decide

Reuse an already-running dev server; write variants only to configured files; accept writes back through a manual-edit applier.

## Inputs

A dev server with HMR or a static HTML file; a live config listing editable files.

## Method

Boot the helper; hand the element to the in-page overlay; generate N variants for the chosen action; hot-swap; user cycles and accepts; apply accepted markup to source; stop helpers.

## Expected artifact

Accepted variant committed to the source file.

## Check

The accepted variant renders identically after reload from source.

## Failure clue

Spawning a second dev server on a busy port; edits outside configured files.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/live.md, live-setup.md, generate.md; .claude/agents/impeccable-manual-edit-applier.md

## Links

- alternative to [Build genuinely different UI variants behind a picker](build-genuinely-different-ui-variants-behind-a-picker.md) (`method:build-genuinely-different-ui-variants-behind-a-picker`): variants generated into the live page through HMR instead of a coded picker
- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:cycle-generated-variants-of-a-selected-element-in-the-live-page provenance names 'pbakaus impeccable'
