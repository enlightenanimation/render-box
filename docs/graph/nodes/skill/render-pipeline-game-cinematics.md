# render-pipeline-game-cinematics

Render Box skill · `skill:render-pipeline-game-cinematics`

The full ordered pipeline for real-time and game cinematics - in-engine cutscenes, story scenes between gameplay, real-time animated shorts and pre-rendered cinematics made in an engine - from the cut planned as data through previs, performance (body and face), lighting masters, the engine sequence with its gameplay hand-off, rendering with warm-up, review, sound and delivery. Load it when a scene is built and played in a game engine or a real-time scene graph (Godot, three.js, Blender's real-time path on a GPU machine); load render-box-game-trailer-and-store-capsule for a trailer cut from gameplay captures.

- Source: skills/render-pipeline-game-cinematics/SKILL.md

## Links

- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-pipeline-game-cinematics/stages/light-masters.md:15 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-pipeline-game-cinematics/stages/render.md:14 names blender.render
- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-pipeline-game-cinematics/stages/performance.md:11 names face.from_audio
- uses [face.readback](../op/face.readback.md) (`op:face.readback`): skills/render-pipeline-game-cinematics/stages/performance.md:17 names face.readback
- uses [face.visemes](../op/face.visemes.md) (`op:face.visemes`): skills/render-pipeline-game-cinematics/stages/performance.md:12 names face.visemes
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-pipeline-game-cinematics/stages/performance.md:10 names human.build
- uses [interactive.play](../op/interactive.play.md) (`op:interactive.play`): skills/render-pipeline-game-cinematics/stages/plan.md:15 names interactive.play
- uses [measure.cuts](../op/measure.cuts.md) (`op:measure.cuts`): skills/render-pipeline-game-cinematics/stages/sequence.md:17 names measure.cuts
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): skills/render-pipeline-game-cinematics/stages/light-masters.md:16 names measure.grade
- uses [measure.motion](../op/measure.motion.md) (`op:measure.motion`): skills/render-pipeline-game-cinematics/stages/performance.md:16 names measure.motion
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-pipeline-game-cinematics/stages/render.md:15 names measure.visual
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-pipeline-game-cinematics/stages/render.md:15 names media.transcode
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-pipeline-game-cinematics/stages/render.md:16 names media.verify
- uses [motion.match](../op/motion.match.md) (`op:motion.match`): skills/render-pipeline-game-cinematics/stages/performance.md:8 names motion.match
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): skills/render-pipeline-game-cinematics/stages/performance.md:8 names motion.retarget
- uses [rig.auto](../op/rig.auto.md) (`op:rig.auto`): skills/render-pipeline-game-cinematics/stages/performance.md:10 names rig.auto
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-pipeline-game-cinematics/stages/light-masters.md:15 names sandbox.run
- uses [story.compile](../op/story.compile.md) (`op:story.compile`): skills/render-pipeline-game-cinematics/stages/plan.md:14 names story.compile
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-pipeline-game-cinematics/stages/render.md:15 names video.frames
- uses [video.mocap](../op/video.mocap.md) (`op:video.mocap`): skills/render-pipeline-game-cinematics/stages/performance.md:7 names video.mocap
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-pipeline-game-cinematics/stages/light-masters.md:17 names web.capture
- uses [web.snapshot](../op/web.snapshot.md) (`op:web.snapshot`): skills/render-pipeline-game-cinematics/stages/light-masters.md:16 names web.snapshot
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-pipeline-game-cinematics/SKILL.md:3 names Blender
- uses [godot](../tool/godot.md) (`tool:godot`): skills/render-pipeline-game-cinematics/SKILL.md:3 names godot
- uses [three](../tool/three.md) (`tool:three`): skills/render-pipeline-game-cinematics/SKILL.md:3 names three.js
- uses [xvfb](../tool/xvfb.md) (`tool:xvfb`): skills/render-pipeline-game-cinematics/lessons.md:23 names xvfb
