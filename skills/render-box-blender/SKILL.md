---
name: render-box-blender
description: Render Blender scenes on Render Box: preview at a few samples, then final frames, then frames to video. Use when a task needs a .blend file or a Blender Python script turned into images or an animation.
---

# Blender on Render Box

Read `render-box` first for the flow (`ops_list`, `call_start`, `call_wait`). This skill is what is different for Blender.

## Check that Blender is there

`ops_list` shows `blender.preview` and `blender.render`. If they are unavailable the reason says how to set Blender up:
in the Docker image run `/opt/render/blender.sh enable-blender` and restart the engine (Blender is fetched from the
Blender Foundation, never shipped in the image); without Docker, `render setup --only blender`. It is Blender 5.3 where
the Foundation publishes it; on Linux arm64 read the host's note.

## The scene

Name the scene as inputs: a `.blend` file (`params.blend` is its input name), a Python script (`params.script`) run on
Blender's factory startup scene (a cube, a camera and a light; clear them first if you want an empty scene), or both:
the script is applied to the `.blend`. Put textures and linked files beside the `.blend` as inputs under the same
relative paths.

## Preview, then final

1. `blender.preview {frame_start, frame_end, samples}`: Cycles on CPU at 1 to 16 samples, one PNG a frame, fast. Look
   at it, change the script, repeat.
2. `blender.render {frame_start, frame_end, samples, denoise, format, resolution_x, resolution_y, resolution_percentage}`:
   the final frames. `samples` 1 to 4096; `denoise: true` runs OpenImageDenoise; `format` is `PNG` or `OPEN_EXR`.
   About a minute a 1080p frame at 128 samples on one machine; the time grows with samples and pixels.

Only Cycles runs, on an NVIDIA L4 when one is free and on 16 vCPU otherwise. EEVEE and Workbench are not offered; a file saved with EEVEE needs the engine
set to Cycles by the script or by the call.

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
