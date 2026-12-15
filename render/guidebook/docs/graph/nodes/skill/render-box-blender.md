# render-box-blender

Render Box skill · `skill:render-box-blender`

Render Blender scenes on Render Box: preview at a few samples, then final frames, then frames to video. Use when a task needs a .blend file or a Blender Python script turned into images or an animation.

- Source: skills/render-box-blender/SKILL.md

## Links

- uses [audio.transcribe](../op/audio.transcribe.md) (`op:audio.transcribe`): skills/render-box-blender/characters.md:35 names audio.transcribe
- uses [blender.check](../op/blender.check.md) (`op:blender.check`): skills/render-box-blender/SKILL.md:136 names blender.check
- uses [blender.lineart_svg](../op/blender.lineart_svg.md) (`op:blender.lineart_svg`): skills/render-box-blender/SKILL.md:101 names blender.lineart_svg
- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-box-blender/SKILL.md:12 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-blender/SKILL.md:12 names blender.render
- uses [cloth.drape](../op/cloth.drape.md) (`op:cloth.drape`): skills/render-box-blender/SKILL.md:101 names cloth.drape
- uses [face.from_audio](../op/face.from_audio.md) (`op:face.from_audio`): skills/render-box-blender/characters.md:26 names face.from_audio
- uses [face.shapes_from_template](../op/face.shapes_from_template.md) (`op:face.shapes_from_template`): skills/render-box-blender/SKILL.md:101 names face.shapes_from_template
- uses [face.visemes](../op/face.visemes.md) (`op:face.visemes`): skills/render-box-blender/SKILL.md:101 names face.visemes
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-blender/SKILL.md:123 names ffmpeg.run
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-box-blender/characters.md:20 names human.build
- uses [image.film_look](../op/image.film_look.md) (`op:image.film_look`): skills/render-box-blender/generated.md:21 names image.film_look
- uses [image.hatch](../op/image.hatch.md) (`op:image.hatch`): skills/render-box-blender/generated.md:9 names image.hatch
- uses [image.palette_lut](../op/image.palette_lut.md) (`op:image.palette_lut`): skills/render-box-blender/generated.md:15 names image.palette_lut
- uses [image.pixel_clean](../op/image.pixel_clean.md) (`op:image.pixel_clean`): skills/render-box-blender/recipes.md:26 names image.pixel_clean
- uses [image.shadow_threshold](../op/image.shadow_threshold.md) (`op:image.shadow_threshold`): skills/render-box-blender/SKILL.md:77 names image.shadow_threshold
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-box-blender/characters.md:31 names image.sheet
- uses [image.streamlines](../op/image.streamlines.md) (`op:image.streamlines`): skills/render-box-blender/generated.md:9 names image.streamlines
- uses [image.tonemap](../op/image.tonemap.md) (`op:image.tonemap`): skills/render-box-blender/SKILL.md:23 names image.tonemap
- uses [kit.isometric](../op/kit.isometric.md) (`op:kit.isometric`): skills/render-box-blender/SKILL.md:101 names kit.isometric
- uses [liquid.surface](../op/liquid.surface.md) (`op:liquid.surface`): skills/render-box-blender/SKILL.md:101 names liquid.surface
- uses [measure.cuts](../op/measure.cuts.md) (`op:measure.cuts`): skills/render-box-blender/generated.md:18 names measure.cuts
- uses [measure.grain](../op/measure.grain.md) (`op:measure.grain`): skills/render-box-blender/generated.md:21 names measure.grain
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-box-blender/SKILL.md:125 names media.transcode
- uses [model.bake](../op/model.bake.md) (`op:model.bake`): skills/render-box-blender/SKILL.md:101 names model.bake
- uses [model.sprite_sheet](../op/model.sprite_sheet.md) (`op:model.sprite_sheet`): skills/render-box-blender/SKILL.md:101 names model.sprite_sheet
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): skills/render-box-blender/characters.md:63 names motion.retarget
- uses [nodes.build](../op/nodes.build.md) (`op:nodes.build`): skills/render-box-blender/SKILL.md:101 names nodes.build
- uses [particles.batch](../op/particles.batch.md) (`op:particles.batch`): skills/render-box-blender/generated.md:11 names particles.batch
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-blender/generated.md:11 names physics.run
- uses [procgen.blocks](../op/procgen.blocks.md) (`op:procgen.blocks`): skills/render-box-blender/SKILL.md:101 names procgen.blocks
- uses [procgen.room](../op/procgen.room.md) (`op:procgen.room`): skills/render-box-blender/SKILL.md:101 names procgen.room
- uses [procgen.terrain](../op/procgen.terrain.md) (`op:procgen.terrain`): skills/render-box-blender/SKILL.md:101 names procgen.terrain
- uses [puppet.render](../op/puppet.render.md) (`op:puppet.render`): skills/render-box-blender/characters.md:40 names puppet.render
- uses [rig.auto](../op/rig.auto.md) (`op:rig.auto`): skills/render-box-blender/SKILL.md:101 names rig.auto
- uses [rig.build](../op/rig.build.md) (`op:rig.build`): skills/render-box-blender/SKILL.md:101 names rig.build
- uses [rig.spring](../op/rig.spring.md) (`op:rig.spring`): skills/render-box-blender/SKILL.md:101 names rig.spring
- uses [video.alpha](../op/video.alpha.md) (`op:video.alpha`): skills/render-box-blender/generated.md:20 names video.alpha
- uses [video.camera_solve](../op/video.camera_solve.md) (`op:video.camera_solve`): skills/render-box-blender/generated.md:19 names video.camera_solve
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): skills/render-box-blender/generated.md:21 names video.grade_match
- uses [video.transition](../op/video.transition.md) (`op:video.transition`): skills/render-box-blender/generated.md:17 names video.transition
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-blender/SKILL.md:3 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-blender/characters.md:28 names boxes
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): skills/render-box-blender/extensions.md:14 names Lottie
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-blender/SKILL.md:23 names numpy
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-blender/characters.md:46 names pin
- uses [tony-mc-mapface](../tool/tony-mc-mapface.md) (`tool:tony-mc-mapface`): skills/render-box-blender/SKILL.md:23 names tony-mc-mapface

## Linked from

- [Build bpy scenes headless and export glTF before rendering](../method/build-bpy-scenes-headless-and-export-gltf-before-rendering.md) (`method:build-bpy-scenes-headless-and-export-gltf-before-rendering`) alternative to this
