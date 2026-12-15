# Documentary and explainer pipeline

Research, script and voice first: research and fact base, script, voice, boards, scenes made to the voice, edit, music and sound, fact check and delivery.

Ask for it by: animated explainer, documentary production, museum film, educational video. Lead skill: `skills/render-box-explainer/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: explainer video; an explainer; explain how; how it works; educational video; mini documentary; documentary about; narrated; with narration; with voiceover; voice over; science video; video essay; vídeo explicativo; vidéo explicative; documentaire; 科普视频; 解说视频; 纪录片; 解説動画; 설명 영상; объясняющее видео; документальный; how things work; history video; documentary film; teaching video; narrated video; history of; narrated history; explains how; lesson on; teach kids; for students; museum video; with a narrator; how they were built.

Words and deliverables that point to it: explainer, explain, explains, documentary, narration, narrated, voiceover, educational, lesson, science, teach, narrator, teaching, lessons, students, learn, history, museum, historical.

When a brief could also be another kind, ask: Is it there to explain or document something to a viewer, usually with a voice?

Kind skill, every stage in full: `skills/render-pipeline-documentary-explainer/SKILL.md`.

Project types that follow it: `data-and-documentary-story` (whole), `explainer` (whole), `investor-pitch-film` (whole), `molecular-and-cellular-animation` (whole), `museum-object-study` (whole), `physics-experiment-explainer` (whole), `screen-tutorial` (whole).

Hosted maker decision for `explainer`: mixed. Best for illustrative scenes, b-roll and narration. Not for diagrams, numbers, labels or type: use the code route (diagram, chart, type).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Research and sources (`research`) | Collect the facts, archive and sources the film will state. | `skills/render-pipeline-documentary-explainer/stages/research.md` | `web.capture`, `media.evidence` | code route | every claim has a source | sources to script |
| 2 | Script (`script`) | Write the narration to time. | `skills/render-studio-script/SKILL.md` | `audio.speak`, `media.probe` | code route | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; every fact checked against its source | script to voice |
| 3 | Voice (`voice`) | Record or make the narration; it sets the timing of every scene. | `skills/render-studio-voice/SKILL.md` | `audio.speak`, `audio.align`, `audio.loudness` | speech | line check: every scripted line is spoken (audio.line_check) | voice to boards |
| 4 | Storyboard (`storyboard`) | Board each narration beat. | `skills/render-studio-storyboard/SKILL.md` | `svg.render`, `image.edit` | code route | board approved | board to scenes |
| 5 | Scenes to the voice (`scenes`) | Animate or assemble each scene timed to the narration. | `skills/render-box-explainer/SKILL.md` | `manim.render`, `lottie.render`, `svg.render`, `ffmpeg.run` | code route | scene timing within a frame of the voice | scenes to edit |
| 6 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 7 | Voice, score, effects and mix (`sound`) | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | speech; music; sound effect | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) | mix stems to finishing |
| 8 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 9 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **Research and sources.** Needs from the stage before: the request. In: brief. Out: source list, archive pulls. Owner: researcher, producer. Check that ends it: every claim has a source. World at end: source list, archive pulls, added to the world.
2. **Script.** Needs from the stage before: sources to script. In: sources. Out: script. Owner: writer. Check that ends it: script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; every fact checked against its source. World at end: script, added to the world beside the outputs of stage 1.
3. **Voice.** Needs from the stage before: script to voice. In: script. Out: narration track. Owner: voice artist. Check that ends it: line check: every scripted line is spoken (audio.line_check). World at end: narration track, added to the world beside the outputs of stages 1 to 2.
4. **Storyboard.** Needs from the stage before: voice to boards. In: script, voice. Out: board. Owner: designer. Check that ends it: board approved. World at end: board, added to the world beside the outputs of stages 1 to 3.
5. **Scenes to the voice.** Needs from the stage before: board to scenes. In: board, voice, archive. Out: scenes. Owner: animator, editor. Check that ends it: scene timing within a frame of the voice. World at end: scenes, added to the world beside the outputs of stages 1 to 4.
6. **Edit and conform.** Needs from the stage before: scenes to edit. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 5.
7. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 6.
8. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 7.
9. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 8.

## Studio practice, from published sources

- **Research and permissions.** purpose: Scout locations, check permits and plan the crew.
- **Shoot interviews and b-roll.** purpose: Record interviews and cover shots, with good sound and signed releases.
- **Ingest and organise.** purpose: Back up footage and agree an organisation plan before editing.
- **Review and log.** purpose: Watch all footage and interviews and annotate what speaks to the themes.
- **Working structure.** purpose: Plan the structure the rough cut will follow, and expect to revise it.
- **Rough cut.** purpose: Assemble a first draft with working narration and placeholders. gate: A private screening and critical review, then cut and replace.
- **Fine cut and picture lock.** purpose: Refine timing and rhythm until creative decisions stop. handoff: Colour and mix start from the locked picture.
- **Colour, mix and delivery.** purpose: Grade and mix together, then output to the buyer or festival specification.

Sources:

- How to Make a Documentary: Part 3, Shooting and Editing (Videomaker, ): https://www.videomaker.com/article/14853/?amp=1
- Documentary workflow (interview with editor Doug Blush and online editor Matt Radecki) (International Documentary Association, documentary.org, ): https://documentary.org/node/33809
- Post-Production Workflow (chapter 19) (Open Book Publishers, ): https://books.openbookpublishers.com/10.11647/obp.0255/ch19.xhtml
