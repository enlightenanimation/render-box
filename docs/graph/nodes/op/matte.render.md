# matte.render

Render Box operation · `op:matte.render`

A matte painting with people in it (render.matte.v1, worker/previs.py's docstring): one projection camera (location, look_at, focal_mm, sensor_mm), painted layers as cards filling its view at depth_m (each picture projected from that...

- Source: ops.py (OPS['matte.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: matte painting, matte.render, painted backdrop, 数字绘景

## Guidance

A matte painting with people in it (render.matte.v1, worker/previs.py's docstring): one projection camera (location, look_at, focal_mm, sensor_mm), painted layers as cards filling its view at depth_m (each picture projected from that camera, hazed by the atmosphere's density), figures (human.build's .blend, or a proxy) standing on the ground plane with a shadow catcher, and a sun key by azimuth and elevation. A layer may say what the painting shows: horizon_y (pixels, or [left, right]), vanishing_points ({px, direction?}), seams (the card sides that must blend into the layer behind) and key_azimuth_deg. Renders one frame (lit Cycles by default; render none skips it) and writes out/matte.png, out/dump.json, out/matte.blend and out/metrics.json: X01 the painted horizon within 2 px of the camera's, X02 each vanishing point within 1% of the width of the camera's for its direction (or on its horizon), X03 each figure's scale against the camera height (the horizon crosses a standing figure at camera height over figure height, against the painted horizon of the layer it stands on), X04 feet on the ground within 3% of height, X05 each declared seam's delta E under 6, and the warning X06 key light within 15 degrees of the painting's sun. Vanishing points and horizons are the painter's declared figures; reading them from the pixels is not built yet. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row matte.render: writes out/dump.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row matte.render: writes out/matte.png

## Linked from

- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenCV planar homography tutorial](https://docs.opencv.org/4.x/d9/dab/tutorial_homography.html) · Reviewed 2026-12-12 · For matte.render, use each planar card’s pose and the calibrated camera to predict where its marked points project into the frame.
  **Limit** · A single homography cannot describe a scene with arbitrary depth. Check occlusion order and ground contact separately for people on different planes.
- [Blender lens and sensor to field-of-view conversion](https://raw.githubusercontent.com/blender/blender/main/source/blender/makesrna/intern/rna_camera.cc) · Reviewed 2026-12-12 · matte.render takes one projection camera with focal_mm and sensor_mm inside the scene. A painted layer fills that camera at its specified depth_m. Check perspective using the same horizontal sensor fit.
  **Limit** · Layer depth and camera placement are author inputs. One view cannot establish the geometry behind a projected card.
