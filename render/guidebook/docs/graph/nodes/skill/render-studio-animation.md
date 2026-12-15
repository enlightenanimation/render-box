# render-studio-animation

Render Box skill · `skill:render-studio-animation`

Animate rigged characters for a staged film in three passes (blocking, spline, polish, with facial animation and lip sync from the picked voice take), in Blender for 3D or as a 2D cut-out page, each pass measured before it is judged. Load it for stage 14 on route A, E and 2D shots, once rigs, previs and voice picks exist.

- Source: skills/render-studio-animation/SKILL.md

## Links

- uses [audio.align](../op/audio.align.md) (`op:audio.align`): skills/render-studio-animation/kinds.md:13 names audio.align
- uses [audio.dialogue_time](../op/audio.dialogue_time.md) (`op:audio.dialogue_time`): skills/render-studio-animation/kinds.md:13 names audio.dialogue_time
- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`): skills/render-studio-animation/field-notes.md:8 names audio.speak
- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-studio-animation/lane-facial-animation.md:17 names audio.transcribe
- uses [blender.check](../op/blender.check.md) (`op:blender.check`): skills/render-studio-animation/lane-complex-rigging.md:19 names blender.check
- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-studio-animation/SKILL.md:71 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-studio-animation/kinds.md:14 names blender.render
- uses [cloth.sim](../op/cloth.sim.md) (`op:cloth.sim`): skills/render-studio-animation/kinds.md:15 names cloth.sim
- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-studio-animation/SKILL.md:96 names face.from_audio
- uses [face.readback](../op/face.readback.md) (`op:face.readback`): skills/render-studio-animation/lane-facial-animation.md:13 names face.readback
- uses [face.shapes_from_template](../op/face.shapes_from_template.md) (`op:face.shapes_from_template`): skills/render-studio-animation/lane-facial-animation.md:32 names face.shapes_from_template
- uses [face.visemes](../op/face.visemes.md) (`op:face.visemes`): skills/render-studio-animation/lane-facial-animation.md:23 names face.visemes
- uses [hair.batch](../op/hair.batch.md) (`op:hair.batch`): skills/render-studio-animation/lane-cloth-animation.md:12 names hair.batch
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-studio-animation/body_motion.md:12 names human.build
- uses [image.anime_fx](../op/image.anime_fx.md) (`op:image.anime_fx`): skills/render-studio-animation/kinds.md:11 names image.anime_fx
- uses [image.boil](../op/image.boil.md) (`op:image.boil`): skills/render-studio-animation/kinds.md:9 names image.boil
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-studio-animation/lane-complex-rigging.md:67 names image.sheet
- uses [liquid.surface](../op/liquid.surface.md) (`op:liquid.surface`): skills/render-studio-animation/kinds.md:17 names liquid.surface
- uses [manim.render](../op/manim.render.md) (`op:manim.render`): skills/render-studio-animation/field-notes.md:8 names manim.render
- uses [measure.motion](../op/measure.motion.md) (`op:measure.motion`): skills/render-studio-animation/body_motion.md:15 names measure.motion
- uses [measure.text_match](../op/measure.text_match.md) (`op:measure.text_match`): skills/render-studio-animation/field-notes.md:8 names measure.text_match
- uses [motion.match](../op/motion.match.md) (`op:motion.match`): skills/render-studio-animation/body_motion.md:8 names motion.match
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): skills/render-studio-animation/body_motion.md:11 names motion.retarget
- uses [motion.spring](../op/motion.spring.md) (`op:motion.spring`): skills/render-studio-animation/kinds.md:8 names motion.spring
- uses [motion.step](../op/motion.step.md) (`op:motion.step`): skills/render-studio-animation/kinds.md:14 names motion.step
- uses [particles.batch](../op/particles.batch.md) (`op:particles.batch`): skills/render-studio-animation/lane-cloth-animation.md:15 names particles.batch
- uses [particles.cpu](../op/particles.cpu.md) (`op:particles.cpu`): skills/render-studio-animation/kinds.md:15 names particles.cpu
- uses [physics.batch](../op/physics.batch.md) (`op:physics.batch`): skills/render-studio-animation/lane-cloth-animation.md:14 names physics.batch
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-studio-animation/lane-cloth-animation.md:14 names physics.run
- uses [previs.render](../op/previs.render.md) (`op:previs.render`): skills/render-studio-animation/body_motion.md:18 names previs.render
- uses [puppet.render](../op/puppet.render.md) (`op:puppet.render`): skills/render-studio-animation/SKILL.md:14 names puppet.render
- uses [rig.auto](../op/rig.auto.md) (`op:rig.auto`): skills/render-studio-animation/kinds.md:15 names rig.auto
- uses [rig.build](../op/rig.build.md) (`op:rig.build`): skills/render-studio-animation/lane-complex-rigging.md:13 names rig.build
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-studio-animation/SKILL.md:75 names sandbox.run
- uses [svg.strokes](../op/svg.strokes.md) (`op:svg.strokes`): skills/render-studio-animation/kinds.md:9 names svg.strokes
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-studio-animation/field-notes.md:8 names video.frames
- uses [video.lip_sync](../op/video.lip_sync.md) (`op:video.lip_sync`): skills/render-studio-animation/lane-facial-animation.md:16 names video.lip_sync
- uses [video.mocap](../op/video.mocap.md) (`op:video.mocap`): skills/render-studio-animation/body_motion.md:24 names video.mocap
- uses [video.portrait_animate](../op/video.portrait_animate.md) (`op:video.portrait_animate`): skills/render-studio-animation/lane-facial-animation.md:16 names video.portrait_animate
- uses [video.pose_track](../op/video.pose_track.md) (`op:video.pose_track`): skills/render-studio-animation/body_motion.md:27 names video.pose_track
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-studio-animation/SKILL.md:111 names web.capture
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-studio-animation/SKILL.md:3 names Blender
- uses [bone-2d](../tool/bone-2d.md) (`tool:bone-2d`): skills/render-studio-animation/SKILL.md:121 names bone-2d
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-studio-animation/SKILL.md:119 names boxes
- uses [faceunits01](../tool/faceunits01.md) (`tool:faceunits01`): skills/render-studio-animation/lessons.md:11 names faceunits01
- uses [makehuman-system-assets](../tool/makehuman-system-assets.md) (`tool:makehuman-system-assets`): skills/render-studio-animation/lessons.md:11 names makehuman-system-assets
- uses [manim](../tool/manim.md) (`tool:manim`): skills/render-studio-animation/field-notes.md:7 names Manim
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): skills/render-studio-animation/body_motion.md:27 names MediaPipe
- uses [motion-library](../tool/motion-library.md) (`tool:motion-library`): skills/render-studio-animation/lessons.md:11 names motion-library
- uses [motion-library-ual1](../tool/motion-library-ual1.md) (`tool:motion-library-ual1`): skills/render-studio-animation/lessons.md:11 names motion-library-ual1
- uses [motion-library-ual2](../tool/motion-library-ual2.md) (`tool:motion-library-ual2`): skills/render-studio-animation/lessons.md:11 names motion-library-ual2
- uses [mpfb](../tool/mpfb.md) (`tool:mpfb`): skills/render-studio-animation/lessons.md:11 names mpfb
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-studio-animation/lane-cloth-animation.md:14 names mujoco
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-studio-animation/lane-cloth-animation.md:44 names pin
- uses [rhubarb](../tool/rhubarb.md) (`tool:rhubarb`): skills/render-studio-animation/SKILL.md:36 names Rhubarb
- uses [scipy](../tool/scipy.md) (`tool:scipy`): skills/render-studio-animation/lane-complex-rigging.md:30 names scipy
- uses [trimesh](../tool/trimesh.md) (`tool:trimesh`): skills/render-studio-animation/lane-complex-rigging.md:30 names trimesh
- uses [wav2vec2-base-960h](../tool/wav2vec2-base-960h.md) (`tool:wav2vec2-base-960h`): skills/render-studio-animation/lane-facial-animation.md:26 names wav2vec2-base-960h

## Linked from

- [Block body animation from beats with support and reading criteria](../method/block-body-animation-from-beats-with-support-and-reading-criteria.md) (`method:block-body-animation-from-beats-with-support-and-reading-criteria`) alternative to this
- [3D animated film pipeline](../pipeline/animated-3d-film.md) (`pipeline:animated-3d-film`) uses this
- [Anime studio production pipeline](../pipeline/anime-studio.md) (`pipeline:anime-studio`) uses this
- [Cut-out and rigged 2D pipeline](../pipeline/cut-out-2d.md) (`pipeline:cut-out-2d`) uses this
- [Real-time and game cinematics pipeline](../pipeline/game-cinematics.md) (`pipeline:game-cinematics`) uses this
- [Hand-drawn 2D animation pipeline](../pipeline/hand-drawn-2d.md) (`pipeline:hand-drawn-2d`) uses this
- [Product visualisation pipeline](../pipeline/product-viz.md) (`pipeline:product-viz`) uses this
- [Stop motion pipeline](../pipeline/stop-motion.md) (`pipeline:stop-motion`) uses this
- [VFX shot work pipeline](../pipeline/vfx-shot.md) (`pipeline:vfx-shot`) uses this
