# blender.render

Render Box operation · `op:blender.render`

Final Blender frames, on a GPU where the machine has one (the hosted engine asks for an NVIDIA L4, and falls back to 16 vCPU when none is free within three minutes; the log's BLENDER_DEVICE line says which): Cycles at the samples you...

- Source: ops.py (OPS['blender.render'])
- Status: offered
- State: world_derived
- Also called: blender.render

## Guidance

Final Blender frames, on a GPU where the machine has one (the hosted engine asks for an NVIDIA L4, and falls back to 16 vCPU when none is free within three minutes; the log's BLENDER_DEVICE line says which): Cycles at the samples you set (1 to 4096; adaptive sampling stops early where the image is clean), with denoise (OpenImageDenoise) on request, at resolution_x by resolution_y and resolution_percentage when set (the file's own otherwise), one out/frame_NNNN.png a frame, or .exr with format OPEN_EXR. The scene is a .blend input, a Python script on Blender's empty startup scene, or both, as for blender.preview: preview first at a few samples, then render the same inputs here. Send the whole range as one call, never frame by frame: a range longer than 24 frames splits into items of 24, each rendered on its own machine at once (at most 64 items a call); each item must finish within its wall (below), so at high samples or 4K send items of fewer frames (a 1080p frame at 256 samples took 39 s on an L4 and 295 s on 16 vCPU). Cycles only: EEVEE and Workbench are not offered; a call always renders Cycles, and a session of a file saved with EEVEE or Workbench needs engine CYCLES in each call. To compare looks (samples, cameras, lights), send them as one call with items or as calls started together, not one after another. To make a video, encode the frames with ffmpeg.run (the frames as inputs, an image sequence pattern such as frame_%04d.png). trace: true also writes out/trace.json, the object log (render.trace.v1) of what each frame draws: every rendering object's on-screen box through the scene camera (culled when behind it or out of view), type, base colour, text and world position, and the camera's position; it takes one output slot of its own and runs the render one-shot, never on a warm scene. measure.trace scores it against a golden scene's log. splats: a list of up to 16 of the call's inputs, each a Gaussian splat file (.ply in the 3D Gaussian splatting layout, as image.lift_to_splat writes, or .spz): each is imported as one point cloud named by its file name, in a Splats collection, before your script runs, so the script can place it beside meshes. Cycles draws splats with their own baked colour, so scene lights do not change them; a mesh in front hides them, they hide a mesh behind them, and the depth pass carries their depth (live 12-09 on an L4: 786,769 splats at 1080p and 64 samples, 1.0 s a frame). A call with splats renders one-shot, never on a warm scene. The loaded scene, or the loaded models, stay warm on their machine after a call: the next call of the same scene or models from the same workspace starts there, skipping the load, and a call's items (a long frame range is split into items) go through it one after another, so each machine the call uses loads it once. It stays warm 60 seconds after a call; where the call's limits take keep_warm_s it sets that time, 0 to 900, 0 for none (each call then loads it again), and the latest any call asked for wins. A warm one is released first when every machine is taken and a job waits for one. The result's warm field says what was loaded, reused and kept until when. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.render: its guidance names Blender

## Linked from

- [Approximate PS1-era rendering in Blender](../method/approximate-ps1-era-rendering-in-blender.md) (`method:approximate-ps1-era-rendering-in-blender`) uses this
- [Build bpy scenes headless and export glTF before rendering](../method/build-bpy-scenes-headless-and-export-gltf-before-rendering.md) (`method:build-bpy-scenes-headless-and-export-gltf-before-rendering`) uses this
- [Produce a Blender story video in cost-increasing stages with verified delivery](../method/staged-blender-story-video-with-verified-delivery.md) (`method:staged-blender-story-video-with-verified-delivery`) uses this
- [patch cloud Blender](../project/patch-cloud-blender.md) (`project:patch-cloud-blender`) alternative to this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-materials](../skill/render-box-materials.md) (`skill:render-box-materials`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-shot-cards](../skill/render-studio-shot-cards.md) (`skill:render-studio-shot-cards`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [BVB video-to-Blender benchmark](../verifier/bvb-video-to-blender-benchmark.md) (`verifier:bvb-video-to-blender-benchmark`) verifies this
