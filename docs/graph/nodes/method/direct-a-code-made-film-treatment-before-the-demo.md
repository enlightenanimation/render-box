# Write the treatment before opening the style's demo

Method · `method:direct-a-code-made-film-treatment-before-the-demo`

Code-made film workflow: one round of questions, a treatment with three candidate structures, proven look frames, then production, one fix round, and a check that the film differs from the style's demo.

- Source: https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/AGENTS.md
- First published 2026-09-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/lemomo-ai/lemo-opuscar)
- Also called: film treatment first, not the demo again, style library film workflow

## When to use

An agent must make a short film in a fixed visual style that ships with a worked demo.

## Decide

Keep the style's invariants fixed but derive story, shots, score shape and ending from the user's topic; read the demo only after the treatment exists.

## Inputs

Style rules file, the user's topic and material, a benchmark reference work chosen for this topic.

## Method

Ask all open questions in one message; write a treatment (three structures and the pick, logline, shot list with reasons, second-by-second beats, cue map, sound table, subtitle design); render style frames with the real drawing code; produce voice, score, picture, mix; run checks; fix everything in one round; compare against the demo on six axes.

## Expected artifact

Film mp4 at about -14 LUFS, poster, srt, TREATMENT.md, CREDITS, source with a one-command build script.

## Check

At least four of six axes (structure, opening, signature shot, camera path, score shape, ending) differ from the demo; delivery checks pass.

## Failure clue

Film retells the demo's arc with a new topic pasted in; questions trickle in over several turns; fades and hard cuts instead of in-medium transitions.

## Provenance

github.com/lemomo-ai/lemo-opuscar @439b98af (AGENTS.md, DIRECTOR.md, TECHNIQUE.md, styles/*/demo)

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`): method:direct-a-code-made-film-treatment-before-the-demo provenance names 'lemomo ai lemo opuscar'
- uses [three](../tool/three.md) (`tool:three`): method:direct-a-code-made-film-treatment-before-the-demo summary names 'three'

## Linked from

- [Code-made film delivery gate](../verifier/code-film-delivery-gate.md) (`verifier:code-film-delivery-gate`) verifies this
