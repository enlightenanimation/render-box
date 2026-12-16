---
name: render-pipeline-stop-motion
description: Make a stop-motion film on Render Box in the order a stop-motion studio works - brief, script, design, storyboard, animatic, puppet and set fabrication, the frame-by-frame shoot, rig removal and compositing, edit, sound, grade and delivery - either from photographs a person shot on a real set or with puppets built and posed in Blender, each stage a round on one world that ends on a measured check. Load it for claymation, puppet, object, paper or pixilation films.
---

# Stop motion

Stop motion is photographed one pose at a time: a puppet or object is moved a little, one frame is shot, and the
film's motion is the sum of those poses. Read `render-box-worlds` for worlds and calls,
`render-studio-frames-are-film` for the owner rule (frames are film, not slides: picture and sound tell the story),
and the style page `docs/styles/paper-collage-clay-and-stop-motion.md` for the look; its Production lines (thread
pipeline-styles) say what each sub-look changes per stage. The pipeline row is `stop-motion` in the docs index.

## Two routes, one order

- **Shot route.** A person shoots on a real set and uploads each shot's frames, its clean plate (the empty set from
  the same camera) and its rig masks. Render Box runs rig removal, deflicker, edit, sound and delivery, and its
  checks judge the frames the person shot. Stages 6 and 7 are the person's; their files say what to hand over.
- **Made route.** The puppet and set are built in Blender and posed on steps, so the film looks shot without a camera.
  Every stage runs here.

Each stage is a **round**: open the world, make the stage's files, run its check, commit only when it passes; a
failed check sends the work back to the round that made the fault (`docs/loop.md`). Shots are numbered (S01 ...)
and keep their numbers to the end.

**Hosted.** Where a row says "frontier first", follow `render-box-generators`, section "Hosted: frontier first": one
shot on a frontier model chosen live with `gen_models`, judged by the same check, then edit or repair, then replace
with the open route. Generated motion does not hold stepped timing, so poses stay on the open or shot route.

## The rounds

| # | Stage id | Makes | Skill | Ends on |
|---|---|---|---|---|
| 1 | `brief` | brief, premise, length, route | `render-studio-brief` | brief lock |
| 2 | `script` | script to the second | `render-studio-script` | read time fits the runtime |
| 3 | `design` | puppet and set designs, material, light, style frame | `render-studio-look-dev` | look lock (below) |
| 4 | `storyboard` | a board per shot, actions between lines | `render-studio-storyboard` | every gap has an action and a length |
| 5 | `animatic` | boards cut to voice and music, pose clock | `render-studio-animatic` | runs at the target length |
| 6 | `fabrication` | puppets, replacement mouths, set, props | `stages/fabrication.md` | every board pose holds |
| 7 | `shoot` | frames on the pose sheet, clean plate, masks | `stages/shoot.md` | `stop_check.py` sheet and flicker |
| 8 | `rig-removal` | rigs and stands painted out, deflickered | `stages/rig-removal.md` | plate and flicker checks |
| 9 | `edit` | shots in order, picture lock | `render-studio-edit` | `measure.cuts` against the cut list |
| 10 | `sound` | voice, score, effects, mix | `render-studio-mix` | loudness and true peak at target |
| 11 | `grade-deliver` | one grade, masters at the native step | `render-studio-grade-deliver` | `media.verify` on every file |
| 12 | `review` | each version approved or sent back | `render-studio-review` | a signed note per version |

## What stop motion changes in the stages it shares

**3 design.** Keep the material honest: pressed, slightly lumpy shapes, a matte waxy surface, a warm key with soft
contact shadows, a macro lens's shallow focus, a paler and bluer back layer for depth. Perfect geometry and gloss read
as plastic computer graphics. Puppets in a scale that fits the set (one twelfth of life works on a tabletop). Check:
`measure.grade` on the style frame: saturation and contrast inside the look's ranges on its style page, and no
clipped highlight on the puppet. Hosted: style frame from references, frontier first.

**4 storyboard.** Board the actions between lines as well as the poses: every gap in the dialogue gets an action and
a length in frames. Check: no dialogue gap without an action.

**5 animatic.** Set the pose clock: the shooting rate (12 poses a second on twos by default, 24 for fast action, 8 for
a rough look) and, for a piece to music, poses on a fixed note value of the measured tempo, with lengths changed only
by whole bars. Check: `measure.cuts` on the animatic against the cut list; every planned hit falls on a pose frame.

**9 edit.** When a move looks rough, space the poses again in the shoot; never smooth it with a frame interpolator
(`video.interpolate` turns stepped motion into float). Drop or add whole poses or bars.

**10 sound.** Each effect sits on the frame where the pose lands; in a piece to music the hit is placed to the sample,
then checked in the render.

**11 grade-deliver.** Deflicker before grading (`stages/rig-removal.md`). Keep the native shooting rate and the delivery rate
written apart: a 24 fps master shows each pose twice, never a retimed blend. Check: `media.verify`, and
`stop_check.py measure` with `--sheet` on a decoded shot of the master.

## The usual failures

- Light flicker from daylight or a lamp warming up; the cure is a closed set, then the deflicker round, never grading
  each frame by eye.
- A camera or light nudged between a take and its clean plate, so the plate no longer fits.
- Floaty motion: interpolated or evenly spaced poses with no holds; strong poses hold three to six frames.
- First and last pose identical in a loop, so the loop stutters.
- Props or set pieces that shift between frames because they were not fixed down.

## Ask the index when unsure

- "How many poses a second for a stop-motion walk, and when do I shoot on ones?"
- "How do I remove a rig from a stop-motion shot with a clean plate?"
- "Which operation tracks a puppet's mask through a shot?"

Sources and their terms: `SOURCES.md`. Faults found while running it: `lessons.md`.

Practice by stage, as practitioners publish it (what they do, what goes wrong, the checks they use): `practice.md`.
Every stage has three or more practitioner sources, listed by stage in `SOURCES.md`.

Proof piece (14 Dec 2026, open engine on a CPU machine): a 12 s shot of 144 poses on twos from simulated captures
with lamp flicker and a support rod. The sheet holds; flicker 1.43% before and 0.0% after the deflicker; the plate
check passes; the rod is removed on all 54 frames that had it; `media.verify` passes.
