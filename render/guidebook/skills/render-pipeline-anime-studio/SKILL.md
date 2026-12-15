---
name: render-pipeline-anime-studio
description: Make an anime-studio film or cut on Render Box in the order Japanese studios work - brief, script, character and colour design, cut-numbered storyboard (e-konte), layout, key animation (genga), in-betweens (douga), backgrounds, colour and finishing (shiage), photography (satsuei), edit, sound, grade and delivery - each stage a round on one world that ends on a measured check. Load it for any anime opening, episode cut or anime-style short; it names the stage skill for each round.
---

# Anime studio production

The pipeline for drawn anime, as studios run it: every picture is a drawing, timed on a timing sheet, painted to a
colour model and composited over a painted background by a photography stage. Read `render-box-worlds` for worlds
and calls, `render-studio-frames-are-film` for the owner rule (frames are film, not slides: picture and sound tell
the story), and the style page `docs/styles/anime.md` for the look; its Production lines (thread pipeline-styles)
say what each sub-look changes per stage. The pipeline row is `anime-studio` in the docs index's pipelines.

## How to run it

Each stage is a **round**: open the world, make the stage's files, run its check, and commit only when the check
passes; a failed check sends the work back to the round that made the fault (`docs/loop.md`). Work cut by cut: a
**cut** is one camera set-up with a number (C001, C002 ...) that every later stage files its work under. The cut
list and seconds per cut are fixed at the e-konte and only the edit may change them.

**Hosted.** Where a row says "frontier first", follow `render-box-generators`, section "Hosted: frontier first": one
shot on a frontier model chosen live with `gen_models`, judged by the same check, then edit or repair, then replace
with the open route. Drawings that must hold timing (keys, in-betweens) stay on the open route.

## The rounds

| # | Stage id | Makes | Skill | Ends on |
|---|---|---|---|---|
| 1 | `brief` | brief, premise, length, delivery | `render-studio-brief` | brief lock |
| 2 | `script` | script to time | `render-studio-script` | read time fits the runtime |
| 3 | `design` | model sheets, colour model, colour script | `render-studio-look-dev` | design lock (below) |
| 4 | `e-konte` | cut-numbered board with seconds per cut | `render-studio-storyboard` | every cut numbered and timed |
| 5 | `layout` | one layout per cut: frame, characters, background guide, camera | `render-studio-layout` | layout check (below) |
| 6 | `genga` | key drawings and the timing sheet per cut | `stages/genga.md` | `cel_check.py` sheet check on the key test |
| 7 | `douga` | every drawing between the keys, clean line | `stages/douga.md` | sheet, line and colour checks |
| 8 | `backgrounds` | one painted background per cut from its guide | `render-studio-layout` | perspective and art-board check (below) |
| 9 | `shiage` | frames painted to the colour model, shadow tones | `stages/shiage.md` | `image.palette_lock` locked |
| 10 | `satsuei` | cels over backgrounds, camera work, light effects | `stages/satsuei.md` | rushes check per cut |
| 11 | `edit` | the cut replaced shot by shot, picture lock | `render-studio-edit` | `measure.cuts` against the cut list |
| 12 | `sound` | voice, score, effects, mix | `render-studio-mix` | loudness and true peak at target |
| 13 | `grade-deliver` | one grade, the masters | `render-studio-grade-deliver` | `media.verify` on every file |
| 14 | `review` | each version approved or sent back | `render-studio-review` | a signed note per version |

## What anime changes in the stages it shares

**3 design.** Model sheets: front, three-quarter, side and back of each character, the expressions the script needs,
and a size line-up. The colour model is one swatch file per character: base, shadow and highlight of every
material, as #rrggbb, plus a night or sunset variant when the script needs one; the shadow tone is a darker,
slightly cooler copy of each base. Check: `image.palette_lock` with `palette` set to the swatches on the model sheet
render is locked, and each material quantises to two or three colours. Hosted: character sheet image, frontier first.

**4 e-konte.** Five columns per row: cut number, rough frame, action, dialogue, seconds and frames. Every cut is
numbered and has a length in frames at 24 fps; the sum is the runtime within one second. Camera moves (pan, track,
follow) are written on the frame as arrows with start and end frames. Hosted: storyboard frame from the character
sheet, frontier first. Keep the 180-degree line in dialogue and vary cut lengths (a run of equal lengths reads mechanical). Check: the
cut list's frame total equals the brief's length, and no three cuts in a row share a shot size.

**5 layout.** One layout per cut at the delivery frame (1920x1080 unless the brief says otherwise): the frame
outline and the camera's start and end frames for a pan, each character's position at its first key, the eye line,
and the background guide (horizon, vanishing points, big shapes). Write the guide's straight edges as a
`render.perspective_lines.v1` file and read it with `image.perspective`: every group's spread under half a degree.
Characters and background agree on one horizon. Hand-off: the guide to backgrounds, the layout to genga.

**8 backgrounds.** Paint each background from its guide: more detail and softer light than the cels, in a cooler
family so warm-shaded characters stand out. Open route: `image.paint` or `image.watercolour` on a drawn or rendered
base, at the full pan size (a pan of 600 px needs a background 600 px wider than the frame). Paint over a base drawn
on the guide: soft paint hides the straight edges `image.perspective` needs, so the structure is checked on the base
and the paint is held to it. Check: `image.perspective` on the base's guide lines (spread under half a degree), the
watercolour's `bleed_reach_px` within 1 per cent of the frame height, and `measure.grade` puts the background's
balance cooler than the cels' (blue less green higher). Hosted: background from the guide,
frontier first.

**11 edit, 12 sound, 13 grade.** Lip flaps follow the dialogue: mouths are three to five drawn shapes held at least two
frames (`face.visemes` with `shapes` 6 and `min_hold` 2, then `motion.step` with `levels` 4). The grade keeps the
colour model's colours: `measure.grade` on a frame of each cut stays inside the design's palette. A vertical master
is laid out at the e-konte, never cropped from the wide one; every master passes the three-flashes-a-second rule.

## Where the work goes wrong (the usual failures)

- Characters drift off model between cuts: every genga round compares its keys with the model sheet first.
- Smooth, interpolated motion that kills the timing: in-betweens are drawn to the key animator's chart, never made
  by a frame interpolator (`stages/douga.md`).
- Background in the same warm family as the cels, so characters sink into it.
- Glow and blur applied before the colour check, so `image.palette_lock` can never lock (check flat cels first).
- A named studio's characters or a specific show imitated: design originals only.

## Ask the index when unsure

- "How many drawings a second for a walk in anime, and where do ones go?"
- "Which operation builds a face shadow map from painted masks?"
- "How do I pin speed lines to a moving character in a cut?"

## Styles

The look comes from the style page; when a brief names a style and this kind, the style's Production lines change the
stage, and this file keeps the order and the checks. A style that is not drawn (3D toon, for one) follows
`render-studio` instead.

Sources and their terms: `SOURCES.md`. Faults found while running it: `lessons.md`.

Practice by stage, as practitioners publish it (what they do, what goes wrong, the checks they use): `practice.md`.
Every stage has three or more practitioner sources, listed by stage in `SOURCES.md`.

Proof piece (14 Dec 2026, open engine on a CPU machine): a 12 s, two-cut piece at 1280x720, 24 fps, made round
by round from this skill. Every round's check passed: e-konte durations, layout perspective (spread 0.0 degrees),
genga and douga sheet, line (median 5 px) and colour checks per cut, shiage `image.palette_lock` pass, satsuei
rushes on the sheet under a pan that moves every frame, and `measure.cuts` finding the planned cut at 6.0 s.
