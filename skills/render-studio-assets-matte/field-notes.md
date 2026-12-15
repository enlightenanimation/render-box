# Field notes for render-studio-assets-matte

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### calesthio/generative-media-skills vfx-compositing SKILL.md (MIT)

What it teaches that we lack: a decision rule for how a painted or generated background enters a shot, and what must match.

1. Before making any element, write a "shot physics note" of one paragraph: camera (move, focal-length feel, height, depth of field), light (key direction, softness, colour temperature, practicals), scale references, and artefacts to match (grain, compression, sharpness, lens distortion).
2. Take the least destructive strategy that passes review: a 2D overlay when perspective is simple (sky swap, sign); a 2.5D card or projection for stills, generated backgrounds and matte paintings that need camera drift; a 3D matchmove when the element must sit behind occluders or share parallax; depth-aware integration for fog and smoke; full replacement when the plate cannot be saved.
3. If an element holds as a still but swims in playback, the strategy under-solves motion, perspective or occlusion: move one level up.
4. Keep mattes separate: core (opaque body, must not breathe), edge (hair, blur, glass, soft), garbage, holdout, occlusion (plate objects in front of the insert).
5. Four things must match, in this order of what an audience sees: perspective and scale, contact and shadow, edge quality, colour temperature, motion jitter, grain and sharpness.

Where it sits: define the look (the note), judge and compare (the checks), add complexity (step up a strategy only when a check fails).
Mapping: `image.geometry` for horizon and focal length of a painting; `video.camera_solve` for the plate camera; `video.depth` and `image.segment` for layers and occlusion mattes; `image.inpaint` behind foreground layers; `matte.render` for the 2.5D result; `measure.visual` for the checks.
Does not transfer: Nuke and After Effects tool facts.

### blender/blender source, `rna_modifier.cc` and `rna_camera.cc` (GPL-2.0-or-later; names only, read 13 Dec 2026)

Settles the names for camera projection in Blender, which this skill cited from a manual page it could not fetch.

1. The modifier type is `UV_PROJECT` (struct `UVProjectModifier`). Properties: `uv_layer`, `projector_count` (from 1), `projectors[i].object` (the projecting camera), `aspect_x`, `aspect_y` (both at least 1), `scale_x`, `scale_y`.
2. Set `aspect_x` and `aspect_y` to the painting's pixel ratio, and give the projecting camera the focal length and sensor recovered from the painting: `lens`, `sensor_width`, `sensor_fit`, `shift_x`, `shift_y`.
3. Projection needs enough vertices to carry the UVs: subdivide the card or proxy geometry before the modifier, or the image bends between vertices.
4. The shot camera is a second camera: it may move only as far as the painted area and the inpainted layers behind it hold. Depth of field for the shot camera: `dof.use_dof`, `dof.focus_distance` or `dof.focus_object`, `dof.aperture_fstop`, `dof.aperture_blades`.

Where it sits: write source, render.
Mapping: `blender.render` and `matte.render`.

### marcofugaro/three-projected-material README (MIT)

Camera projection of a painting in three.js, for web and `web.capture` routes where Blender is not used.

1. `new ProjectedMaterial({ camera, texture, textureScale, textureOffset, cover })`: `camera` is the projector (perspective or orthographic); `cover: true` fills the projector frame like CSS cover, the default fits like contain.
2. Call `material.project(mesh)` once the mesh is placed: the projection is frozen at that moment, so the mesh can then move or the view camera can drift while the painting stays stuck to the geometry.
3. One projector per material; several paintings need several meshes or layers ordered by depth.

Where it sits: write source, render.
Mapping: `web.capture` with three.js (skill `render-box-threejs`); the same projector camera values as the Blender route (`lens`, sensor) keep both routes consistent.
Does not transfer: nothing licence-bound; the package was last pushed in July 2024, so pin the three.js version it supports.

```js
// from marcofugaro/three-projected-material (MIT)
const material = new ProjectedMaterial({ camera, texture, cover: true })
const card = new THREE.Mesh(geometry, material)
material.project(card)
```

### AustinZ21/cinematic-skills/skills/still-to-film/SKILL.md and its depth-shot template (MIT)

Tutorial with code: one still becomes a shot with real parallax, which is a matte painting's 2.5D route without Blender.

1. A still that is only zoomed reads as a slideshow. Give it depth: upscale the plate, estimate a depth map (near is bright), and render plate plus depth through a virtual camera with parallax and motion blur.
2. Look at the depth map before animating; wrong depth on thin or reflective things shows as tearing once the camera moves.
3. Put motion inside the frame with masks: a mask for flowing water, a mask for pulses along thin lines, a painted sway mask, and alpha sprites that fly through the same camera.
4. The camera move comes from the shot plan (one sealed move); the plate is prepared larger than the frame so the move has room.
5. Finish like a film after the parallax: grade, grain, sound.

Where it sits: write source (plate, depth, masks, one move), render, judge (depth map first, then playback).
Mapping: `video.upscale` or `image.edit` for the plate, `video.depth` for depth, `image.segment` for masks, `matte.render` or a `web.capture` composition for the camera; `image.inpaint` fills what the move reveals.
Does not transfer: its HyperFrames renderer file and model choices (Swin2SR, Depth Anything V2); our operations stand in.

### Blender v5.3.0 source, `scripts/startup/bl_operators/image_as_planes.py` (GPL-2.0-or-later; names only)

Tool guide for painted layers as cards, which `matte.render` builds from its scene file and a hand-written Blender script can also build.

1. Operators: `bpy.ops.image.import_as_mesh_planes` (files to planes) and `bpy.ops.image.convert_to_mesh_plane`.
2. Sizing: `size_mode` takes `ABSOLUTE`, `CAMERA`, `DPI` or `DPBU`; with `CAMERA`, `fill_mode` takes `FILL` or `FIT`, so a card fills or fits the active camera's view at its distance. `height` sets the absolute size.
3. Stacking layers: `offset`, `offset_axis`, `offset_amount` space several images along an axis; `align_axis` takes values such as `CAM` and `CAM_AX` to face the camera.
4. Material: `shader`, `emit_strength` (emission keeps a painting unlit by scene lights), `use_transparency`, `render_method`, `use_backface_culling`, `interpolation`, `extension`; `image_sequence` for animated layers.

Where it sits: look up, write source.
Mapping: `blender.render` with a script; `matte.render` takes the same idea as data (one projection camera with location, look_at, focal_mm, sensor_mm; layers as cards at depth_m).
