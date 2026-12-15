# Pin vendored agent skills with an upstream manifest

Method · `method:pin-vendored-agent-skills-with-an-upstream-manifest`

Each skill copied into a project carries a manifest naming the upstream repository, the exact revision and every copied file with its sha256, so updates and drift are checkable.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.claude/skills/blender-image-to-3d/UPSTREAM.json
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: pinned skills, skill provenance, vendoring skills

## When to use

A project copies third-party agent skills into its own skills folder.

## Decide

Vendor by exact revision and per-file hash, keep the upstream licence beside it, never edit copies silently.

## Inputs

Upstream repo URL, commit, file list.

## Method

Write UPSTREAM.json with repository, revision and one entry per file (source path, local path, sha256); copy the LICENSE; to update, refetch at a new revision and rewrite the manifest.

## Expected artifact

UPSTREAM.json plus LICENSE next to each vendored skill.

## Check

Hash each local file and compare to the manifest.

## Failure clue

Local edits that no longer match their hash; skills with no licence.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/game/.claude/skills/blender-image-to-3d/UPSTREAM.json

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:pin-vendored-agent-skills-with-an-upstream-manifest provenance names 'roam game org road machiners'
