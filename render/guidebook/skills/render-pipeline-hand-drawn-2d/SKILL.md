---
name: render-pipeline-hand-drawn-2d
description: Make a hand-drawn (traditional 2D) animated film on Render Box in the order a drawn-animation studio works - brief, script, design, storyboard, animatic, layout and backgrounds, key animation with a pencil test, clean-up and in-betweens, ink and paint, compositing, edit, sound, grade and delivery - each stage a round on one world that ends on a measured check. Load it for frame-by-frame drawn shorts, cartoon and sketch-look films; anime has its own pipeline.
---

# Hand-drawn 2D animation

Every picture is a drawing; the motion is the drawings in order on an exposure sheet (the x-sheet: which drawing
shows on which frame), painted to a colour model and put over painted backgrounds by compositing. The drawing
stages work as in anime, so this skill points to those stage files and says what hand-drawn work changes. Read
`render-box-worlds` for worlds and calls, `render-studio-frames-are-film` for the owner rule (frames are film, not
slides: picture and sound tell the story), and the style page that fits the look (`docs/styles/toon-and-cel.md`,
`docs/styles/hand-drawn-sketch-and-doodle.md`, `docs/styles/mid-century-modern-cartoon.md`); its Production lines
(thread pipeline-styles) say what the look changes per stage. The pipeline row is `hand-drawn-2d` in the docs index.

## How to run it

Each stage is a **round**: open the world, make the stage's files, run its check, commit only when it passes; a
failed check sends the work back to the round that made the fault (`docs/loop.md`). Scenes are numbered (Sc01 ...)
and keep their numbers; the exposure sheet is the scene's timing authority from key animation on.

**Hosted.** Where a row says "frontier first", follow `render-box-generators`, section "Hosted: frontier first": one
shot on a frontier model chosen live with `gen_models`, judged by the same check, then edit or repair, then replace
with the open route. Animation drawings stay on the open route: no generator holds the sheet's timing.

## The rounds

| # | Stage id | Makes | Skill | Ends on |
|---|---|---|---|---|
| 1 | `brief` | brief, premise, length, delivery | `render-studio-brief` | brief lock |
| 2 | `script` | script to time | `render-studio-script` | read time fits the runtime |
| 3 | `design` | model sheets, colour model, style frame | `render-studio-look-dev` | look lock |
| 4 | `storyboard` | a board per shot | `render-studio-storyboard` | every shot boarded, slide question passes |
| 5 | `animatic` | boards cut to scratch voice and music | `render-studio-animatic` | runs at the target length |
| 6 | `layout-bg` | layout per scene: field, camera path, background | `render-studio-layout` | layout gate (below) |
| 7 | `key-animation` | keys, breakdowns, the exposure sheet, pencil test | `render-pipeline-anime-studio/stages/genga.md` | pencil test on the sheet |
| 8 | `cleanup` | clean line and every in-between | `render-pipeline-anime-studio/stages/douga.md` | sheet, line and colour checks |
| 9 | `ink-paint` | drawings painted to the colour model | `render-pipeline-anime-studio/stages/shiage.md` | `image.palette_lock` locked |
| 10 | `compositing` | drawings over backgrounds, camera, effects | `render-pipeline-anime-studio/stages/satsuei.md` | dailies check per scene |
| 11 | `edit` | scenes in order, picture lock | `render-studio-edit` | `measure.cuts` against the cut list |
| 12 | `sound` | voice, score, effects, mix | `render-studio-mix` | loudness and true peak at target |
| 13 | `grade-deliver` | one grade, the masters | `render-studio-grade-deliver` | `media.verify` on every file |
| 14 | `review` | each version approved or sent back | `render-studio-review` | a signed note per version |

Anime's stage files are in the `render-pipeline-anime-studio` skill; read them as written, with these changes.

## What hand-drawn work changes

**5 animatic.** Show it once to someone who has not read the script: if it needs explaining, the story goes back
to the board, not forward to animation.

**6 layout-bg.** The layout is a drawing on a field guide: the field size (the frame's width in the guide's fields),
the camera path for a pan or truck with start and end fields, and the character's path. Backgrounds are painted from
the layout, often flat and designed rather than in deep perspective (a cartoon look keeps detail down so figures
read). Check: the camera path's start and end frames fit inside the painted background, and `image.perspective` on
the guide lines when the layout uses perspective (spread under half a degree). A background or texture painted in
pencil, charcoal, ink or wet brushes can be laid stroke by stroke with `image.mypaint` (MyPaint's brush engine): the
strokes are a JSON file, so the same strokes paint the same pixels when the layout changes.

**7 key-animation.** Keys and breakdowns are drawn rough, with the timing written on the exposure sheet; the
**pencil test** is the rough drawings shot on the sheet with the scratch track, watched in dailies before any clean
line. Western timing words: on ones for fast or smooth action and camera-matched moves, on twos by default, holds
for poses that must read; a moving hold keeps a held pose alive. Check: `render-pipeline-anime-studio/cel_check.py` with `--sheet` on the
pencil test frames, `--line-min` and `--line-max` widened for rough line. Practitioners write the sheet one row a drawing with the
thought it carries; a change takes one or two frames and then holds, the ease on the settle, not on the change; a
hold past 8 frames needs a reason (a moving hold keeps it alive).

**8 cleanup.** Roll the drawings (flip key, in-between, key) to check arcs and volumes; onion skin alone hides
a drift. Clean-up traces the rough on model in one even line; in-betweens follow the key animator's charts.
Line boil is a look, not a fault: a sketch or cartoon style may ask for it, applied after the sheet check on held
drawings only (`{"op": "image.boil", "params": {"strength": 1.5, "hold": 2, "tracings": 3}}`), with `strength` 1 to
2 at 1080p. A boiled hold then changes on every `hold` frames by design, so the sheet check runs on the frames
before boil. Never a frame interpolator.

**9 ink-paint.** As anime's finishing; a cartoon colour model often has one shadow tone or none. Check as written.

**10 compositing.** Drawings over backgrounds, the camera on the layout's path (smooth, every frame), multiplane
depth by moving background layers at different speeds, the background at least 105 percent of the frame so an
edge never shows, the pan's speed in pixels a frame worked out from the distance it must cover each second (and at
least one whole pixel a frame: see `render-pipeline-anime-studio/stages/satsuei.md`); the camera stays on ones while drawings are on twos; and effects drawn as animation where the look asks (a
sketch look keeps paper texture). Check as anime's rushes, and `measure.grade` inside the style page's ranges.

**12 sound.** Pad the mix to the picture's length and never mux to the shorter stream: either drops the film's
last frames.

## The usual failures

- Clean line that drifts off model across a scene: check keys against the model sheet before clean-up.
- Smooth, interpolated motion that loses the drawn look.
- Boil re-randomised every frame (noise, not boil), or boil on a moving drawing.
- Backgrounds so detailed they fight flat figures.

## Ask the index when unsure

- "What goes on an exposure sheet, and how do I expose drawings on twos?"
- "Which operation boils the line of a held drawing?"
- "How do I make a multiplane pan from painted layers?"

Sources and their terms: `SOURCES.md`. Faults found while running it: `lessons.md`.

Practice by stage, as practitioners publish it (what they do, what goes wrong, the checks they use): `practice.md`.
Every stage has three or more practitioner sources, listed by stage in `SOURCES.md`.

Proof piece (14 Dec 2026, open engine on a CPU machine, farm r1214-223222-02e6): a 10 s shot of 31 drawings on twos
over a painted background panned on ones. Pencil test and clean-up stay on the sheet (line median 4 px, then 3 px;
at most 3 colours a frame); the palette lock passes; held drawings boil on twos in a three-drawing cycle; the
background covers the camera path (1.2 times the frame, 1.07 px a frame); all 31 held runs hold; `media.verify` passes.
