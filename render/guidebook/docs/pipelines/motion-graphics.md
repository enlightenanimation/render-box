# Motion graphics studio pipeline

A motion design job: brief, script or copy, style frames, storyboard, animatic, design-to-animation, sound, client review rounds and versioned delivery.

Ask for it by: motion design studio, brand film motion graphics, explainer graphics package, kinetic type video, broadcast graphics. Lead skill: `skills/render-box-title-and-logo-sting/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: motion graphics; motion design; animated text; kinetic type; kinetic typography; logo animation; logo sting; title sequence; animated titles; lower thirds; broadcast package; animated typography; graphics package; diseño en movimiento; 动态图形; 动效设计; 片头动画; モーショングラフィックス; 모션그래픽; моушн-дизайн; animated logo; logo reveal; title card; text animation; typography animation; animated shapes; explainer graphics; after effects; explainer animation; animated icons; logo intro; intro animation; opening titles; app promo; ui animation; screen saver; screensaver; loop for screens; social opener.

Words and deliverables that point to it: typography, type, titles, title, logo, bumper, ident, idents, typographic, lettering, icons, loop, looping, intro, outro, screensaver, slogan.

When a brief could also be another kind, ask: Is it moving graphics and type, rather than characters acting out a story?

Kind skill, every stage in full: `skills/render-pipeline-motion-graphics/SKILL.md`.

Project types that follow it: `app-and-website-demo` (whole), `channel-and-broadcast-package` (whole), `seamless-loop-and-generative-artwork` (stages animation), `social-short-with-captions` (whole), `title-and-logo-sting` (whole), `title-sequence-and-credits` (whole), `vj-loop-set` (stages animation, deliver).

Styles whose craft follows it: `abstract-3d-motion-design`, `flat-vector`, `glitch-crt-and-y2k-screen`, `kinetic-typography`, `memphis-design`, `motion-graphics`, `op-art-optical`, `plotter-and-geometric-line-art`, `retro-80s-and-90s-broadcast`, `shader-and-generative`, `stained-glass-and-mosaic`, `stencil-and-spray-paint`, `vector-display-wireframe`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `title-and-logo-sting`: code first. Best for the code route: the logo and title must be exact. Not for a generator, which redraws marks: a generated sound effect may suit the hit.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief (`brief`) | Fix the message, audience, length, formats and brand rules. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | brief signed off by the client | brief to design |
| 2 | Script and copy (`copy`) | Write the voiceover or on-screen copy to time. | `skills/render-studio-script/SKILL.md` | `audio.speak`, `media.probe` | code route | copy approved by the client; a scratch read (audio.speak) timed by media.probe fits the runtime | copy to style frames |
| 3 | Style frames (`style-frames`) | Design two to four finished frames that fix the look. | `skills/render-pipeline-motion-graphics/stages/style-frames.md` | `svg.render`, `image.edit`, `typst.compile` | image | client picks a direction | approved frames to boards |
| 4 | Storyboard (`storyboard`) | Lay out every beat as frames with transitions noted. | `skills/render-studio-storyboard/SKILL.md` | `svg.render` | code route | board approved | board to animatic |
| 5 | Animatic (`animatic`) | Time the board to the voice or music. | `skills/render-studio-animatic/SKILL.md` | `story.compile`, `music.beats`, `measure.cuts` | code route | timing approved | animatic to animation |
| 6 | Design to animation (`animation`) | Build and animate the scenes in code (vector, type, 3D). | `skills/render-pipeline-motion-graphics/stages/animation.md` | `lottie.render`, `manim.render`, `svg.morph`, `blender.render`, `web.capture` | code route | client review rounds: notes logged per version | scenes to sound |
| 7 | Music, voice and sound design (`sound`) | Lay the track, voice and effects to picture and mix. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `sound.design`, `mix.build`, `audio.loudness` | speech; music; sound effect | loudness at the platform target (audio.loudness) | mix to delivery |
| 8 | Versions and delivery (`deliver`) | Render each aspect ratio, length and language the brief names. | `skills/render-studio-grade-deliver/SKILL.md` | `video.reframe`, `media.transcode`, `media.verify` | code route | media.verify passes every version | files to the client |
| 9 | Client review (`review`) | Collect client notes per version and track the rounds. | `skills/render-studio-review/SKILL.md` | `media.evidence` | code route | final approval | approval to delivery |

## Each round: what it needs, what it adds, and the world at its end

1. **Brief.** Needs from the stage before: the request. In: client brief, brand guide. Out: brief.json. Owner: producer, creative director. Check that ends it: brief signed off by the client. World at end: brief.json, added to the world.
2. **Script and copy.** Needs from the stage before: brief to design. In: brief. Out: script, on-screen copy. Owner: writer. Check that ends it: copy approved by the client; a scratch read (audio.speak) timed by media.probe fits the runtime. World at end: script, on-screen copy, added to the world beside the outputs of stage 1.
3. **Style frames.** Needs from the stage before: copy to style frames. In: brief, copy, brand guide. Out: style frames. Owner: designer, art director. Check that ends it: client picks a direction. World at end: style frames, added to the world beside the outputs of stages 1 to 2.
4. **Storyboard.** Needs from the stage before: approved frames to boards. In: style frames, copy. Out: board. Owner: designer. Check that ends it: board approved. World at end: board, added to the world beside the outputs of stages 1 to 3.
5. **Animatic.** Needs from the stage before: board to animatic. In: board, voice or music. Out: animatic. Owner: animator. Check that ends it: timing approved. World at end: animatic, added to the world beside the outputs of stages 1 to 4.
6. **Design to animation.** Needs from the stage before: animatic to animation. In: board, style frames, animatic. Out: animated scenes. Owner: motion designer. Check that ends it: client review rounds: notes logged per version. World at end: animated scenes, added to the world beside the outputs of stages 1 to 5.
7. **Music, voice and sound design.** Needs from the stage before: scenes to sound. In: animation. Out: mix. Owner: sound designer. Check that ends it: loudness at the platform target (audio.loudness). World at end: mix, added to the world beside the outputs of stages 1 to 6.
8. **Versions and delivery.** Needs from the stage before: mix to delivery. In: final animation and mix. Out: delivery files. Owner: producer. Check that ends it: media.verify passes every version. World at end: delivery files, added to the world beside the outputs of stages 1 to 7.
9. **Client review.** Needs from the stage before: files to the client. In: versions. Out: notes, approvals. Owner: producer. Check that ends it: final approval. World at end: notes, approvals, added to the world beside the outputs of stages 1 to 8.

## Studio practice, from published sources

- **Creative brief.** purpose: Write down audience, single message, duration, deliverables and deadline. gate: Ends when the client signs the brief.
- **Mood boards.** purpose: Offer visual readings of the brief to agree the aesthetic direction. gate: The client chooses a direction.
- **Script and storyboard.** purpose: Fix what happens: a timed script and a shot-by-shot board where panels tie to lines. gate: Client approves; the voice producer too if the voice is external.
- **Style frames.** purpose: Show at final quality how a moment will look and lock the visual language.
- **Voice-over.** purpose: Record the voice after the script is signed off, so it drives timing.
- **Animatic.** purpose: Cut boards to the voice at real length to approve timing and pacing. gate: Client signs off pacing; shot durations are then locked.
- **Animation.** purpose: Rebuild the style frames as layered compositions and animate to the locked durations. gate: Client signs off picture, art director checks fidelity to the style frames.
- **Compositing and finishing.** purpose: Assemble elements into a final image with masking, effects and colour.
- **Sound design and mix.** purpose: Add music, voice and effects against the locked picture. gate: Client and animator approve, since sound shows timing problems.
- **Review rounds.** purpose: Each gate locks a layer; changes to a locked layer become change requests. gate: The approver writes approval in the review thread.
- **Delivery and export.** purpose: Package the approved work in every format named in the brief plus a master. gate: Ends when the client confirms the file list. handoff: Final check of version, size, frame rate and audio before handover.

Sources:

- The motion graphics production workflow, stage by stage (Art of Styleframe, 2026): https://artofstyleframe.com/blog/motion-graphics-production-workflow/
- Trust the Process (Mechanism Digital (studio), 2021): https://www.mechanismdigital.com/post/trust-the-process
- The animation process: a step-by-step guide (Cub Studio, ): https://cubstudio.squarespace.com/animation-process
- Motion Graphics Workflow: From Brief to Final Render (MotionMedia, 2026): https://www.motionmedia.com/mm-blog/motion-graphics-workflow-from-brief-to-final-render/
