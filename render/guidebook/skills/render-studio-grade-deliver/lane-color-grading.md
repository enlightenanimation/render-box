# Lane toolkit: color grading: what Render Box does today, and what is not available yet

Grading here means everything between a rendered or generated frame and the delivered file: view transform, shot matching, the look, film texture, and the measurements that prove it. It serves every cell of the grid; the per-style settings are in the research notes.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `video.grade_match` | Learned match of a clip to a reference; writes a 33-point `grade.cube`, `graded.mp4`, `report.json`. Parameters: `reference`, `video`, `strength` 0 to 1. | One grade per shot from nine frames; colour only, no texture; no choice of method; no mask; cannot return only the LUT for a still; the skill warns to keep its LUT only when `mean_lab` lies between source and reference. |
| `sandbox.run` with `grade.py` (skill `render-studio-grade-deliver`) | Fits an ASC CDL per source group to a scene reference, bakes match plus look into a 33-point LUT, checks G01 to G05. | Lives in one skill, not an operation; the agent assembles FFmpeg lines by hand; no named looks. |
| `ffmpeg.run` | Allowlisted filters (colorspace, zscale, colormatrix, eq, hue, colorchannelmixer and others; not noise, checked 13 Dec). | `lut3d` is not on the allowlist, so LUTs go through `sandbox.run`; scopes are not returned as numbers. |
| `blender.render` compositor | AgX, Filmic, Standard and Khronos views; Glare, Lens Distortion, Kuwahara, Color Balance nodes; a scene's own compositor is kept. | Cycles only; the grade is baked into the frames, so it cannot be changed without re-rendering unless EXR is kept. |
| `image.edit` grade op | Brightness, contrast, saturation, sharpness on a still. | No LUT, no curves, no white balance. |
| `video.relight`, `video.upscale`, `video.interpolate` | Change light, size and frame rate with models. | Invent pixels; must be looked at frame by frame. |
| `media.probe`, `media.verify`, `video.frames`, `measure.visual` | Read colour tags, verify the file, sample frames, compare pictures. | No grade statistics in one call. |
| Library, kind `lut` | The kind exists. | It holds 0 LUTs. HDRIs: 1,015, all CC0. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **FFmpeg scopes as data (`measure.grade`)** (LGPL/GPL, already in the image / none): Black, white, median, saturation, hue, clipped share and legal-range counts per shot as JSON, plus scope pictures. Proposed as: New operation. Size: 0. Spec `measure-grade`.
- **Wider `video.grade_match` (python-color-transfer method, CDL fit, LUT-only output)** (MIT / none): A statistics method that cannot overshoot, masks, per-scene groups, stills. Proposed as: Wider operation. Size: 0. Spec `grade-match-wider`.
- **Film finish step (maths from ComfyUI-Darkroom, utility-dctls, filmgrainer)** (MIT, MIT, MIT / none): Halation ring model, tone-weighted grain sized to the frame, weave, each with one strength and seed. Proposed as: New operation or skill script. Size: 0. Spec `film-finish`.
- **Blender colour config and compositor nodes** (GPL inside Blender / none): Which view per style; a named finishing recipe. Proposed as: Skill. Size: 0. Spec `comp-blender-compositor-through-bpy`.

Found and licence-clear, with no spec written yet:

- **Spectral Film LUT, baked into a LUT shelf** (MIT / none; LUTs about 1 MB each): Named negative, print and slide stock LUTs from datasheet simulation, stored in the library. No spec yet.
- **lutgen-rs** (MIT / none; binary about 10 MB): Palette LUTs: any image onto a named palette; extract a LUT from a reference. No spec yet.
- In the image (graphics venv, for `sandbox.run`): `pillow-lut` (`load_cube_file`, `identity_table`, `rgb_color_enhance` build and apply `.cube` and Hald LUTs on stills). Earlier entry: **pillow-lut-tools** (MIT / none; small): Apply `.cube` and Hald LUTs to stills; build a LUT from seven grade numbers. No spec yet.
- **OpenColorIO and OpenColorIO-Config-ACES** (BSD-3 / none; config about 5 MB): Correct conversions between working spaces, ACES views, baking any transform to a LUT (`ociobakelut`). No spec yet.
- **colour (colour-science) and coloraide** (BSD-3, MIT / none; small): Delta E, chart maths, perceptual palette work for checks. No spec yet.
- **color-grading-skill (design)** (MIT / none; 0): Typed, validated grade operations with a re-probe after each. No spec yet.
- **G'MIC** (CeCILL (copyleft), separate program / none; about 30 MB): Named colour presets and painterly filters as a separate program. No spec yet.
- **cdl_convert, Tony McMapface, OpenCV photo modules, OpenImageIO oiiotool, FLIP** (MIT, Apache-2.0, Apache-2.0, Apache-2.0, BSD-3 / none; small): CDL files, a neutral display transform LUT, white balance and tone tools, EXR handling, a picture-difference metric. No spec yet.
- **spektrafilm** (GPL-3.0 code; profiles and baked LUTs CC BY-SA 4.0; small): The most praised film simulation. No spec yet.
- **darktable-cli, vkdt, libplacebo, ColorVideoVDP, Retrolab** (GPL separate program, BSD-2, LGPL, MIT, Apache-2.0; varies): Raw development with a film module, GPU grading graph, HDR tone mapping, perceptual video metric, a second finishing node set. No spec yet.
