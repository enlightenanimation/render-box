---
name: render-pipeline-motion-graphics
description: The whole motion design job, stage by stage - brief, copy, style frames, storyboard, animatic, design to animation, sound, versions and client review - as rounds of work on one world, each round ended by a measured check. Use it for "a 45-second motion graphics brand film", "an animated kinetic type video for our launch", "a broadcast graphics package with an opener", "a motion design piece in flat vector", "style frames then a full animation". Not for a single logo sting, a narrated lesson, a product film or a song-led edit.
---

# Motion graphics: the studio pipeline

A motion design job is designed type, shape, colour and movement carrying a message, built from a brief to versioned
files. This skill gives the order of the stages, what each stage takes and hands on, the operations and the check that
ends each round. Where a stage already has its own skill it is named, not repeated: open that skill for the method.

Send a logo or title alone to `render-box-title-and-logo-sting`, a matched channel kit to
`render-box-channel-and-broadcast-package`, a narrated lesson to `render-pipeline-documentary-explainer`, a product film to
`render-pipeline-commercial`, a song-led film to `render-pipeline-music-video`. Those project skills are the delivery; this
skill is the order of work around them.

## How to run it

- **One world, rounds of work.** Keep every source in one project world (`render-box-worlds`). Each stage is one or
  more rounds: change the source, render once, judge against the parent, keep or branch. A stage ends only when its
  check passes; a failed check sends the work back to the stage that made the fault (`docs/loop.md`).
- **The style.** Read the chosen style's page (`docs/styles/<style-slug>.md`) before the style frames and again at
  animation; its Production section says what that style changes at each stage. The usual ones here are
  `docs/styles/motion-graphics.md`, `docs/styles/kinetic-typography.md`, `docs/styles/flat-vector.md` and
  `docs/styles/abstract-3d-motion-design.md`.
- **Hosted.** On the hosted service, where a stage below names a maker, follow the generators skill's frontier-first
  rule (`skills/render-box-generators/SKILL.md`): one shot on a frontier model, judged by the stage's own check, then
  edit, then the code route. Type, logos and numbers stay code first.
- **Frames are film.** Every picture is a frame of the film (`render-studio-frames-are-film`); a style frame that
  reads as a slide is redone.

## The stages

| # | Stage (id) | Skill | Ends when |
|---|---|---|---|
| 1 | Brief (`brief`) | `render-studio-brief` | message, audience, length, formats and brand rules written |
| 2 | Script and copy (`copy`) | `render-studio-script` | read time fits the length; every on-screen line counted |
| 3 | Style frames (`style-frames`) | `render-studio-look-dev`, then `stages/style-frames.md` | one direction chosen, its type measured |
| 4 | Storyboard (`storyboard`) | `render-studio-storyboard` | one frame per beat, every transition named |
| 5 | Animatic (`animatic`) | `render-studio-animatic` | the animatic runs to length on its cut list |
| 6 | Design to animation (`animation`) | `stages/animation.md` | every hold frame passes layout; timing unchanged |
| 7 | Music, voice and sound (`sound`) | `render-studio-mix` | loudness and peak at target; hits on their frames |
| 8 | Versions and delivery (`deliver`) | `render-studio-grade-deliver` | every version decodes, at its size and length |
| 9 | Client review (`review`) | `render-studio-review` | notes closed per version; final approval |

## Each stage

**1. Brief.** Takes the request and the brand guide. Makes `brief.json`: the one message, the audience, the length,
every aspect ratio, the fonts and colours the brand allows, and the claims that
may be shown. Check: every constraint is named and measurable. World holds the brief and the brand files.
Usual failure: a length and the formats left open, found only at delivery.

**2. Copy.** Takes the brief. Makes the voice script, if any, and the on-screen copy as a list of lines with the beat
each belongs to. Settings: about 150 to 180 spoken words for 90 seconds; each on-screen line held 1 s or more. Check:
the read time fits the length within 5 percent; no on-screen line over the style's length. Failure: copy that
outruns the picture, so every frame becomes text.

**3. Style frames.** Takes brief and copy. Makes two to four finished frames at the delivery size: the opening frame,
one busy frame, the end frame. Operations: `svg.render`, `web.snapshot`, `image.sheet`, `measure.layout`. Check:
`measure.layout` on each frame passes (no overlap, `safe_margin` met, `min_font_px` and `min_contrast` as briefed);
the person picks one direction. World holds the chosen frames as sources and a palette and type file. Owned detail:
`stages/style-frames.md`. Hosted: image (a frontier still may explore the look; the chosen frame is rebuilt in code).

**4. Storyboard.** Takes the chosen frames and the copy. Makes one board frame per beat with its transition written
under it (cut, match, push, morph, wipe). Operations: `svg.render`, `image.sheet`. Check: one frame per beat, no
beat without a transition named. Failure: boards that show where things end, never how they travel.

**5. Animatic.** Takes the board and the voice or the track. Makes the board held to time under the sound, with the
cut list from the beat map or the word times. Operations: `music.beats`, `audio.align`, `story.compile`,
`media.concat`, `measure.cuts`. Check: `measure.cuts` against the planned list at `tolerance_frames` 1; length equal
to the track or voice within one frame. Fix pacing here, where it costs least.

**6. Design to animation.** The kind's own stage: `stages/animation.md`. Takes the animatic's timing and the style
frames' design. Makes every scene in code on one timeline. Operations: `web.capture`, `lottie.render`, `svg.morph`,
`svg.strokes`, `manim.render`, `blender.render`, `glsl.render`. Check: `measure.layout` at every hold frame;
`measure.cuts` unchanged from the animatic; each hold at least as long as its read time.

**7. Sound.** Takes the locked animation and its hit list (every landing and transition frame). Makes the music bed,
the voice and the designed sounds, mixed. A hit goes on a landing, never on the first frame: an onset at 0.0 has no
sound before it and cannot be found. Operations: `audio.speak`, `sound.design`, `score.from_cuts`, `mix.build`,
`audio.loudness`, `sound.measure`. Check: integrated loudness at the platform target (-14 LUFS for social, the
broadcaster's figure otherwise), true peak at or under -1 dBTP; each hit within one frame of its landing (`sound.measure`
with the cue list). Hosted: speech; music; sound effect.

**8. Versions and delivery.** Takes the mixed master. Makes each aspect ratio, length and language the brief names:
re-lay the scenes for each ratio from the source, never crop a finished frame of type. Operations: `web.capture` per
ratio, `media.transcode`, `media.probe`, `media.verify`. Check: `media.verify` decodes each file; `media.probe` size,
frame rate and length as listed; `measure.layout` with `safe_zone` on the vertical version.

**9. Client review.** Runs across stages 3 to 8: each version shown, notes recorded against that version and shot,
nothing fed forward until approved. Operations: `media.evidence`, `video.frames`, `measure.visual`. Check: every note
has a closing version; the final version is approved.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Type on every hold frame | `measure.layout` | no overlap; margins and font size as briefed |
| Timing | `measure.cuts` | every planned cut within one frame |
| Read time | the copy list | each on-screen line held 1 s or more |
| Mix | `audio.loudness`, `sound.measure` | target LUFS; true peak at or under -1 dBTP |
| Files | `media.verify`, `media.probe` | full decode; size, rate and length as listed |

## Ask the index when unsure

- "Which skill makes the opener and name straps for a channel?"
- "How do I make a drawing draw itself on in time with the voice?"
- "What does the kinetic typography style change at the animation stage?"

Sources and lessons: `SOURCES.md` and `lessons.md` beside this file.
