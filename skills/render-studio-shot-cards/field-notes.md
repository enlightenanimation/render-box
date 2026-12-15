# Field notes for render-studio-shot-cards

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### scenario-labs/skills scenario-unreal-cinematics SKILL.md (MIT)

1. Plan the cut as data before any render: per shot, size, lens, camera and subject positions, motion, cast and lighting scenario. Run a plan check that fails on: length, lens choices, framing, the 180-degree line, screen direction, jump cuts, depth of field, pre-roll and exposure continuity.
2. Exposure is manual with a physical camera; a change of aperture is compensated by ISO, so depth of field can change between shots without a brightness jump.
3. One camera per shot with the lens keyed; shots numbered in steps of 10 so inserts fit.
4. For a graded delivery, render 16-bit half-float EXR with the tone curve off; the view transform belongs to the grade.

Where it sits: write source (the plan), judge (the plan check runs before pixels exist).
Mapping: `story.compile` and `previs.render`; the check list extends `render-studio-gates`; Blender camera names are `lens`, `sensor_width`, `dof.aperture_fstop`, `dof.focus_distance` (read in `rna_camera.cc`, 13 Dec 2026).
Does not transfer: Sequencer, Movie Render Graph and the Unreal console variables.

### vargHQ/skills/threejs-animatic/SKILL.md (MIT)

1. A grey-box animatic approves where things are and how the camera sees them, never the look; it costs nothing and fixes camera, geography, scale and timing before paid generation.
2. One to three simple shots: skip it and approve a still per shot. Three to fifteen shots in one or two places: hand-key the cameras. More: generate cameras from storyboard words.
3. With music, cuts land on bar lines; every later note is applied to brief, shot list and animatic in one pass.
4. A headless check renders frames per shot, a contact sheet and a seek-safety test.

Where it sits: define the look (blocking only), render, judge.
Mapping: `previs.render`, `board.from_previs`, `measure.cuts`.

### AustinZ21/cinematic-skills/skills/shot-director/SKILL.md (MIT)

What it teaches that our shot cards lack: a camera move written as a sealed instruction.

1. Every shot is six layers: subject and action, shot size, angle and height, lens and focus, camera move, pace and limits; plus its purpose (what the audience learns or feels that it did not before; if nothing, cut the shot).
2. One main move per shot, two at most joined by a trigger. Every move is sealed: a start frame, an end frame, a speed, and what must not change. "Pan right" alone pans until the clip ends.
3. Do not mix zoom and dolly by accident: push in to walk closer, zoom for optical enlargement, both in opposite directions only for a dolly zoom.
4. Static first: if action and composition do not work still, no move saves them; then add one move and compare.
5. Frame for the delivery ratio: in 9:16, tilts, pedestals, cranes and depth carry the frame while pans and trucks read narrow; keep caption zones clear. Frame 0 is the thumbnail, so open on a composed frame.
6. Sequence checks: screen direction, geography before action, a scale reference, shot length shrinking toward the climax, one held moment.

Where it sits: define the look, write source (the shot table), judge (shot and sequence checks on every result).
Mapping: the table columns (in, purpose, size and angle and lens, action, move with type and direction and speed, start to end frame, holds, cut cue, duration) extend the card in `render-studio-shot-cards`; `previs.render` keys exactly one sealed move; `measure.cuts` checks lengths.
Also see smixs/visual-skills `video/SKILL.md` (CC BY 4.0, 908 stars): dramaturgy and exact prompt syntax for video models; cite with attribution "smixs/visual-skills, CC BY 4.0".
