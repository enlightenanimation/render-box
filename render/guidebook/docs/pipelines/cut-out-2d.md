# Cut-out and rigged 2D pipeline

Rigged puppet animation: script, designs, boards and animatic, puppet build and rig, animation by poses and keys, compositing, sound and delivery.

Ask for it by: puppet animation series, rigged 2D cartoon, cut-out animation pipeline, vector character cartoon. Lead skill: `skills/render-box-rigged-character-and-motion-cycle/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: cut-out animation; puppet characters; rigged characters; rigged 2d; reusable characters; mascot animation; jointed characters; character rig; 2d rig; walk cycle; animación de recortes; personnage articulé; 角色绑定; 二维骨骼动画; カットアウトアニメ; перекладка; rigged puppet; puppet rig; bone rig; vector puppet; paper puppet; jointed puppet; reusable rig; toon boom harmony; moveable figure; posable character; poseable character; swappable mouths; mouth shapes; lip-sync rig; character we can pose; jointed parts; separate parts; build once; reuse every episode.

Words and deliverables that point to it: rig, rigged, puppet, puppets, jointed, reuse, moho, joints, bones, rigging, posable, poseable, pivots, lipsync, pose, episode, episodes.

When a brief could also be another kind, ask: Will the same characters be reused and posed again, built once as a rig of parts?

Kind skill, every stage in full: `skills/render-pipeline-cut-out-2d/SKILL.md`.

Project types that follow it: `motion-comic` (whole).

Styles whose craft follows it: `2d-cut-out-and-rigged-puppet`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `rigged-character-and-motion-cycle`: code first. Best for the code route: skeleton, weights and a looping cycle must be exact. Not for a generator: a generated performance can be a motion reference.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief and premise (`brief`) | Fix what is being made, for whom, at what length and with what constraints, and the idea in one line. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | brief lock: every constraint named and measurable | brief to writing |
| 2 | Script and story (`script`) | Write the script or treatment to time. | `skills/render-studio-script/SKILL.md` | `story.compile`, `audio.speak`, `media.probe` | code route | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break | script to boards |
| 3 | Design and look development (`design`) | Design characters, sets and the look, and prove the look on one frame. | `skills/render-studio-look-dev/SKILL.md` | `image.edit`, `material.synth`, `blender.preview` | character sheet image; image from references | look lock: the style frame is approved and its palette and values are written down | designs and look to assets |
| 4 | Storyboard (`storyboard`) | Draw every shot's framing, action and timing. | `skills/render-studio-storyboard/SKILL.md` | `board.from_previs`, `svg.render`, `image.edit` | image from references (storyboard frame from character sheet) | board gate: one frame per shot, the slide question passes (render-studio-frames-are-film) | boards to editorial |
| 5 | Animatic (`animatic`) | Cut the boards to the voice and temp sound so the film's timing exists before any shot is made. | `skills/render-studio-animatic/SKILL.md` | `story.compile`, `media.concat`, `measure.cuts` | code route | timing lock: the animatic runs at the target length | animatic to layout and shots |
| 6 | Puppet build and rig (`rig`) | Split each character into parts, set pivots and build mouth and hand swaps. | `skills/render-pipeline-cut-out-2d/stages/rig.md` | `puppet.from_layers`, `face.visemes`, `puppet.export` | character sheet image | rig gate: every pose in the model sheet can be posed; no part tears | rigged puppets to animation |
| 7 | Animation (`animation`) | Pose and key the puppets to the voice and the animatic. | `skills/render-pipeline-cut-out-2d/stages/animation.md` | `puppet.render`, `audio.align`, `motion.spring` | code route | animation dailies; lip sync checked against the dialogue (audio.dialogue_time) | scenes to compositing |
| 8 | Backgrounds and compositing (`compositing`) | Place animated puppets over backgrounds with camera moves. | `skills/render-studio-shots/SKILL.md` | `ffmpeg.run`, `svg.render` | code route | shot approved in dailies | frames to editorial |
| 9 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 10 | Voice, score, effects and mix (`sound`) | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | speech; music; sound effect | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) | mix stems to finishing |
| 11 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 12 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **Brief and premise.** Needs from the stage before: the request. In: request, references. Out: brief.json, premise. Owner: producer, director. Check that ends it: brief lock: every constraint named and measurable. World at end: brief.json, premise, added to the world.
2. **Script and story.** Needs from the stage before: brief to writing. In: brief, premise. Out: script with timings. Owner: writer. Check that ends it: script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break. World at end: script with timings, added to the world beside the outputs of stage 1.
3. **Design and look development.** Needs from the stage before: script to boards. In: brief, script. Out: character and set designs, style frame, palette. Owner: art director, designers. Check that ends it: look lock: the style frame is approved and its palette and values are written down. World at end: character and set designs, style frame, palette, added to the world beside the outputs of stages 1 to 2.
4. **Storyboard.** Needs from the stage before: designs and look to assets. In: script, designs. Out: board frames per shot. Owner: story artist. Check that ends it: board gate: one frame per shot, the slide question passes (render-studio-frames-are-film). World at end: board frames per shot, added to the world beside the outputs of stages 1 to 3.
5. **Animatic.** Needs from the stage before: boards to editorial. In: boards, scratch voice. Out: animatic movie. Owner: editor. Check that ends it: timing lock: the animatic runs at the target length. World at end: animatic movie, added to the world beside the outputs of stages 1 to 4.
6. **Puppet build and rig.** Needs from the stage before: animatic to layout and shots. In: designs. Out: layered puppet, rig, swap libraries. Owner: rigger. Check that ends it: rig gate: every pose in the model sheet can be posed; no part tears. World at end: layered puppet, rig, swap libraries, added to the world beside the outputs of stages 1 to 5.
7. **Animation.** Needs from the stage before: rigged puppets to animation. In: rigged puppets, voice, animatic. Out: animated scenes. Owner: animators. Check that ends it: animation dailies; lip sync checked against the dialogue (audio.dialogue_time). World at end: animated scenes, added to the world beside the outputs of stages 1 to 6.
8. **Backgrounds and compositing.** Needs from the stage before: scenes to compositing. In: scenes, backgrounds. Out: final frames. Owner: compositor. Check that ends it: shot approved in dailies. World at end: final frames, added to the world beside the outputs of stages 1 to 7.
9. **Edit and conform.** Needs from the stage before: frames to editorial. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 8.
10. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 9.
11. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 10.
12. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 11.

## Studio practice, from published sources

- **Rig planning.** purpose: Plan the rig before building it, because mistakes are hard to fix once animation starts.
- **Character breakdown.** purpose: Separate every movable part of the character model onto its own layer.
- **Rigging.** purpose: Arrange the parts into a hierarchy with pegs and a master peg so they can be posed.
- **Rig controls and deformers.** purpose: Add deformers and master controllers so a complex rig stays simple to drive. gate: The test is whether the animator can use it quickly without lag. handoff: Animator-friendly assets are passed to the animators.
- **Preproduction and animatic.** purpose: Plan shots in detail so the animation team can finish on time.
- **Animation.** purpose: Pose the parts at key frames and let the software fill in between them.
- **Compositing.** purpose: Light the scene, add blur, depth and line texture, and place 2D characters over 3D-built sets.

Sources:

- Harmony documentation: rigging, scene setup and animating cut-out characters (Toon Boom Animation, ): https://docs.toonboom.com/help/harmony-24/premium/getting-started/character-building.html
- Making of The Duke's Game, part 2: rigging, animation, comp (Toon Boom (interview with Mercury Filmworks), 2022): https://www.toonboom.com/making-of-the-dukes-game-part-2-rigging-animation-comp
- Oli Putland on assembling The Empress rig in Harmony Premium (Toon Boom (interview), 2021): https://www.toonboom.com/?p=14245
