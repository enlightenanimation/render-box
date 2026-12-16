# Build LEGO models as LDraw from checked JSON placement plans

Method · `method:build-lego-models-as-ldraw-from-checked-json-placement-plans`

Write a brick model as named placements that seat on real studs, sockets or Technic ports; a tool computes positions, checks the assembly, renders previews and only then emits the MPD.

- Source: https://github.com/anteloc/ldraw-nova/blob/4070dfeab438a75719a9777b49be52a38c654f2b/.agents/skills/ldraw-nova/SKILL.md
- First published 2026-09-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/anteloc/ldraw-nova)
- Also called: brick model agent, ldraw plan, lego from json, mpd generation

## When to use

An agent must produce a buildable brick model (LDraw .ldr/.mpd) from a brief rather than hand-typed coordinates and matrices.

## Decide

Use relational position modes (on a part, on a named face and stud, under, join, attach) over explicit coordinates; default to sideways (SNOT) construction unless the brief says otherwise; search curated construction lessons before looking up single parts.

## Inputs

Brief (subject, scale, silhouette, required features, palette, poses); the parts library with indexed stud/socket metadata; the lesson corpus.

## Method

Record stage timings from the start; search the lesson corpus by role and adapt a principle, not a whole example; write model.plan.json (or a generator script) of sections, steps and placements with exactly one position mode each; build, read the first error with its placement path, fix and rebuild; review renders against the brief; for vehicles run a before/after silhouette pass; finalize with title, author, licence and keywords; deliver the MPD, timing metrics and inspection boards.

## Expected artifact

ai-NAME.mpd plus metrics.md and mosaic inspection boards; an internal plan JSON that rebuilds the same model.

## Check

Build reports checks_passed with no errors; the BOM from the plan matches the renderer's BOM; previews from several sides and the underside match the brief.

## Failure clue

Parts placed by rotating next to a wall without a real connection; floating groups; piece-by-piece part search producing a model with no recognisable silhouette; parsing raw .dat files instead of the indexed metadata.

## Provenance

anteloc/ldraw-nova .agents/skills/ldraw-nova/SKILL.md, write-plans/SKILL.md, fix-build-errors/SKILL.md, find-constructions-and-parts/SKILL.md, prompts/ldraw-generative-tooling.md

## Links

- part of [ldraw-nova](../repo/anteloc--ldraw-nova.md) (`repo:anteloc/ldraw-nova`): method:build-lego-models-as-ldraw-from-checked-json-placement-plans trigger names 'ldraw'
- uses [LDraw](../format/ldraw.md) (`format:ldraw`): method:build-lego-models-as-ldraw-from-checked-json-placement-plans summary names 'mpd'
- uses [LeoCAD](../repo/leozide--leocad.md) (`repo:leozide/leocad`): read in anteloc/ldraw-nova at 4070dfeab438: README.md names 'leozide leocad'

## Linked from

- [Blind five-dimension rubric for agent-built models](../verifier/blind-five-dimension-rubric-for-agent-built-models.md) (`verifier:blind-five-dimension-rubric-for-agent-built-models`) verifies this
- [LDraw plan assembly and BOM checks](../verifier/ldraw-plan-assembly-and-bom-checks.md) (`verifier:ldraw-plan-assembly-and-bom-checks`) verifies this
