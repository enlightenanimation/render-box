---
name: render-pipeline-music-video
description: The whole music video production, stage by stage - track and treatment, storyboard, production (animated or filmed), beat-synced edit, grade and delivery, with review rounds - as rounds of work on one world, each round ended by a measured check and the supplied master kept untouched. Use it for "plan and make a music video for my single", "an animated video for this track from treatment to delivery", "a performance video with a vertical cut-down", "storyboard and cut a video to this song". Not for a lyric or visualizer video, a short cut to a beat for an ad, or a film that merely has a score.
---

# Music video: the production pipeline

A music video is a film whose clock is a song. This skill gives the order of the stages, what each stage takes and
hands on, the operations and the check that ends each round. The method for beats, sections, the cut plan and the
conform lives in `render-box-music-video`, the kind's lead skill: open it for the steps. This skill is the order of
work around it, from the treatment the artist approves to the files the label receives.

Send type driven by the audio, lyric videos and visualizers to `render-box-audio-visualizer-and-lyric-video`, a
vertical edit of clips to a beat to `render-box-social-short-with-captions`, a story film with a score to
`render-box-short-film`.

## How to run it

- **One world, rounds of work.** Keep every source in one project world (`render-box-worlds`): the master, the beat
  and section maps, the plan, one source a shot. Each stage is one or more rounds: change the source, render once,
  judge against the parent, keep or branch. A failed check sends the work back to the stage that made the fault
  (`docs/loop.md`).
- **The master is fixed.** Every cut time comes from the beat map of the final master, never a draft mix, and the
  delivered sound is that master, untouched.
- **The style.** Read the style page (`docs/styles/<style-slug>.md`) at the treatment and again at production; its
  Production section says what that style changes at each stage (frame stepping, cut unit, accents).
- **Hosted.** On the hosted service, where a stage below names a maker, follow the generators skill's frontier-first
  rule (`skills/render-box-generators/SKILL.md`): one shot on a frontier model, judged by the stage's own check, then
  edit, then the code route. Cut times and the master stay code first.
- **Frames are film.** Every board and shot is a frame of the film (`render-studio-frames-are-film`).

## The stages

| # | Stage (id) | Skill | Ends when |
|---|---|---|---|
| 1 | Track and treatment (`treatment`) | `stages/treatment.md`, `render-box-music-video` | beat and section maps agree by ear; the artist approves the treatment |
| 2 | Storyboard (`storyboard`) | `render-studio-storyboard` | one frame per shot, every cut on a beat frame |
| 3 | Production (`production`) | `render-box-music-video` | every shot in the final look, with handles |
| 4 | Beat-synced edit (`edit`) | `render-studio-edit` | 80 percent of cuts within one frame of a beat; every section change on its downbeat |
| 5 | Grade, master and deliver (`grade-deliver`) | `render-studio-grade-deliver` | grade within the look's ranges; every file decodes at the master's length |
| 6 | Review and dailies (`review`) | `render-studio-review` | each version approved before it feeds the next stage |

## Each stage

**1. Track and treatment.** Takes the final master, the right to use it, the artist's brief, lyrics if seen. Makes
`song/beats.json`, `song/sections.json` and the written treatment: the sub-kind (performance, concept, narrative,
animated), one look per section, what happens at the bridge, the deliverables. Operations: `music.beats`,
`music.sections`, `audio.separate` (vocals, when lyrics are timed), `audio.align`. Check: bar 1 of the click track
agrees with the song by ear; section boundaries sit on downbeats; the artist approves the treatment. Owned detail:
`stages/treatment.md`.

**2. Storyboard.** Takes the treatment and the maps. Makes one board frame per planned shot in the chosen style, laid
out in section order, and `edit/plan.json` with every cut time read from the beat map and snapped to the frame grid
(even frames on twos). Operations: `svg.render`, `web.snapshot`, `blender.preview`, `image.sheet`. Then the animatic:
`media.concat` of held boards under the master. Check: `measure.cuts` on the animatic against the plan at
`tolerance_frames` 1; animatic length equal to the master within one frame. Hosted: image from references (a board
frame from the character sheet). Failure: pacing found wrong only after shots are made.

**3. Production.** Takes the locked plan and boards. Makes each shot, longest first, with 6 frames of handle at each
end, and beat accents inside shots passed in as data (a push ending on a downbeat, a flash on the snare).
Operations: `blender.render`, `web.capture`, `glsl.render`, `puppet.render`, `video.lip_sync` or
`video.lip_sync.sharp` for sung lines (read `render-box-identity` first). Check: each shot matches the look frame;
cut times unchanged from the plan; a sung close-up passes the lip-sync check. Hosted: video from references; video
from first and last frames. Failure: a look that drifts between sections without the treatment asking for it.

**4. Beat-synced edit.** Takes the shots and the plan. Makes the conform: `media.concat` at the plan's in and out
times, then the untouched master joined with `ffmpeg.run` (audio stream copied where the container allows); flash
frames and glitch bursts only after the check. Operations: `media.concat`, `ffmpeg.run`, `measure.cuts`,
`media.probe`. Check: on the plain conform, at least 80 percent of hard cuts within one frame of a beat and every
section change within one frame of its downbeat; video length equal to the master within one frame.

**5. Grade, master and deliver.** Takes the locked conform. Makes one grade per section where the treatment asks for
it, the 16:9 master and the vertical cut-down of the first chorus (15 to 30 seconds, re-rendered with a vertical
camera where the source is ours). Operations: `video.grade`, `video.grade_match`, `measure.grade`,
`media.transcode`, `media.verify`, `sound.measure`. Check: `measure.grade` within the look's ranges; `media.verify`
decodes each file; the sound equals the master in length and loudness.

**6. Review.** Runs across stages 1 to 5: the artist or label sees the treatment, the animatic, rushes and the cut;
notes are kept against the version they were given on. Operations: `media.evidence`, `video.frames`,
`measure.visual`. Check: every note closed on a named version before that work feeds the next stage.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Cuts on beats | `measure.cuts` against the plan | 80 percent within one frame; every section change on its downbeat |
| Shot length | the plan | 8 frames to 8 bars unless the treatment says so |
| Length | `media.probe` | the master's length within one frame |
| Sound | `sound.measure` | the master untouched; a track written here at -14 LUFS, true peak at or under -1 dBTP |
| Files | `media.verify` | full decode of every delivery file |

`measure.cuts` reads hard cuts only: a dissolve is not a cut, and a flash frame counts as a spurious one, so judge
the plain conform before effects are laid in.

## Ask the index when unsure

- "How do I find the downbeat phase when the beat grid is half time?"
- "Which operation syncs a sung line on a close-up face?"
- "What does the anime style change for impact frames on downbeats?"

Sources and lessons: `SOURCES.md` and `lessons.md` beside this file.
