---
name: render-pipeline-vfx-shot
description: The full ordered pipeline for visual-effects work on filmed plates, from script breakdown and shot names through camera and lens data, plate turnover, previs, matchmove, roto and paint, CG and effects, lighting, compositing, studio review and delivery to finishing. Load it when a job has several effects shots, a show or a client turnover; load render-box-vfx-shot-on-footage instead for one quick effect in one clip.
---

# VFX shot work on filmed plates: the pipeline

A show's effects shots move through eleven stages. Each stage is a **round of work on one world** per shot
(`render-box-worlds`): write source into a version, run, measure, and only a passed check lets the next stage read
it. Read `render-box` and `render-box-worlds` first. The single-shot method (solve, mattes, light, comp order) lives
in `render-box-vfx-shot-on-footage`; this skill is the order, the hand-offs and the checks around it.

**Owner rule: frames are film, not slides** (`render-studio-frames-are-film`). Slates, burn-ins and contact sheets
belong to review files and evidence, never to the delivered shot.

**Styles.** Footage with VFX is the home style: read `docs/styles/footage-with-vfx.md` before the first render and at
the comp stage; another style changes the stages its page names (look, comp finish, grain), never the tracking.

## Stage order

| # | Stage id | Writes | Skill or file | Check that ends the round |
|---|---|---|---|---|
| 1 | `breakdown` | `shots.json` (names, method, frame ranges) | [stages/breakdown.md](stages/breakdown.md) | every shot has one name, one method, one range |
| 2 | `capture` | `camera/<mode>.json`, `lens/<lens>.json` | [stages/capture.md](stages/capture.md) | framing chart read back; distortion fitted per lens |
| 3 | `turnover-<shot>` | `plates/<shot>/` linear frames, `colour.json` | [stages/turnover.md](stages/turnover.md) | round trip: pulled plate against editorial proxy |
| 4 | `previs-<shot>` | `previs/` cameras and clay frames | `render-studio-previs` | its framing and timing checks |
| 5 | `matchmove-<shot>` | `track/<shot>/camera.json`, proxy geometry | [stages/matchmove.md](stages/matchmove.md) | solve limits plus a three-distance stick test |
| 6 | `prep-<shot>` | `mattes/<shot>/`, `clean/<shot>/` | [stages/prep.md](stages/prep.md) | matte edge and clean-plate flicker in motion |
| 7 | `assets-anim` | models, rigs, caches, matte paintings | `render-studio-assets-matte`, `render-studio-animation` | their checks, against the solved camera |
| 8 | `lighting-<shot>` | lit element renders and passes | `render-box-vfx-shot-on-footage` (Light) | element levels within 2 per cent of the plate's |
| 9 | `comp-<shot>` | `comp/<shot>/` ungraded frames | `render-box-vfx-shot-on-footage` (Composite) | unchanged outside the effect; grain matched |
| 10 | `review-<shot>-v<n>` | review proxy and version note | [stages/review.md](stages/review.md) | the note's fields complete; WIP or FINAL marked |
| 11 | `delivery` | finals, proxies, textless and mattes | [stages/delivery.md](stages/delivery.md) | every final against the show's delivery list |

Stages 4 and 7 run only for shots whose method needs them (a removal needs no previs, no assets). Stage 4 runs
before the shoot when the effect drives the camera; otherwise after turnover, on the pulled plate's camera.

## Stage skills

The index's stage skill for each stage id (the shared skill holds the method; the rows and stage files above hold
what this kind adds): `breakdown` → `render-studio-brief`; `capture` → `render-studio-plate-matchmove`; `turnover` → `render-studio-plate-matchmove`; `previs` → `render-studio-previs`; `matchmove` → `render-studio-plate-matchmove`; `prep` → `render-studio-plate-matchmove`; `assets-anim` → `render-studio-animation`; `lighting` → `render-studio-lighting`; `comp` → `render-box-vfx-shot-on-footage`; `review` → `render-studio-review`; `delivery` → `render-studio-grade-deliver`.

## How a round runs

1. **Read** the stage file or skill, the style page, and the previous stage's approved outputs; nothing else.
2. **Write targets first**: the stage's check and its limit, in the shot's `look.md` (a line that would fit any
   shot is replaced).
3. **Make** with the operations the stage names, lowest rung first (`render-box-vfx-shot-on-footage` gives the
   ladder: grey ball, shadow, light, occlusion, finish).
4. **Measure** with the named check; a failure names its cause and the next change, and the round reruns.
5. **Hand off** only the files in the Writes column; a later stage never edits an earlier stage's files: it sends a
   note back and that stage reruns.

## What travels with every shot

- **One name** from the breakdown on every file, render and note (show, sequence, shot, task, version).
- **One working colour space** chosen at turnover, scene-linear, with the editorial proxy's look as a sidecar, never
  baked in. Comp returns ungraded frames; the grade happens at finishing.
- **Frame ranges with handles** fixed at breakdown; no stage retimes.
- **The plate is never altered outside the effect area**: `measure.visual` against the plate proves it at comp and
  at delivery, on lossless frames: a lossy encode of the comp re-quantises the whole picture and fails the null
  test outside the effect.

## Rerun rule

A changed plate reruns turnover and everything after it. A changed solve reruns lighting and comp, not prep. A
changed matte reruns comp only. A studio note on a FINAL version reopens only the stage the note names.

## Stages a practitioner source does not yet cover

Practice from forums and repositories covers ingest, roto, solve and naming; nothing yet read covers VFX layout as
its own stage, plate handle lengths or a vendor's internal dailies. Those parts follow the studio pages in
[SOURCES.md](SOURCES.md) and are marked there; do not invent values for them.

## Ask the index when unsure

- "How do I solve a camera for a handheld plate with a person walking through?"
- "Which operation gives a soft hair matte from a hard segment mask?"
- "How do I prove a composite changed nothing outside the effect area?"

## Hosted

Hosted: the maker line waits for the frontier-first decision. Meanwhile every stage runs on the open engine with
the operations named in its file.

Read [lessons.md](lessons.md) before the first round; add a line when a run teaches something this skill missed.
