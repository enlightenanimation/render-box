---
name: render-pipeline-documentary-explainer
description: The whole documentary or explainer production, stage by stage - research and sources, script, voice, storyboard, scenes made to the voice, edit, sound, grade and delivery, with review rounds - as rounds of work on one world, each round ended by a measured check and every claim traced to a source. Use it for "a three-minute documentary chapter from these archive photos", "an animated explainer from research to delivery", "a museum film about this object", "an educational video series episode with narration". Not for a product shown for desire, a presenter talking to the lens, a fundraising film or one chart.
---

# Documentary and explainer: the production pipeline

Research, script and voice come first: the narration sets the clock of every scene, and every claim it makes must
trace to a source. This skill gives the order of the stages, what each stage takes and hands on, the operations and
the check that ends each round. Where a stage already has its own skill it is named, not repeated.

The scenes are made by the project skill that fits what is shown: `render-box-explainer` (the kind's lead skill:
diagrams, whiteboard, maths, characters), `render-box-data-and-documentary-story` (charts and archive),
`render-box-map-story-and-terrain-flythrough` (journeys and places), `render-box-museum-object-study` (one object),
`render-box-explainer-film-of-a-simulation` and `render-box-physics-experiment-explainer` (a simulated result). Send a
product shown for desire to `render-pipeline-commercial`, a presenter to `render-box-talking-presenter`, one static chart
to `render-box-infographic-and-diagram`.

## How to run it

- **One world, rounds of work.** Keep every source in one project world (`render-box-worlds`): the source list, the
  script, the voice take, the board, one source a scene. Each stage is one or more rounds: change the source, render
  once, judge against the parent, keep or branch. A failed check sends the work back to the stage that made the fault
  (`docs/loop.md`).
- **Sources are fixed.** Numbers, quotations, dates and archive pictures are inputs from the source list, never
  generated; a chart is drawn from its data, and an archive picture keeps its source line.
- **The style.** Read the style page (`docs/styles/<style-slug>.md`) at the storyboard and again at the scenes; its
  Production section says what that style changes at each stage.
- **Hosted.** On the hosted service, where a stage below names a maker, follow the generators skill's frontier-first
  rule (`skills/render-box-generators/SKILL.md`): one shot on a frontier model, judged by the stage's own check, then
  edit, then the code route. Data that must be true, and archive, stay code first; a still is never made to talk.
- **Frames are film.** Every board and scene is a frame of the film (`render-studio-frames-are-film`).

## The stages

| # | Stage (id) | Skill | Ends when |
|---|---|---|---|
| 1 | Research and sources (`research`) | `stages/research.md` | every claim the film will make has a source |
| 2 | Script (`script`) | `render-studio-script` | read time fits the length; every line traced to a claim |
| 3 | Voice (`voice`) | `render-studio-voice` | every scripted line spoken and timed |
| 4 | Storyboard (`storyboard`) | `render-studio-storyboard` | one frame per narration beat |
| 5 | Scenes to the voice (`scenes`) | the scene's project skill | each scene within a frame of its voice times |
| 6 | Edit and conform (`edit`) | `render-studio-edit` | picture lock at the voice's length |
| 7 | Voice, score, effects and mix (`sound`) | `render-studio-mix` | loudness and peak at target; narration intact |
| 8 | Grade, master and deliver (`grade-deliver`) | `render-studio-grade-deliver` | grade within range; every file decodes |
| 9 | Review and dailies (`review`) | `render-studio-review` | each version approved, fact check signed |

## Each stage

**1. Research and sources.** The kind's own stage: `stages/research.md`. Takes the brief. Makes the source list, the
claim sheet (each claim with its source and the passage behind it), the data files and the archive pulls with their
source lines and right of use. Operations: `media.evidence` to read a source film's frames, cuts and sound;
`audio.transcribe` for an interview. Check: every claim has a source; every picture has a source line.

**2. Script.** Takes the claim sheet. Makes the narration in two columns, picture beside voice: open on a problem the
viewer feels, show the answer, make the payoff concrete. Settings: about 150 to 180 spoken words for 90 seconds; one
idea the viewer can repeat. Check: read time within the length; each line that states a fact names its claim id; a
fact check of the script against the sheet.

**3. Voice.** Takes the locked script. Makes the narration take and its word times. Operations: `audio.speak` (a
designed voice) or a supplied recording cleaned with `audio.clean`, then `audio.align` with the script text,
`audio.line_check`, `audio.loudness`. Check: `audio.line_check` passes every line (word error and onset within its
limits); the take's length is the film's length. Hosted: speech. Lock the voice before any scene is animated.

**4. Storyboard.** Takes the script and the voice's word times. Makes one board frame per narration beat, each with
the picture's source (a diagram, a chart, an archive item, a scene). Operations: `svg.render`, `image.edit`,
`image.sheet`; the animatic with `media.concat` of held boards under the voice. Check: one frame per beat; the
animatic runs to the voice's length within one frame.

**5. Scenes to the voice.** Takes the board, the voice times and the sources. Makes each scene with the project skill
named above. Operations: `manim.render`, `lottie.render`, `web.capture`, `svg.strokes`, `svg.render`, `ffmpeg.run`,
`blender.render` for maps and objects. Settings: entrances land 1 to 2 frames before the word they show; each reveal
holds 1 s or more; a chart reveals the whole, then the part, with direct labels. Check: `measure.chart_truth` on every
bar chart against its data; `measure.layout` at each reveal (no overlap, margins met); each entrance within a frame
of its word time, read with `video.frames` either side of it: a reveal on the same ground is no hard cut.

**6. Edit and conform.** Takes the animatic and the finished scenes. Replaces the animatic scene by scene. Operations:
`media.concat`, `video.transition`, `measure.cuts`, `media.probe`. Check: `measure.cuts` matches the hard cuts at
`tolerance_frames` 1 (give it only changes of the whole picture; a scene change on a shared plain ground goes with the
reveals); runtime equal to the voice take within one frame.

**7. Sound.** Takes the locked cut and the voice. Makes the music bed, effects and the mix, music ducked under the
narration. Operations: `score.from_cuts`, `sound.design`, `mix.build`, `audio.loudness`, `sound.measure`,
`audio.line_check` on the mix. Check: loudness at the delivery's profile (`mix.build` profile `streaming` or
`broadcast`), true peak within it; the narration still passes its line check in the mix. Hosted: music; sound effect.

**8. Grade, master and deliver.** Takes the mixed cut. Makes the master, the captions file and any social cut.
Operations: `video.grade`, `image.film_look` (archive texture only where the style asks), `measure.grade`,
`media.transcode`, `media.verify`; captions from the script and word times via `render-box-join-subtitles-package`.
Check: `media.verify` decodes each file; captions equal the narration's words.

**9. Review.** Runs across stages 1 to 8: the fact check of the script, the animatic, the cut, the mix. Operations:
`media.evidence`, `video.frames`, `measure.visual`. Check: every note closed on a named version; the fact check signed
on the final cut, not only the script.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Claims | the claim sheet | every stated fact has a source and a passage |
| Narration | `audio.line_check` | every line passes in the take and in the mix |
| Charts | `measure.chart_truth` | drawn lengths equal the data within tolerance |
| Labels | `measure.layout` | no overlap; margins and size met at each reveal |
| Length | `media.probe` | the voice take's length within one frame |
| Files | `media.verify` | full decode of every delivery file |

## Ask the index when unsure

- "How do I make a bar chart race whose bars are exact to the data?"
- "How do I time an animation entrance to a word in the narration?"
- "Which skill flies a camera along a route on real terrain?"

Sources and lessons: `SOURCES.md` and `lessons.md` beside this file.
