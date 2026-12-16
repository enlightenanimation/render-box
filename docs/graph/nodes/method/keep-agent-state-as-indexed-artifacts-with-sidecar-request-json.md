# Keep agent state as indexed artifacts with sidecar request JSON

Method · `method:keep-agent-state-as-indexed-artifacts-with-sidecar-request-json`

Name every generated file N-slug.ext with a hidden sidecar request JSON beside it, keep durable JSON tiny (identity, intent, provenance), and let agents read progress from a directory listing instead of central status files.

- Source: https://github.com/neilsonnn/image-blaster/blob/4acb43ba126a12358f71838d1b1a05e856b10eaf/.claude/rules/project.md
- First published 2026-04-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/neilsonnn/image-blaster)
- Also called: artifact naming convention, disk-first state, resume metadata

## When to use

Agents generate many assets through slow providers and must resume, regenerate and inspect progress.

## Decide

No central manifest of files, counts or stages; derive them from the folder.

## Inputs

Project folder layout, provider request and response metadata.

## Method

Index 0 is the source; each regeneration takes the next index; write the request JSON before polling and update it on completion; list the folder to see state; resume from the sidecar.

## Expected artifact

A folder whose listing alone shows what was generated and what is pending.

## Check

Delete a central JSON and confirm the state can still be reconstructed from files.

## Failure clue

Status in a manifest disagrees with the files on disk.

## Provenance

https://github.com/neilsonnn/image-blaster .claude/rules/project.md; .cursor/rules/image-blast-composition.mdc

## Links

- part of [image-blaster](../repo/neilsonnn--image-blaster.md) (`repo:neilsonnn/image-blaster`): method:keep-agent-state-as-indexed-artifacts-with-sidecar-request-json provenance names 'neilsonnn image blaster'
