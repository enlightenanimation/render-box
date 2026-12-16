# Run an issue-to-release agent factory with one human approver

Method · `method:run-an-issue-to-release-agent-factory-with-one-human-approver`

Public issues become kanban cards that agent stages design, build, test and harden; one committee member plays builds and approves; agent checks carry most QA.

- Source: https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/docs/process.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/ROAM-game-org/road-machiners)
- Also called: agent kanban, agent stages, issue to release pipeline, software factory

## When to use

You want agents to turn a public backlog into shipped changes while one person only approves playable results.

## Decide

One agent session owns each stage (triage, design, implement, test, harden, merge); hard checks run only at fixed checkpoints; slow deep verification runs only after the human approves.

## Inputs

Triaged issues or voted proposals, a game repo with docs-first rules, a ledger and state file, agent containers.

## Method

Each stage reads the docs that cover its task first; agents work in throwaway clones and push only after a diff guard; every fact the factory acts on comes from a structured record (ledger, state, typed error, API field), never parsed back from text it wrote; the human approves in chat; approved work collects on dev and ships as a release.

## Expected artifact

Cards moving through columns, per-stage logs, a ledger line per job, approval posts with screenshots, releases.

## Check

Diff guard refuses edits to CI and factory folders; the full game suite must pass on the exact commit before dev accepts a push.

## Failure clue

Facts recovered by parsing comments or logs drift; agents asked about branches they cannot see stall; the approver becomes the only QA.

## Provenance

https://github.com/ROAM-game-org/road-machiners/blob/29f6415f67c2e059ece507d99e64e8c701794de3/factory/docs/process.md ; factory/CLAUDE.md ; factory/prompts/

## Links

- part of [road-machiners](../repo/roam-game-org--road-machiners.md) (`repo:roam-game-org/road-machiners`): method:run-an-issue-to-release-agent-factory-with-one-human-approver provenance names 'roam game org road machiners'

## Linked from

- [Release playtest with seeded replay and bounded fix plays](release-playtest-with-seeded-replay-and-bounded-fix-plays.md) (`method:release-playtest-with-seeded-replay-and-bounded-fix-plays`) part of this
