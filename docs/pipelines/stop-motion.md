# Stop motion pipeline

Frame-by-frame photographed animation: story, design, boards and animatic, puppet and set fabrication, shooting frame by frame, rig removal and compositing, editorial, sound and grade.

Ask for it by: claymation, stop-motion short, puppet animation on a set, frame by frame under the camera. Lead skill: `skills/render-box-short-film/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: stop motion; stop-motion; claymation; clay animation; clay characters; plasticine; puppets on a set; miniature set; felt puppets; brickfilm; lego animation; animación stop motion; 定格动画; 黏土动画; コマ撮り; クレイアニメ; 스톱모션; пластилиновая анимация; кукольная анимация; puppet animation; object animation; frame by frame photography; modelling clay; handmade puppets; plasticine figures; photo at a time; frame by frame photographs; moved between frames; nudged between frames; moved between shots; animated by hand on a tabletop; model animation; tabletop animation; plasticine animation; clay figures; paper cut-out animation.

Words and deliverables that point to it: clay, claymation, plasticine, stopmotion, puppet, miniature, miniatures, armature, felt, papercraft, pixilation, brickfilm, aardman, laika, animator moves, figurines, handmade, photographed, tabletop.

When a brief could also be another kind, ask: Should it look like physical objects photographed one frame at a time?

Kind skill, every stage in full: `skills/render-pipeline-stop-motion/SKILL.md`.

Styles whose craft follows it: `crayon-and-oil-pastel`, `paper-collage-clay-and-stop-motion`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `short-film`: mixed. Best for characters, performances, plates and shots: generate each shot from the character sheet and its storyboard frame. Not for titles, credits, the cut, the mix or a shot that must hold exact blocking: use the code route (edit, type, Blender previs).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief and premise (`brief`) | Fix what is being made, for whom, at what length and with what constraints, and the idea in one line. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | brief lock: every constraint named and measurable | brief to writing |
| 2 | Script and story (`script`) | Write the script or treatment to time. | `skills/render-studio-script/SKILL.md` | `story.compile`, `audio.speak`, `media.probe` | code route | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break | script to boards |
| 3 | Design and look development (`design`) | Design characters, sets and the look, and prove the look on one frame. | `skills/render-studio-look-dev/SKILL.md` | `image.edit`, `material.synth`, `blender.preview` | character sheet image; image from references | look lock: the style frame is approved and its palette and values are written down | designs and look to assets |
| 4 | Storyboard (`storyboard`) | Draw every shot's framing, action and timing. | `skills/render-studio-storyboard/SKILL.md` | `board.from_previs`, `svg.render`, `image.edit` | image from references (storyboard frame from character sheet) | board gate: one frame per shot, the slide question passes (render-studio-frames-are-film) | boards to editorial |
| 5 | Animatic (`animatic`) | Cut the boards to the voice and temp sound so the film's timing exists before any shot is made. | `skills/render-studio-animatic/SKILL.md` | `story.compile`, `media.concat`, `measure.cuts` | code route | timing lock: the animatic runs at the target length | animatic to layout and shots |
| 6 | Puppets, sets and props (`fabrication`) | Build armatured puppets, replacement faces, sets and props to scale; in Render Box, model them so they read as handmade. | `skills/render-pipeline-stop-motion/stages/fabrication.md` | `model.preview`, `material.synth`, `face.shapes_from_template` | code route | fabrication gate: the puppet holds every pose on the board | puppets and sets to the stage |
| 7 | Shoot frame by frame (`shoot`) | Animate and photograph one frame at a time on 1s or 2s; in Render Box, render on stepped time with handmade jitter. | `skills/render-pipeline-stop-motion/stages/shoot.md` | `motion.step`, `image.boil`, `blender.render` | code route | frame test reviewed at the end of each shot day | frames to post |
| 8 | Rig removal and compositing (`rig-removal`) | Paint out rigs and supports and composite elements shot separately. | `skills/render-pipeline-stop-motion/stages/rig-removal.md` | `video.inpaint`, `image.inpaint`, `ffmpeg.run` | code route | no rig visible in any frame (measure.visual) | clean frames to editorial |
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
6. **Puppets, sets and props.** Needs from the stage before: animatic to layout and shots. In: designs. Out: puppets, sets (physical) or handmade-look models. Owner: fabricators, puppet makers. Check that ends it: fabrication gate: the puppet holds every pose on the board. World at end: puppets, sets (physical) or handmade-look models, added to the world beside the outputs of stages 1 to 5.
7. **Shoot frame by frame.** Needs from the stage before: puppets and sets to the stage. In: puppets, sets, animatic, voice. Out: frame sequences per shot. Owner: animator, camera and lighting. Check that ends it: frame test reviewed at the end of each shot day. World at end: frame sequences per shot, added to the world beside the outputs of stages 1 to 6.
8. **Rig removal and compositing.** Needs from the stage before: frames to post. In: frame sequences. Out: clean composited frames. Owner: compositor. Check that ends it: no rig visible in any frame (measure.visual). World at end: clean composited frames, added to the world beside the outputs of stages 1 to 7.
9. **Edit and conform.** Needs from the stage before: clean frames to editorial. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 8.
10. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 9.
11. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 10.
12. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 11.

## Studio practice, from published sources

- **Storyboard and animatic.** purpose: Get the rhythm and scope of the film before anything is built or shot. gate: A section goes to production when editorial is confident in it.
- **Character design and puppet fabrication.** purpose: Build puppets that can perform, including fur, faces and internal mechanisms. gate: Materials such as fur are tested for weeks until they can be animated.
- **Set building and dressing.** purpose: Make the physical locations the puppets perform in.
- **Shot setup.** purpose: Dress the set, pose puppets and set camera, lighting and rigs before animating. gate: Everything is checked through several layers of approval before the animator starts; a setup takes two to three days at best.
- **Frame-by-frame animation.** purpose: Perform through the puppet one frame at a time.
- **Puppet clean-up, effects and set extension.** purpose: Paint puppets cosmetically and extend the world digitally, shooting elements on green screen where needed. handoff: Separate passes are combined in compositing.
- **Lighting dailies and editorial.** purpose: Look at renders quickly and change the work the same day.

Sources:

- Missing Link: interview with the LAIKA visual effects team (ACM SIGGRAPH blog, 2020): https://blog.siggraph.org/?p=9151
- How Laika made ambitious stop-motion animation Missing Link (Screen Daily, None): https://screendaily.com/features/how-laika-made-ambitious-stop-motion-animation-missing-link/5145578.article
- Two Years in the Making (ParaNorman production) (Focus Features, 2012): https://www.focusfeatures.com/article/two__years_in_the_making
