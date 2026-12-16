---
name: render-pipeline-game-cinematics
description: The full ordered pipeline for real-time and game cinematics - in-engine cutscenes, story scenes between gameplay, real-time animated shorts and pre-rendered cinematics made in an engine - from the cut planned as data through previs, performance (body and face), lighting masters, the engine sequence with its gameplay hand-off, rendering with warm-up, review, sound and delivery. Load it when a scene is built and played in a game engine or a real-time scene graph (Godot, three.js, Blender's real-time path on a GPU machine); load render-box-game-trailer-and-store-capsule for a trailer cut from gameplay captures.
---

# Real-time and game cinematics: the pipeline

A cinematic is a film whose shots live in an engine scene: cameras, characters, lights and effects are tracks on a
sequence, and the same scene can play inside the game or be rendered out. Nine stages, each a **round of work on
one world** (`render-box-worlds`): write source, run, measure, hand on only what passed. Read `render-box` and
`render-box-worlds` first; read `render-box-game-engines-physics` before choosing an engine (what the open image runs
and on which renderer) and `render-box-threejs` for a web scene.

**Two delivery routes, chosen at the plan.** *In-engine*: the sequence ships inside the game and plays live, so it
must hold the game's frame rate and hand control back smoothly. *Pre-rendered*: the sequence is rendered to video
at film quality and played as a movie. Many shows use both; every shot names its route.

**Owner rule: frames are film, not slides** (`render-studio-frames-are-film`): no interface on a cinematic frame
unless the brief asks for the game's own interface in shot, and then it is part of the scene.

**Styles.** Read the chosen style's file (`docs/styles/<style-slug>.md`) at previs and at the lighting masters;
stylised 3D, toon and cel, and low-poly styles change materials, lighting and line work, never the timing rules.

## Stage order

| # | Stage id | Writes | Skill or file | Check that ends the round |
|---|---|---|---|---|
| 1 | `plan` | `cut.json` (shots, route, engine, frame ranges, triggers) | [stages/plan.md](stages/plan.md) | every shot has a route, a range and an owner |
| 2 | `previs-<shot>` | blocking cameras and timing | `render-studio-previs` | its framing and timing checks; timing locked |
| 3 | `voice` | recorded or synthesised lines, picked takes | `render-studio-voice` | its checks; line lengths fit the locked timing |
| 4 | `performance-<shot>` | body motion, face curves, retargeted clips | [stages/performance.md](stages/performance.md) and `render-studio-animation` | foot skate, jerk and lip timing measured |
| 5 | `light-masters` | a lighting master per location and time of day | [stages/light-masters.md](stages/light-masters.md) | each master approved on its key shots |
| 6 | `sequence` | the engine scene and sequence, gameplay hand-off | [stages/sequence.md](stages/sequence.md) | plays through; cuts on the planned frames; blends in and out |
| 7 | `render-<shot>` | frames (pre-rendered) or a captured playthrough (in-engine) | [stages/render.md](stages/render.md) | no first-frame pop, no cut flash, frame budget held |
| 8 | `edit` | the cut, one version per round (`edit-r<n>`) | `render-studio-edit` | its checks |
| 9 | `mix` | the mix against the locked cut | `render-studio-mix` | its checks |
| 10 | `grade-deliver` | the movie (pre-rendered) or the in-engine build's capture | `render-studio-grade-deliver` | every check rerun on the delivered bytes |

## Stage skills

The index's stage skill for each stage id (the shared skill holds the method; the rows and stage files above hold
what this kind adds): `plan` → `render-studio-brief`; `previs` → `render-studio-previs`; `voice` → `render-studio-voice`; `performance` → `render-studio-animation`; `light-masters` → `render-studio-lighting`; `sequence` → `render-box-game-trailer-and-store-capsule`; `render` → `render-box-game-trailer-and-store-capsule`; `edit` → `render-studio-edit`; `mix` → `render-studio-mix`; `grade-deliver` → `render-studio-grade-deliver`.

## How a round runs

1. **Read** the stage file or skill, the style page and the previous stage's approved files only.
2. **Write targets first** in `look.md`: the check and its limit for this round.
3. **Make** in the engine by script (scenes as text, built headless), the smallest whole thing first: one shot
   blocked end to end before any is polished.
4. **Measure**; a fail names its cause and the next change, and the round reruns.
5. **Hand off** only the Writes files; notes go back to the stage that owns a file.

## What travels through every stage

- **`cut.json`**, the cut as data: every shot's id, route, first and last frame, camera, characters, location and
  lighting master, and the gameplay event that starts or ends the scene.
- **Timing locked after previs**: animation, voice and effects fit the locked frames; nobody retimes downstream.
- **Exclusive end frames**: a range 0 to 50 means frames 0 to 49; write it so in `cut.json` and keep it.
- **One character binding per scene**: the same actor object across shots, so a shot change never swaps a body.

## Rerun rule

A changed cut reruns `sequence` and everything after it. A changed lighting master reruns `render` for the shots
that use it. A changed performance reruns its shots' `render` only.

## Stages a practitioner source does not yet cover

Repository practice covers Unreal sequencing, Godot playback and engine lighting; no forum practice is folded in
yet, and no source read gives a gameplay-to-cinematic hand-off rule for engines other than Unreal. Marked in
[SOURCES.md](SOURCES.md).

## Ask the index when unsure

- "How do I render a Godot scene to film frames headless?"
- "How do I put captured motion on a figure and check its feet?"
- "How do I make face curves from a spoken line?"

## Hosted

Hosted: the maker line waits for the frontier-first decision. Meanwhile every stage runs on the open engine with
the operations named in its file.

Read [lessons.md](lessons.md) before the first round; add a line when a run teaches something this skill missed.
