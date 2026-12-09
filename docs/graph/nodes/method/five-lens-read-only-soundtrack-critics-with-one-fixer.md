# Review a soundtrack with five read-only critic lenses and one fixer

Method · `method:five-lens-read-only-soundtrack-critics-with-one-fixer`

Five critics who measure rather than hear (sync, edges, masking and density, tonal comfort, director arc) return ranked issues with exact operations; one fixer agent alone applies them to the sound design file.

- Source: https://github.com/Leonxlnx/earshot/tree/7a7f7c5c70d4a763a1eca4b3666af7c77e313f97/skills/real-sound/templates/prompts
- Also called: audio critics, sound design fix round, soundtrack review agents

## When to use

A code-made video has a designed soundtrack (licensed recordings or synthesized) that needs a quality pass.

## Decide

Separate judgement by lens and keep a single writer so fixes do not conflict.

## Inputs

Rendered film, sound design JSON, measurement commands (onsets, loudness, spectra).

## Method

Run five critics read-only, each with one lens and measurement tools; each returns ranked issues with exact edit operations; the fixer applies them in one round, re-renders and re-measures; repeat once if needed.

## Expected artifact

A revised sound design and mix with an issue log.

## Check

Re-measured sync offsets, clicks, masking and loudness fall within targets.

## Failure clue

Two agents edit the design at once and undo each other's fixes.

## Provenance

skills/real-sound/templates/prompts/critic_*.md ; fixer.md

## Links

- alternative to [Fan out bounded reviewers and reconcile structured findings](fan-out-bounded-reviewers-and-reconcile-structured-findings.md) (`method:fan-out-bounded-reviewers-and-reconcile-structured-findings`): fixed audio-specific lenses with a single writer
- part of [earshot](../repo/leonxlnx--earshot.md) (`repo:leonxlnx/earshot`)
