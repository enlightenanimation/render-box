# Hand-drawn 2D animation pipeline

Traditional drawn animation: story, design, boards and animatic, layout and backgrounds, key animation, clean-up and in-betweens, ink and paint, compositing, sound and delivery.

Ask for it by: traditional 2D animation, hand-animated film, drawn animation pipeline, frame by frame 2D. Lead skill: `skills/render-box-short-film/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: hand drawn animation; hand-drawn film; frame by frame drawing; traditional animation; 2d animated short; drawn animation; sketchbook animation; pencil animation; doodle animation; crayon drawing animation; watercolour animation; illustrated short film; animated drawings; rotoscope; dessin animé; animación dibujada a mano; 手绘动画; 手绘逐帧; 逐帧动画; 二维动画; 手描きアニメ; 작화 애니메이션; рисованная анимация; drawn by hand; every frame drawn; hand animated; hand-animated; 2d animation; traditional cel animation; hand animation; pencil test; paint on glass; hand painted animation; flipbook animation; line test; drawn frame by frame; traditionally animated; classic animation; cel animation; drawn on paper; drawing by drawing; one drawing after another; hand-drawn animation.

Words and deliverables that point to it: drawn, drawings, doodle, sketch, sketched, pencil, crayon, pastel, 2d, frame-by-frame, illustrated, flipbook, inbetweens, inbetweening, keyframes, drawing, traditionally, animator.

When a brief could also be another kind, ask: Should every frame be drawn by hand, rather than built from a rig, puppets or 3D models?

Kind skill, every stage in full: `skills/render-pipeline-hand-drawn-2d/SKILL.md`.

Styles whose craft follows it: `hand-drawn-sketch-and-doodle`, `mid-century-modern-cartoon`, `painted-watercolour-and-matte`, `pen-and-ink-and-engraving`, `ukiyo-e-and-japanese-woodblock`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `short-film`: mixed. Best for characters, performances, plates and shots: generate each shot from the character sheet and its storyboard frame. Not for titles, credits, the cut, the mix or a shot that must hold exact blocking: use the code route (edit, type, Blender previs).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief and premise (`brief`) | Fix what is being made, for whom, at what length and with what constraints, and the idea in one line. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | brief lock: every constraint named and measurable | brief to writing |
| 2 | Script and story (`script`) | Write the script or treatment to time. | `skills/render-studio-script/SKILL.md` | `story.compile`, `audio.speak`, `media.probe` | code route | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break | script to boards |
| 3 | Design and look development (`design`) | Design characters, sets and the look, and prove the look on one frame. | `skills/render-studio-look-dev/SKILL.md` | `image.edit`, `material.synth`, `blender.preview` | character sheet image; image from references | look lock: the style frame is approved and its palette and values are written down | designs and look to assets |
| 4 | Storyboard (`storyboard`) | Draw every shot's framing, action and timing. | `skills/render-studio-storyboard/SKILL.md` | `board.from_previs`, `svg.render`, `image.edit` | image from references (storyboard frame from character sheet) | board gate: one frame per shot, the slide question passes (render-studio-frames-are-film) | boards to editorial |
| 5 | Animatic (`animatic`) | Cut the boards to the voice and temp sound so the film's timing exists before any shot is made. | `skills/render-studio-animatic/SKILL.md` | `story.compile`, `media.concat`, `measure.cuts` | code route | timing lock: the animatic runs at the target length | animatic to layout and shots |
| 6 | Layout and backgrounds (`layout-bg`) | Draw each shot's layout (field, camera moves, character positions) and paint its background. | `skills/render-studio-layout/SKILL.md` | `image.paint`, `image.watercolour`, `image.perspective` | image from references (background) | layout gate: field and camera path match the animatic | layouts to key animation, backgrounds to compositing |
| 7 | Key animation (`key-animation`) | Draw the key poses and breakdowns that carry the acting, with timing charts. | `skills/render-studio-animation/SKILL.md` | `svg.strokes`, `image.boil`, `puppet.render` | code route | rough test reviewed in dailies (pencil test) | keys to clean-up |
| 8 | Clean-up and in-betweens (`cleanup`) | Trace the keys to the final line and draw the in-betweens on the timing charts. | `skills/render-studio-animation/SKILL.md` | `svg.strokes` | code route | line test: no line jumps; frame count matches the exposure sheet | clean frames to ink and paint |
| 9 | Ink and paint (`ink-paint`) | Fill each drawing with the colour model's flat colours and shadow tones. | `skills/render-studio-look-dev/SKILL.md` | `image.palette_lock`, `image.shadow_threshold`, `image.edit` | code route | colour gate: every fill is a colour-model colour (image.palette_lock) | painted cels to compositing |
| 10 | Compositing and camera (`compositing`) | Stack cels over backgrounds, add camera moves and effects, and render the shot. | `skills/render-studio-shots/SKILL.md` | `ffmpeg.run`, `puppet.render`, `video.steady_style` | code route | shot approved in dailies | final frames to editorial |
| 11 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 12 | Voice, score, effects and mix (`sound`) | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | speech; music; sound effect | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) | mix stems to finishing |
| 13 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 14 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **Brief and premise.** Needs from the stage before: the request. In: request, references. Out: brief.json, premise. Owner: producer, director. Check that ends it: brief lock: every constraint named and measurable. World at end: brief.json, premise, added to the world.
2. **Script and story.** Needs from the stage before: brief to writing. In: brief, premise. Out: script with timings. Owner: writer. Check that ends it: script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break. World at end: script with timings, added to the world beside the outputs of stage 1.
3. **Design and look development.** Needs from the stage before: script to boards. In: brief, script. Out: character and set designs, style frame, palette. Owner: art director, designers. Check that ends it: look lock: the style frame is approved and its palette and values are written down. World at end: character and set designs, style frame, palette, added to the world beside the outputs of stages 1 to 2.
4. **Storyboard.** Needs from the stage before: designs and look to assets. In: script, designs. Out: board frames per shot. Owner: story artist. Check that ends it: board gate: one frame per shot, the slide question passes (render-studio-frames-are-film). World at end: board frames per shot, added to the world beside the outputs of stages 1 to 3.
5. **Animatic.** Needs from the stage before: boards to editorial. In: boards, scratch voice. Out: animatic movie. Owner: editor. Check that ends it: timing lock: the animatic runs at the target length. World at end: animatic movie, added to the world beside the outputs of stages 1 to 4.
6. **Layout and backgrounds.** Needs from the stage before: animatic to layout and shots. In: animatic, designs. Out: layout drawings, painted backgrounds. Owner: layout artist, background painter. Check that ends it: layout gate: field and camera path match the animatic. World at end: layout drawings, painted backgrounds, added to the world beside the outputs of stages 1 to 5.
7. **Key animation.** Needs from the stage before: layouts to key animation, backgrounds to compositing. In: layouts, voice track. Out: rough key drawings, timing charts (exposure sheet). Owner: key animator. Check that ends it: rough test reviewed in dailies (pencil test). World at end: rough key drawings, timing charts (exposure sheet), added to the world beside the outputs of stages 1 to 6.
8. **Clean-up and in-betweens.** Needs from the stage before: keys to clean-up. In: approved keys, timing charts. Out: clean line drawings for every frame. Owner: clean-up artist, in-betweener. Check that ends it: line test: no line jumps; frame count matches the exposure sheet. World at end: clean line drawings for every frame, added to the world beside the outputs of stages 1 to 7.
9. **Ink and paint.** Needs from the stage before: clean frames to ink and paint. In: clean frames, colour models. Out: painted cels with alpha. Owner: ink and paint artist. Check that ends it: colour gate: every fill is a colour-model colour (image.palette_lock). World at end: painted cels with alpha, added to the world beside the outputs of stages 1 to 8.
10. **Compositing and camera.** Needs from the stage before: painted cels to compositing. In: cels, backgrounds, layouts. Out: final frames. Owner: compositor. Check that ends it: shot approved in dailies. World at end: final frames, added to the world beside the outputs of stages 1 to 9.
11. **Edit and conform.** Needs from the stage before: final frames to editorial. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 10.
12. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 11.
13. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 12.
14. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 13.

## Studio practice, from published sources

- **Script, storyboard and animatic.** purpose: Cut storyboard frames against a scratch voice track and revise the story over many rounds. gate: Animatic is locked before backgrounds and animation are made.
- **Look development.** purpose: Settle line quality, palette and materials.
- **Layout.** purpose: Stage each scene: place backgrounds, props and characters and refine camera and timing from the animatic. handoff: Layout starts core production, which runs through to finished compositing.
- **Background painting.** purpose: Paint the backgrounds in the chosen media.
- **Rough and key animation.** purpose: Draw the character movement frame by frame, at least 12 drawings per second of screen time.
- **Clean-up.** purpose: Turn drawings into the clean final line.
- **Ink and paint.** purpose: Fill characters and props from the colour model.
- **Lighting and effects layers.** purpose: Add light and texture so characters sit in the painted world.
- **Compositing and render.** purpose: Arrange levels, backgrounds and camera with timing on the exposure sheet and render frames.
- **Reel review, grade and sound.** purpose: Put the newest version of every scene back into the reels for the directors' notes. gate: Directors watch and comment before the next round.

Sources:

- Tradition and Technology: Inside the Beautifully Hand-Animated Wolfwalkers (Frame.io, on Cartoon Saloon, 2021): https://blog.frame.io/2021/05/03/made-in-frame-wolfwalkers/
- Production Workflow (Tahoma2D documentation, None): https://tahoma2d.readthedocs.io/en/latest/production_workflow.html
- Interview with the production designers of Klaus (ACM SIGGRAPH blog, 2019): https://blog.siggraph.org/?p=8714
