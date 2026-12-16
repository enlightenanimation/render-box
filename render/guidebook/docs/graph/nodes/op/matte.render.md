# matte.render

Render Box operation · `op:matte.render`

A matte painting with people in it (render.matte.v1, worker/previs.py's docstring): one projection camera (location, look_at, focal_mm, sensor_mm), painted layers as cards filling its view at depth_m (each picture projected from that...

- Source: ops.py (OPS['matte.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: matte painting, matte.render, painted backdrop, 数字绘景
- 'matte painting' also names, in rank order: `skill:render-box-environment-and-diorama`, `style:painted-watercolour-and-matte`

## Guidance

A matte painting with people in it (render.matte.v1, worker/previs.py's docstring): one projection camera (location, look_at, focal_mm, sensor_mm), painted layers as cards filling its view at depth_m (each picture projected from that camera, hazed by the atmosphere's density), figures (human.build's .blend, or a proxy) standing on the ground plane with a shadow catcher, and a sun key by azimuth and elevation. A layer may say what the painting shows: horizon_y (pixels, or [left, right]), vanishing_points ({px, direction?}), seams (the card sides that must blend into the layer behind) and key_azimuth_deg. Renders one frame (lit Cycles by default; render none skips it) and writes out/matte.png, out/dump.json, out/matte.blend and out/metrics.json: X01 the painted horizon within 2 px of the camera's, X02 each vanishing point within 1% of the width of the camera's for its direction (or on its horizon), X03 each figure's scale against the camera height (the horizon crosses a standing figure at camera height over figure height, against the painted horizon of the layer it stands on), X04 feet on the ground within 3% of height, X05 each declared seam's delta E under 6, and the warning X06 key light within 15 degrees of the painting's sun. A layer may instead give geometry (a .glb, .gltf, .obj or .blend of the call's inputs, in the scene's metres; objects picks meshes of a .blend by name): its picture is then projected from the camera onto those meshes in the same call, each face corner given the place it lands in the camera's frame as its UV (a UV map named projection, so the projection holds when a later shot moves the camera), and depth_m only sets its haze. The dump gives the share of the geometry's points in view and of its area seen at a grazing angle, and the warning X07 fires when more than 25% of the area is grazing or under 90% of the points are in view: there the painting smears and wants a second projection. Vanishing points and horizons are the painter's declared figures (image.perspective reads them from the pixels). Built and tested outside Blender only: the projection has not run in Blender on a machine yet. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for projected matte paintings with people. Not for cutting out a subject: use image.remove_background.

## Choice

- Best for: projected matte paintings with people
- Not for: cutting out a subject
- Instead: `image.remove_background`
- Costs: cpu on cpu, start 45.0 s, 40 s per call (estimate)
- Limits: wall 1200 s
- Evidence (best_for, row): ops.py OPS['matte.render'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, the cards and figures, one Cycles frame with a shadow catcher; not yet measured
- Evidence (limits, row): ops.py OPS['matte.render'] params and guidance
- Evidence (instead, row): ops.py OPS['image.remove_background'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row matte.render: writes out/dump.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row matte.render: writes out/matte.png
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row matte.render: its guidance names Blender

## Linked from

- [GeoCalib](../repo/cvg--geocalib.md) (`repo:cvg/geocalib`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Luminous painted-sky anime](../style/anime--luminous-painted-sky-anime.md) (`style:anime/luminous-painted-sky-anime`) uses this
- [Nineties retro cel](../style/anime--nineties-retro-cel.md) (`style:anime/nineties-retro-cel`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Anime background painting (gouache)](../style/painted-watercolour-and-matte--anime-background-painting-gouache.md) (`style:painted-watercolour-and-matte/anime-background-painting-gouache`) uses this
- [Film matte painting with projection](../style/painted-watercolour-and-matte--film-matte-painting-with-projection.md) (`style:painted-watercolour-and-matte/film-matte-painting-with-projection`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenCV planar homography tutorial](https://docs.opencv.org/4.x/d9/dab/tutorial_homography.html) · Reviewed 2026-12-12 · For matte.render, use each planar card’s pose and the calibrated camera to predict where its marked points project into the frame.
  **Limit** · A single homography cannot describe a scene with arbitrary depth. Check occlusion order and ground contact separately for people on different planes.
- [Blender lens and sensor to field-of-view conversion](https://raw.githubusercontent.com/blender/blender/main/source/blender/makesrna/intern/rna_camera.cc) · Reviewed 2026-12-12 · matte.render takes one projection camera with focal_mm and sensor_mm inside the scene. A painted layer fills that camera at its specified depth_m. Check perspective using the same horizontal sensor fit.
  **Limit** · Layer depth and camera placement are author inputs. One view cannot establish the geometry behind a projected card.
