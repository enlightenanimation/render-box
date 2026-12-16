# Triage a game remake for store compliance

Method · `method:triage-a-game-remake-for-store-compliance`

Classify a remixed game green, yellow or red by a compliance audit; skip, patch in place, or detach into a fresh scratch-authored project with a provenance record.

- Source: https://github.com/nexu-io/opengame/blob/fc53426b337effa58685e84f65fc3cda859370d3/.agents/skills/opengame-original-remake/SKILL.md
- Licence: Apache-2.0
- First published 2026-11-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/opengame)
- Also called: clean-room remake, compliance audit, original remake, provenance.json

## When to use

A user wants a commercial release of a game built from a template or a known genre reference.

## Decide

Green skips rewrite; yellow patches store compliance surgically; red explains concrete reasons and starts a new project.

## Inputs

Existing game project, compliance audit output, target store.

## Method

Run the audit with file digests; act by colour; write files through the studio tools; validate, playtest and capture a cover; record provenance; state that automated checks are a pre-submission aid, not legal advice.

## Expected artifact

A ready game plus provenance and an audit report.

## Check

Audit re-run is green; playtest passes.

## Failure clue

Calling a remake original without the audit; hijacking casual non-commercial remixes.

## Provenance

nexu-io/opengame .agents/skills/opengame-original-remake/SKILL.md

## Links

- part of [opengame](../repo/nexu-io--opengame.md) (`repo:nexu-io/opengame`): method:triage-a-game-remake-for-store-compliance provenance names 'nexu io opengame'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
