---
name: render-box-vfx-shot-on-footage
description: Add something to filmed footage or take something out - a 3D object on a table, a muzzle flash and smoke, a removed microphone stand, a new sky, sparks, a set extension - with camera solve, mattes, matched light, levels and grain. Use it for "put this 3D product on the table in my video", "add a muzzle flash and smoke to this clip", "remove the microphone stand", "replace the sky and add a spaceship", "make sparks fly off the sword". Not for a flat picture pinned to a screen or sign, footage that only needs cuts and captions, a fully rendered scene or changing a person's face or lips.
---

# VFX shot on footage

Use it when the person gives a filmed plate and wants an effect in it. Send a flat picture pinned to a screen or sign to `render-box-screen-or-sign-replacement`, footage that only needs colour, captions or cuts to `render-box-social-short-with-captions`, a fully rendered scene to `render-box-short-film` or `render-box-simulation-study`, and changes to a person's face or lips to `render-box-identity` and `render-box-speech`. Read `render-box-real2sim` for matching a real room.

## What done looks like

- The same clip back at the plate's resolution, frame rate and length, with the effect in it; usually 3 to 10 seconds a shot. H.264 MP4 for review; an image sequence when it goes back into an edit.
- Extras a professional expects: the element alone with transparency, the matte, and a before-and-after wipe.
- Checks passed: the element does not slide (under half a pixel); black and white levels match per channel; grain matches; a contact shadow or reflection is present where the element touches; people in front stay in front; nothing changed outside the effect area.

## Define the look first

- **The effect in one sentence** and its kind: CG object, 2D elements, removal, set extension or stylised effect.
- **Plate facts** from `media.probe` and from sampled frames (`video.frames`): resolution, rate, length, whether the camera moves, whether it travels or only turns, shutter blur, focus, key light direction and colour, who or what crosses the effect area.
- **Can it be solved?** A camera that travels with fixed detail in view can. A locked camera needs no solve. A pan with no travel, heavy blur or nothing fixed cannot: plan a 2D track and say so.
- **Style:** Footage with VFX for invisible work; another style when the added element is deliberately drawn, toon or glitch.
- **Scale:** one known distance in the scene, since a solve has no real scale.
- **From the person:** the plate, the 3D model or logo to add, any reference for the effect, the delivery format.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Footage with VFX, sub-look CG object in a tracked shot: goal: A small robot stands on the desk in a handheld phone clip · look: robot stays fixed to the desk as the camera moves; Dark contact shadow under its feet; Shadow direction matches the lamp in the clip; Robot is as soft and grainy as the clip; Robot's darkest parts match the clip's darkest parts · fixed: what the person supplied (product, logo, footage, words, data) · checks: slide under 1 px against a desk feature; element black level within 2% of the plate's; plate similarity at least 0.99 away from the robot; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 40, 80 and 120 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-vfx-shot-on-footage`; the style file, here `docs/styles/footage-with-vfx.md`; `render-box-blender` (for `blender.preview`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with vfx shot on footage"}`; `docs_list {q: "what number passes for vfx shot on footage"}`; `docs_list {q: "what should I do first on vfx shot on footage"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/comp.py` · `src/shot.json` · `assets/plate.mp4` · `assets/robot.glb`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/comp.py", frame_start: 1, frame_end: 120, samples: 16}` as saved in the recipe; it writes frames over the plate. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 40, 80 and 120: `measure.visual` of the plate away from the element, expect same, min_ssim 0.99; slide under 1 px against a desk feature; element black level within 2 percent of the plate. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey ball stick test, check: the ball slides under 1 px · 2 robot with shadow catcher, check: the shadow falls on the desk in the plate direction · 3 fitted light (lookup), check: element black level within 2 percent · 4 occlusion by foreground (lookup), check: the foreground edge is clean on every frame · 5 blur, grain and sound (lookup), check: the element is as soft and as grainy as the plate. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for removing, adding or relighting something in a filmed shot with a hosted video edit. Not for an exact match to a solved camera or a measured insert: use the code route (track, solve, composite). Hosted route: video edit (object swap, relight, edit) on the source clip > check edges and occlusion > track and composite in code where it fails.

## Steps

1. **Ingest.** `media.probe` for facts; `video.frames` for 8 to 12 sampled stills. Decide the working colour space and write it down.
2. **Camera.** Moving camera: `video.camera_solve {video, count, hfov_deg, depth_m}` with `count` 100 to 120 frames, `hfov_deg` as a first guess and `depth_m` from the known distance. Read `out/metrics.json`: at least 90 percent of frames solved and a reprojection error under 1.5 pixels. If the solve is refused as unreliable, switch to a 2D track; do not force it. Locked camera: skip the solve and match perspective with focal length and height, or estimate depth with `image.geometry`. Locked-off camera or a single still plate: `image.calibrate {image}` reads roll, pitch and focal length from one frame with no marked lines (give `focal_px` when the lens and sensor are known: on a level, wide view the focal length alone can be 20 % off); build the CG camera from `out/calibration.json` and check that its horizon lies on the red line of `out/horizon.png` within 2 px. Undistort a wide-angle plate first: it assumes no lens distortion.
3. **Scene stand-in.** From the solve's point cloud place a ground plane and boxes for whatever the element touches, hides behind or reflects in. `real2sim.reconstruct` and `measure.xray` help when a room must be matched closely. Check that a test object sticks at the near, middle and far distance; a low error alone proves nothing where no points were tracked.
4. **Mattes.** `video.segment {video, prompts, frame}` for every person or object that crosses in front, prompted on a clear frame. Grow or soften as needed. For hair, fur or motion-blurred edges, `video.matte_refine {video, matte}` turns that hard matte into a soft one on every frame (weights on demand; unmeasured until a real run).
5. **Light.** A library HDRI close to the place, rotated to the plate's shadow direction, plus one key light. `real2sim.fit_light` sets light powers from a frame.
6. **Make the element.**
   - *CG object:* `blender.preview` on three frames, then `blender.render`. `passes: true` writes depth and object-ID files; shadow and reflection layers are a shadow-catcher render or extra view layers saved by the scene's own compositor, set up in the script.
   - *Destruction:* a wall, prop or vehicle breaking on the plate is the CG object fractured and baked in the same script: name `extensions: ["h_style_rbd_nodes"]` on the call, `hrbd.setup` on the stand-in's closed mesh, `hrbd.bake`, then render it over the solved camera with its shadow layer. Fracture the stand-in that matches the real object's place in the solve, so the first pieces start where the plate shows it.
   - *2D elements:* clips on black from a smoke bake in Blender or from `glsl.render`.
   - *Removal:* a clean plate from a median over time on stabilised frames, with `video.inpaint` (the mask clip from `video.segment`) where the background is never seen; read its `flicker` and watch the result in motion.
   - *Sky or set extension:* segment the area and place the new background as a card at distance in the solved scene so it moves with the camera.
7. **Composite** in linear light, in this order: plate; shadows multiplied; reflections added; element over; foreground mattes restoring the plate on top; light wrap; edge softening; defocus; motion blur; lens bend, fringing and vignette on the element; grain; one view transform at the end. Today this is a script in `sandbox.run` or a Blender compositor scene built by the script; `ffmpeg.run` handles simple adds.
8. **Interactive light.** A bright element brightens nearby surfaces on the same frames: `video.relight`, or feathered brightened areas.
9. **Look.** Frames at the start, the effect's peak and the end, and a 200 percent crop of the element's edge, each beside the plate.
10. **Measure and deliver.** `measure.visual` plate against result (change only where intended), `media.transcode` to the plate's format, `media.verify`.

When a result is weak, branch the solve settings when the element slides, the light when it looks pasted, the matte when edges crawl, and the element itself last.

A worked source-only world for the smallest version is in `examples/common/grid/vfx-shot-on-footage/` (written from reading, not run).

## Add complexity in this order

1. The element placed and tracked, flat-shaded, over the plate. Does it stick?
2. Scale and perspective.
3. Contact shadow.
4. Light direction and colour.
5. Black and white levels, measured per channel in the plate.
6. Foreground mattes.
7. Reflections and interactive light.
8. Lens layer: defocus, motion blur, bend, fringing, vignette, each at or below what the plate has.
9. Grain.
10. Sound and grade.

Stop as soon as the brief is met; a wide social shot rarely needs steps 7 and 8 in full.

## Sub-kinds

- **Product or object placement:** the full path above; the most common commercial request.
- **Muzzle flash, fire, sparks, smoke:** no solve on a locked or gently moving shot; 2D elements on a point track, interactive light, haze behind the foreground mattes.
- **Object or rig removal:** the clean-plate method; works on locked or panning shots and distant backgrounds, fails with close parallax and moving water or leaves.
- **Sky replacement:** a luminance or segmentation matte of the sky, the new sky tracked by camera rotation only, the edge blended, the foreground graded towards the new sky (`video.grade_match`).
- **Set extension:** a painted (`matte.render`) or rendered background card placed in the solved scene.
- **Creature or character on a plate:** as object placement, plus animation; needs strong contact and usually foreground mattes.
- **Stylised effect:** drawn energy lines, glitches or toon effects tracked to a hand or object; realism rules relax, tracking does not.
- **Splat or scan as the plate:** the footage becomes a splat scene (`splat.train`) and is filmed again with a new camera.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Scribble outlines and doodles over footage are a staple of social edits. | No general point-track op; pose tracks cover people only. |
| Motion graphics (`motion-graphics`) | core | 3D-tracked titles and data graphics that sit on floors and walls. | occlusion mattes need a soft matting operation |
| Footage with VFX (`footage-with-vfx`) | core | The home cell: invisible objects, elements, removals and extensions. | No compositing recipe, no planar or point track op, no soft matting, no element footage in the library. |
| Stylized 3D (`stylized-3d`) | works | A cartoon 3D creature in a real room; contact shadow still obeys the plate. | Compositing recipe missing. |
| Toon and cel (`toon-and-cel`) | works | Drawn characters or effects in live action; flat colour is kept, tracking is not relaxed. | No 2D point-track op. |
| Anime (`anime`) | works | Energy bursts, speed lines and impact frames over real action. | No point-track op; no effect clips in the library. |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Set extension and sky replacement: the painting must move with the camera. | Sky and edge mattes need matting; segment masks are hard-edged. |
| Flat vector (`flat-vector`) | works | Labels, arrows and shapes pinned to moving things. | Checked 13 Dec: `web.capture` writes H.264 MP4 only, so no alpha. Workaround today: capture the graphic and a white-on-black matte page as two calls and join them with `ffmpeg.run` alphamerge. Still missing: a track op. |
| Kinetic typography (`kinetic-typography`) | works | Words standing in the street behind the walking subject. | Soft mattes. |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Glass must refract the real background, so project the plate behind it. | Refraction needs the plate projected onto stand-in geometry; no recipe. |
| Shader and generative (`shader-and-generative`) | works | Auras, trails and distortions generated from the subject's matte and depth. | Optical flow to make effects follow motion. |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Glitch bursts and datamosh on real footage, timed to cuts. | Datamosh needs stream editing or flow. |
| Analog film and archive (`analog-film-and-archive`) | works | Inserting things into old footage: match weave, grain and softness. | Grain and gate-weave measured from archive footage; no op. |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | Re-film the plate with an impossible camera, then add elements. | Splats give no surface for shadows; proxy mesh from points is manual. |
| Photoreal 3D (`photoreal-3d`) | rare | Only when a rendered shot must intercut with filmed ones; the plate is absent. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | A deliberate mismatch joke: a blocky object in real footage. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | Miniature-faking of real footage by depth blur; small demand. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Little demand. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Collage scraps stuck onto footage; mostly a social style. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Little demand as VFX. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | A puppet character standing in a real shot. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Art-film use; small demand. | nothing |
| Pixel art (`pixel-art`) | rare | Game-style overlays on real footage. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | A look filter, not a VFX shot. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Little demand. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Selective colour is the one VFX-like task here. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Camcorder framing only. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Match lens and black level first. | matching plate grain and light is by eye |

## Sound

Production sound cleaned, added elements worldised to the location, original ambience kept under; match the source clip's loudness, do not normalise.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Solve | `video.camera_solve` metrics | at least 90 percent of frames, error under 1.5 px |
| Slide | test object at three distances | under half a pixel |
| Change only where intended | `measure.visual` plate against result | outside the effect area: same |
| Levels | per-channel black and white measured in the plate | element scaled to match in linear light |
| Delivery file | `media.verify` | the plate's size, rate and length |

In `ffmpeg.run`, the `perspective` and `boxblur` filters are not offered: warp in `sandbox.run` with OpenCV and blur with `gblur`.

Three narrow operations cover what `ffmpeg.run` refuses. `video.stabilize {video}` steadies hand-held shake by shifting each frame onto a smoothed path (LGPL filters only, vid.stab stays out; it does not turn a frame); judge it with `measure.motion`. `video.alpha {video, matte}` writes an overlay that keeps its alpha (VP9 WebM for pages, ProRes 4444 `mov` for editors). `video.gif {video}` makes a palette and uses it in one call, or takes a staged `palette` so several GIFs share colours.

**A camera from known points.** When a plate shows something of known size (a box, tracking marks, floor tiles) and the solve slides or the shot is one frame, mark four or more of its corners in pixels and give their places in metres to `image.camera_pose {points: "marks.json"}` (PoseLib). Read `out/pose.json`: `error_px.median` under 1 px means the marks and the lens agree; `outliers` names a mark that was clicked wrong. Use the plate's real focal length in pixels (focal mm x width px / sensor mm): a wrong focal length shows as a median error that no mark fixes. Four points on one plane solve, but a spread in depth holds better. Put `centre` and `rotation` on the 3D camera (convert +z forward, y down to Blender's -z forward, y up) and compare a `blender.render` frame against the plate.

## Pinning drawn things to footage

`video.point_track` follows 1 to 64 chosen points through cut frames and writes `tracks.json`; drive drawn lines, scribbles, labels or a toon element from it, held on twos for a drawn feel. Pick textured points; a lost point is null from `lost_at`. For per-pixel motion (retiming, motion blur, a paint or datamosh pass held to moving footage), `video.flow_raft` gives SEA-RAFT's learned dense flow in `flow.npz`, sharp at edges and through fast motion; `video.point_track` with `dense` is the cheap quick look. Read only pixels whose `agrees` is 1. On a surface that bends (cloth, paper, skin, a flag), lay the points as a grid and pass `mesh [columns, rows]`: a point that is hidden, blurred or slips onto a look-alike is placed by its grid neighbours' step, so a pinned graphic follows the fold instead of tearing; `placed_by_mesh` names the frames it was placed, not seen. To pin a still plate or a clean frame onto a shot frame, `image.match {image_a, image_b, model: "homography"}` pairs the points two pictures share (DISK keypoints matched by LightGlue) and writes `out/matches.json` with the fitted homography and `out/matches.png`.

## Not available yet
- A planar track and corner pin as an operation, and point tracks on bending surfaces.
- Soft mattes with hair from segment masks; lens and horizon from one frame; a light probe from one frame.
- Real lens profiles; multi-layer EXR tools outside Blender.
- A library pack of fire, smoke, dust and flash clips.

Procedure in the world tree: `procedure.md` beside this page.
## A solver's mesh sequence (blender.render, extensions ["sequence_loader"])
When another program wrote the simulation (one `.obj`, `.ply`, `.vtk`, `.vtu` or `.bgeo` file a frame), upload the files under one folder and render them with the `sequence_loader` extension instead of rebuilding the motion: set `scene.BSEQ.use_relative = False`, `use_pattern = True`, `path` to the folder's absolute path and `pattern` to the file pattern (`frame_####.obj`), then call `bpy.ops.sequence.load()`. The extension swaps the mesh at every frame change, so give it a material and lights as any object. Check: the frame count of the film equals the file count, and the object's bounds at the first and last frame equal those of the first and last file. Pitfalls: a relative path cancels the load in an unsaved scene; a gap in the numbering repeats the previous mesh. For a liquid Blender bakes itself, use `liquid` instead.
