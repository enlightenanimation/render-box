# Live-action film pipeline

A filmed production: prep (breakdown, schedule, shot list, call sheets), a camera-to-post workflow, the shoot days with verified copies, dailies, editorial, conform to camera originals, the mix, grade and delivery.

Ask for it by: narrative short film production, film shoot pipeline, drama production, shooting a short film. Lead skill: `skills/render-box-cinematic-short/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: short film; short drama; narrative film; real actors; live action; shoot a scene; film a scene; feature film; scene from my script; cinematic short; kurzer spielfilm; court métrage; cortometraje; 真人短片; 剧情短片; 実写; 실사 단편; игровой фильм; short movie; film crew; on location; scripted scene; with actors; real cameras; real people; film it with actors; shot on camera; on set; film shoot; location shoot; shoot with actors.

Words and deliverables that point to it: actors, actor, drama, script, scene, shoot, filmed, cinema, dialogue, screenplay, cast, casting, performers, movie, director, actress, crew, cameraman.

When a brief could also be another kind, ask: Is it people acting in front of a camera (filmed, or made to look filmed)?

Kind skill, every stage in full: `skills/render-pipeline-live-action-film/SKILL.md`.

Project types that follow it: `scene-with-people` (stages shoot), `talking-presenter` (stages shoot).

Styles whose craft follows it: `analog-film-and-archive`, `anamorphic-widescreen-cinema`, `infrared-false-colour-photo`, `limited-palette-and-noir`. A style's own changes to each stage are on its page under Production.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Prep: breakdown, schedule and shot list (`prep`) | Turn the script into each scene's needs, a schedule, a shot list a crew can follow and call sheets. | `skills/render-pipeline-live-action-film/stages/prep.md` | `previs.render`, `board.from_previs`, `typst.compile` | code route | every scene in a day; every setup on a card | call sheets and shot cards to the shoot |
| 2 | Camera-to-post workflow (`workflow`) | Agree capture format, frame rate, colour pipeline and the dailies look across departments, and test it end to end. | `skills/render-pipeline-live-action-film/stages/workflow.md` | `color.ocio_lut`, `video.grade`, `media.probe`, `measure.grade` | code route | test footage passes the whole dailies path | workflow to the shoot |
| 3 | Shoot days (`shoot`) | Capture picture and sound, and keep every card copied twice and verified before reuse; in Render Box, render or generate the shots from the plan. | `skills/render-pipeline-live-action-film/stages/shoot.md` | `media.probe`, `media.verify`, `blender.render` | video from references; video from first and last frames | every card copied twice and verified before reuse | the day's footage to dailies |
| 4 | Dailies (`dailies`) | Sync sound, apply the dailies look, make editorial and review proxies and report the day. | `skills/render-pipeline-live-action-film/stages/dailies.md` | `video.grade`, `media.transcode`, `audio.align`, `measure.grade` | code route | technical check and the day's report complete | proxies to editorial |
| 5 | Edit (`edit`) | Cut the film in rounds to a picture lock. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime; the owner signs the lock | locked cut to conform and sound |
| 6 | Conform (`conform`) | Relink every event in the locked cut to its camera original and finished effects shots. | `skills/render-pipeline-live-action-film/stages/conform.md` | `media.concat`, `measure.cuts`, `measure.visual`, `media.verify` | code route | conform matches the offline reference frame for frame | conformed timeline to grade |
| 7 | Sound and mix (`mix`) | Edit dialogue, add music and effects and mix to the delivery's loudness target. | `skills/render-studio-mix/SKILL.md` | `mix.build`, `audio.loudness`, `sound.cues` | speech; music; sound effect | mix gate: loudness and true peak at the delivery target (audio.loudness) | mix to finishing |
| 8 | Grade, master and deliver (`grade-deliver`) | Grade the conform and write masters, textless versions and the QC report. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | every check rerun on the delivered bytes (media.verify) | delivered masters |

## Each round: what it needs, what it adds, and the world at its end

1. **Prep: breakdown, schedule and shot list.** Needs from the stage before: the request. In: script. Out: breakdown, schedule, shot cards, call sheets, previs. Owner: producer, assistant director. Check that ends it: every scene in a day; every setup on a card. World at end: breakdown, schedule, shot cards, call sheets, previs, added to the world.
2. **Camera-to-post workflow.** Needs from the stage before: call sheets and shot cards to the shoot. In: camera and post choices. Out: workflow memo, dailies look, test results. Owner: DIT, post supervisor, cinematographer. Check that ends it: test footage passes the whole dailies path. World at end: workflow memo, dailies look, test results, added to the world beside the outputs of stage 1.
3. **Shoot days.** Needs from the stage before: workflow to the shoot. In: call sheets, shot cards. Out: camera originals, data and take logs. Owner: director, cinematographer, crew, DIT. Check that ends it: every card copied twice and verified before reuse. World at end: camera originals, data and take logs, added to the world beside the outputs of stages 1 to 2.
4. **Dailies.** Needs from the stage before: the day's footage to dailies. In: the day's footage. Out: editorial and review proxies, synced sound, report. Owner: dailies operator. Check that ends it: technical check and the day's report complete. World at end: editorial and review proxies, synced sound, report, added to the world beside the outputs of stages 1 to 3.
5. **Edit.** Needs from the stage before: proxies to editorial. In: proxies. Out: edit rounds, cut list, picture lock. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime; the owner signs the lock. World at end: edit rounds, cut list, picture lock, added to the world beside the outputs of stages 1 to 4.
6. **Conform.** Needs from the stage before: locked cut to conform and sound. In: locked cut, camera originals. Out: conformed timeline, comparison against the offline. Owner: online editor. Check that ends it: conform matches the offline reference frame for frame. World at end: conformed timeline, comparison against the offline, added to the world beside the outputs of stages 1 to 5.
7. **Sound and mix.** Needs from the stage before: conformed timeline to grade. In: locked cut. Out: dialogue, music and effects stems, master mix. Owner: sound editor, mixer. Check that ends it: mix gate: loudness and true peak at the delivery target (audio.loudness). World at end: dialogue, music and effects stems, master mix, added to the world beside the outputs of stages 1 to 6.
8. **Grade, master and deliver.** Needs from the stage before: mix to finishing. In: conformed timeline, mix. Out: graded masters, textless, QC report. Owner: colourist, finishing. Check that ends it: every check rerun on the delivered bytes (media.verify). World at end: graded masters, textless, QC report, added to the world beside the outputs of stages 1 to 7.

## Studio practice, from published sources

- **Pre-production paperwork.** purpose: Break the script into elements, schedule the shoot and plan each day.
- **Workflow plan.** purpose: Agree camera, resolution, framing, frame rates, data and colour before shooting. gate: Test footage is run through the dailies pipeline before production starts.
- **Principal photography and data.** purpose: Capture picture and sound, keep the image pipeline consistent and protect the originals. handoff: Cards are cleared only after the agreed copy and check process.
- **Dailies.** purpose: Check and process each day of picture and sound for editorial and review. gate: Technical QC on a calibrated monitor; delivered within 12 hours of wrap unless agreed otherwise.
- **Offline edit and picture lock.** purpose: The editor sets the order of the clips on proxies; high-resolution relinking follows. handoff: The export goes to the finishing tool to relink camera originals.
- **Conform and colour.** purpose: Rebuild the edit from camera originals in the finishing system. gate: Colour is reviewed in a calibrated room and can receive final approval there.
- **Sound mix.** purpose: Mix dialogue, music and effects and produce the mix and stems at the loudness target.
- **Delivery.** purpose: Produce turnover and master files from the locked picture, grade, VFX and sound.

Sources:

- Netflix production and post help pages (Netflix Partner Help Center, ): https://studiopartner.netflix.net/studio/branded-dailies-best-practices
- Conforming (ARRI Learn and Help, ): https://www.arri.com/en/learn-help/learn-help-camera-system/pre-postproduction/conforming
- Production Management/AD (York University Film Production 411, ): https://film411.ampd.yorku.ca/production-management
