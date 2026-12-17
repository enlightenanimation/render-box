---
name: render-box-blender
description: "Render Blender scenes on Render Box: preview at a few samples, then final frames, then frames to video. Use when a task needs a .blend file or a Blender Python script turned into images or an animation."
---

# Blender on Render Box

Read `render-box` first for the flow (`ops_list`, `call_start`, `call_wait`). This skill is what is different for Blender.

## Check that Blender is there

`ops_list` shows `blender.preview` and `blender.render`. If they are unavailable the reason says how to set Blender up: in the Docker image run `/opt/render/blender.sh enable-blender` and restart the engine (Blender is fetched from the Blender Foundation, never shipped in the image); without Docker, `render setup --only blender`. It is Blender 5.3 where the Foundation publishes it; on Linux arm64 read the host's note.

## The scene

Name the scene as inputs: a `.blend` file (`params.blend` is its input name), a Python script (`params.script`) run on Blender's factory startup scene (a cube, a camera and a light; clear them first if you want an empty scene), or both: the script is applied to the `.blend`. Put textures and linked files beside the `.blend` as inputs under the same relative paths.

## Preview, then final

1. `blender.preview {frame_start, frame_end, samples, engine}`: Cycles at 1 to 16 samples, one PNG a frame, fast. Look
   at it, change the script, repeat.
2. `blender.render {frame_start, frame_end, samples, engine, denoise, format, resolution_x, resolution_y, resolution_percentage}`:
   the final frames. `samples` 1 to 4096; `denoise: true` runs OpenImageDenoise; `format` is `PNG` or `OPEN_EXR` (finish linear EXR frames with `image.tonemap`). image.tonemap applies the Tony McMapface LUT (tony-mc-mapface) in NumPy.
   About a minute a 1080p frame at 128 samples on one machine; the time grows with samples and pixels.

## Choose the engine

`engine` on `blender.preview` and `blender.render` is `CYCLES` (the default) or `BLENDER_EEVEE`. Leave it out and Cycles runs, on an NVIDIA L4 when one is free and on 16 vCPU otherwise. A file saved with EEVEE still renders in Cycles, not EEVEE, unless the call says `engine: "BLENDER_EEVEE"`.

- EEVEE renders on a GPU machine only. The call waits for one and never takes a CPU machine; an engine that offers no
  GPU machine refuses the call at once with `BLENDER_ENGINE_NEEDS_GPU`, before anything starts.
- A GPU machine whose EEVEE cannot start fails the call with `EEVEE_UNAVAILABLE`: a Cycles frame never stands in.
  The receipt's `params.engine` says which engine drew the frames.
- With EEVEE, `samples` is its render samples (TAA), and `denoise`, `passes` and `splats` are refused by name: they
  are Cycles' own. EEVEE has not been run on the hosted machines yet (not yet verified), so try one `blender.preview`
  frame with `engine: "BLENDER_EEVEE"` before a long range.
- In a session (`session_call`), `engine` is a scene setting like any other; on a session machine with no GPU,
  EEVEE is refused by name and the session goes on. For EEVEE use a one-shot call, which waits for a GPU machine.
- Workbench is not offered on any machine, GPU or not.

What each engine is for, in Blender 5.3:

| You want | Engine |
| --- | --- |
| Physically traced light, caustics, volumes, render passes, denoise, splats | Cycles |
| Shader to RGB (cel shading from a lit BSDF), fast stylised frames | EEVEE on a GPU machine: Cycles ignores Shader to RGB |
| Light Path node tricks (camera-ray-only colour, per-bounce switches) | Cycles; EEVEE on a GPU machine answers only part of Light Path |
| Freestyle lines | Either: Cycles, or EEVEE on a GPU machine |

EEVEE in 5.3 is the rewritten one (GPU only): there is no Bloom setting (use a Glare node in the compositor), ray tracing is `scene.eevee.use_raytracing`, and shadow and light settings live on each light and object, not on the scene.

## Extensions your script may call

`extensions` on `blender.preview` and `blender.render` is a list of at most 8 ids from the image's pinned set. Each is enabled before your script runs, so the script calls its operators through `bpy.ops` with no install step. A script cannot install an extension itself: the machines have no route to the extensions site.

The ids: `stepped_animation`, `stop_motion_style_animator`, `antlandscape`, `archimesh`, `cycles_tooner`,
`freestyle_svg_exporter`, `mat_baker`, `vecbake`, `crosshatch`, `curiomesh`, `blender_magicavoxel`, `easy_clouds`, `vrm`, `smear`, `h_style_rbd_nodes`, `sequence_loader`. `extensions.md` beside this file gives what each adds and the operators to call.

- Not yet verified: no call has run any of them on a hosted machine, and no image carries the set until the next
  one is made. Until then, and for an extension that does not register, the call fails
  `BLENDER_EXTENSION_UNAVAILABLE`. An id outside the set is refused at once.
- A call with `extensions` renders one-shot. A session does not take `extensions`.

## Looks: cel, outline, retro, boil

`looks.py` holds the helpers below. It runs inside Blender, so it ships in render-box-blender; `looks.md` links it.
Send it as an input next to your script, put the script's folder on `sys.path` and `import looks`; pass each helper
the same engine the call names.

| Helper | What it builds | Engine |
| --- | --- | --- |
| `looks.cel_material(name, light, shadow, engine=...)` | Two flat tones split by a constant ramp | Cycles: normal against a fixed direction into an emission; exact colours, no cast shadows. EEVEE on a GPU machine: Diffuse into Shader to RGB, so lights and cast shadows move the tone line. Shader to RGB does nothing in Cycles |
| `looks.cel_scene(scene, engine=...)` | Standard view transform; Cycles bounces 0, or EEVEE ray tracing off with shadows on | Both; pass the call's engine |
| `looks.hull_outline(obj, thickness, colour, engine=...)` | A Solidify shell with flipped normals in a line material | Cycles: the Backfacing output mixes a Transparent BSDF over the line. EEVEE on a GPU machine: the material's `use_backface_culling` |
| `looks.retro_snap(obj, step=0.02)` | Geometry Nodes, last in the stack: vertices snap to a grid in the camera's space, the PS1 wobble | Both the same |
| `looks.line_boil(obj, strength, hold=2, tracings=3)` | A Displace modifier whose noise jumps every `hold` frames through `tracings` places | Both the same; one-shot calls only, not a session |
| `looks.face_shadow_material(name, shadow_map, light, shadow)`, `looks.drive_face_shadow(controls, head, light)`, `looks.face_shadow_step`; `looks.project_painting(camera, painting, objects)` | An anime face lit by image.shadow_threshold's map, stepped from head and light each frame; camera projection of a matte painting | Both; one-shot calls only |
| `looks.boil_tracing(frame, hold, tracings)` | Which tracing a frame shows, for a boil of your own | No engine |

Not yet verified: the names in `looks.py` were checked against the Blender 5.3 source, but no helper has been
rendered. Preview one frame first. `looks.md` tables `looks.affine_uv`, `looks.affine_vector`, `looks.paper_material`, `looks.clay_material`, `looks.dispersion_glass`, `looks.caustics`.

`looks.md` beside this file has a worked example and the routes the helpers do not cover: lit toon with the Toon
BSDF, Freestyle lines, Light Path tricks, the PS1 frame, holds on twos, and bloom in EEVEE on a GPU machine.

## Recipes

`recipes.md` beside this file, with `recipes.py`, covers a turnaround (`recipes.turnaround`), sprite frames at a fixed
scale (`recipes.sprite_camera`), cloth with Blender's own solver (`recipes.bake_cloth`: it bakes in the script, since a
split range runs the script on every machine), a liquid surface from particle positions (`recipes.points_mesh`) and
particles as voxel cubes. None has been rendered yet (not yet verified).

## Scripts that survive background mode

Read `scripts.md` beside this file before writing a scene script: data over operators, nodes found by type, evaluated
meshes cleared, a result JSON beside the frames, and an audit (bounds, overlap, framing, colour space) before a long
render.

## Characters, cloth and hard surface

`model.bake` bakes a high model onto a low one (or a QuadriFlow retopology of it) as normal, AO and colour maps, refusing a bake that misses UV area or faces inward (not yet verified). `generated.md`: `procgen.room`, `procgen.terrain`, `procgen.blocks`, `blender.lineart_svg`, `liquid.surface`, and the smoke, loop and footage recipes. `characters.md`: `rig.spring`, `rig.auto`, `rig.build`, `face.shapes_from_template`, `face.visemes`, `cloth.drape`, `model.sprite_sheet`, `kit.isometric`, `nodes.build` (each not yet verified). `hardsurface.md`: bevels, booleans, panel lines.

## Send the whole range as one call

A range longer than 24 frames is split into items of 24 frames, each on its own machine at once. Never send one call
per frame. Each item must finish inside its time limit, so at high samples or 4K send items of fewer frames. To compare
looks (samples, cameras, lights), send them as `items` of one call, not one after another.

## Liquid

Build the liquid in your script with Blender's own Fluid modifier (Mantaflow): a cube as `DOMAIN` with
`domain_type = "LIQUID"` and a `resolution_max`, the water as `FLOW` with `flow_type = "LIQUID"` and
`flow_behavior = "GEOMETRY"`, obstacles as `EFFECTOR`. Then call `blender.render` with `liquid: true`. Before any frame
renders the engine bakes every liquid domain from its first cache frame to `frame_end` (particle radius 0.65 at Blender's default
timesteps, which keeps Mantaflow from growing the water) and checks it: the volume stays within 10 % of the first frame's and nothing
leaves the domain, or the call stops (`LIQUID_VOLUME_DRIFT`, `LIQUID_ESCAPED`). `out/liquid.json` holds each frame's
volume. Pouring flows (`INFLOW`, `OUTFLOW`) are refused. Each item of a split range bakes from the start again, so the
bake time grows with the item's last frame: about 1 s a frame at resolution 64, 2.6 s at 96, 7 s at 128. Keep the
settled water several cells deep; a thin sheet over a wide floor gains volume and stops the call.

## Frames to video

Outputs are `out/frame_NNNN.png`. Make a video with `ffmpeg.run`, the frames as inputs and an image-sequence pattern:
`{"args": ["-framerate", "24", "-i", "frame_%04d.png", "-c:v", "libsvtav1", "-pix_fmt", "yuv420p", "out/shot.mp4"]}`.
That file is AV1 on every host, because `ffmpeg.run` has no x264. For H.264 run `media.transcode {input, container: "mp4",
video: "h264"}` on it: the hosted Render Box has x264; the open image has H.264 only after its operator ran
`enable-openh264`, and then at `video_bitrate_k`, not CRF.

## Many edits on one scene

To change a scene by small steps (move a light, try a camera), open a session on a world and send each change as a
session call: the scene stays loaded. See `render-box-worlds`.

## Check a scene before rendering it

`blender.check {blend}` reports a file's facts (objects, materials, missing textures, unapplied scale, flipped normals,
bounds, cameras, lights) as named checks in `out/metrics.json`; a missing texture, a missing library, no active camera
or a non-finite bound is a blocker. Every session call returns the same facts for the live scene in its
`run_record.metrics.facts`: read them there instead of rendering to look.

## Smoke and fire (blender.render, `smoke: true`)

For smoke, fire or an explosion in a Blender shot, build a Fluid `DOMAIN` of type `GAS` and `FLOW` objects of type
`SMOKE`, `FIRE` or `BOTH`, and call `blender.render` with `smoke: true`: the image bakes every gas domain before the
frames and checks it from its cache. Shade the domain with a Principled Volume reading the `density`, `flame` and
`temperature` attributes. Check: `out/smoke.json` shows smoke in every frame after the first, no flame on the
domain's wall (`FIRE_AT_WALL` otherwise) and a rising height (a warning when it does not rise). Pitfalls: a domain
closed on top traps the plume and the fire flattens against the wall: open its top border or turn adaptive domain on;
resolution 32 is a preview, 64 to 128 a shot, and the bake time grows with it; the bake reruns on every call, so
render the frames of one bake in one call.
