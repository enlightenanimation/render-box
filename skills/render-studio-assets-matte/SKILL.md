---
name: render-studio-assets-matte
description: Build the film's 3D assets (props, machines, characters, rigs, face shapes) as named-part Blender scenes exported to GLB, and its matte paintings as projected depth layers matched to the previs camera, each proved by measured checks before any shot uses them. Load it after previs passes and before lighting, whenever a shot needs a new asset or a painted background.
---

# Assets and matte paintings

**Stage 10, id `assets-matte`.** From `render-studio-previs` (camera and depth); hands to `render-studio-lighting`. More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides), [`lane-matte-painting.md`](lane-matte-painting.md) (matte painting today and not available yet; a painted or watercolour finish; a painting's camera by `image.perspective`).

Two artefacts, two gates. An **asset** is a scene of named parts with its rig and shapes, exported to GLB and
re-imported to prove the export. A **matte** is a painted plate split into depth layers and projected onto planes
from the previs camera, so a moving camera sees parallax instead of a flat picture. Read `render-box-blender` for
the calls, `render-studio-previs` for `camera.json`. The `matte.render` op projects painted cards from one camera with figures standing on the ground, and scores horizon, vanishing points, figure scale against camera height, feet and seams.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame, asset preview or plate. Picture and sound carry the story. A sign or screen inside a plate is allowed only
as a lit, in-perspective prop listed in `props.json`.

**The studio kit** (`sheets <kind>`, `picture`, `not-slide`; `docs/agents.md#the-studio-kit`) is sent as inputs
(`kit.kit_inputs()`) to `sandbox.run {runtime: "python", entry: "studio_main.py", argv: [<command>, "spec.json"]}`.
Every `asset.*` and `matte.*` id resolves to the shipped
[asset_checks.py](asset_checks.py) (numpy only), deciding from your Blender dump's numbers. Files importing `bpy` are
GPL-3.0-or-later and never live in this repository (ours are in render-box-blender), so your builder and dump scripts
stay in the world.

## Inputs

- `look/characters/<char>/{front,three_quarter,profile,back}.png`, `look/locations/<loc>/`, `look/colour_script.json`.
- `props.json` and character heights from the bible; `shots/<id>.json` for which shots use what.
- Previs: `previs/previs.blend`, `previs/camera/<shot>.json`, `previs/depth/<shot>_f<frame>.png`.

## Artefacts

| File | What |
|---|---|
| `assets/<id>/parts.json` | Parts breakdown ([template](parts.template.json)): names, parents, dims, closed flag, joints, bones, shapes, provenance |
| `assets/<id>/build_<id>.py`, `<id>.blend`, `<id>.glb` | Deterministic builder, saved scene, export |
| `assets/<id>/views.png`, `sweep.png` | Four views beside the turnaround; every joint at 0, 0.25, 0.5, 0.75, 1 and every shape at 1.0 |
| `assets/<id>/report.json` | Envelope from `asset_checks.py` (`asset` mode), plus `gltf_validate.txt` |
| `matte/<id>/brief.json` | Plate brief ([template](plate_brief.template.json)): camera, horizon, vanishing points, layers, overlap |
| `matte/<id>/plate.png`, `layers/<n>_<name>.png` | Plate at 2x delivery (3840x2160), RGBA layers painted past their edges |
| `matte/<id>/matte.blend`, `report.json` | Projection scene; envelope from `asset_checks.py` (`matte` mode) |
| `assets2d/<char>/parts/*.png`, `mouth/{A..H,X}.png`, `rig.json` | 2D route: layered cut-outs, 9 mouth sprites, rig |

## Asset loop

1. **Break it down.** From the turnaround, write `parts.json`: every part `<asset>_<part>`, its parent, its size in metres,
   whether it is closed. Moving parts get a joint: one custom property from 0 to 1 on the root, driving the rotation
   with limits, so animation keys one number. Hinges are coaxial barrels around the pivot, so leaves cannot cut
   into the frame at any angle.
2. **Build one part at a time** in `build_<id>.py`: bevel hard edges, lathe round parts, apply scale before export
   (a mirrored part with negative scale turns its normals inside out). Characters start from a CC0 base (Quaternius
   characters and animations, downloaded outside the image with the licence recorded in `provenance`). MakeHuman's
   MPFB2 is a GPL add-on: run it outside the image and import only its CC0 export. Rig humanoids with Rigify,
   which ships with Blender; keep deform bones `DEF-` and list them under `bones`.
3. **Face shapes** for any face seen closer than a medium shot: shape keys named with the ARKit subset you model
   (`jawOpen`, `mouthClose`, `mouthFunnel`, `mouthPucker`, `mouthSmileLeft`, `mouthSmileRight`, `eyeBlinkLeft`,
   `eyeBlinkRight`, `browInnerUp`), each 0 to 1. A non-human face uses about 10 big flat keys (eye openness, eye
   squash, eye smile, brow tilt and raise, mouth width, openness, round) on a real 3D housing, never a flat screen to
   camera. Declare any key that overshoots (a jaw at 1.1) under `overshoot`.
4. **Check.** `sandbox.run {runtime: bash, entry: run_asset_checks.sh, argv: ["asset", "<id>"]}` with inputs
   [run_asset_checks.sh](run_asset_checks.sh), `<id>.blend`, `parts.json`, `dump_asset.py` and `asset_checks.py`.
   Your dump writes `out/asset_dump.json` (format in `asset_checks.py`'s docstring): signed volume and open edges from
   `bmesh` (`calc_volume(signed=True)`, `edge.is_manifold`) per part in world space; overlaps from
   `BVHTree.FromBMesh(...).overlap()` at each sweep step; then `bpy.ops.export_scene.gltf`,
   `bpy.ops.wm.read_factory_settings(use_empty=True)`, `bpy.ops.import_scene.gltf` and the re-imported names,
   triangles, sizes and bones. Read `out/report.json` (glTF Transform is in the light set; without it
   `asset.gltf_validate` is `not_measured`, a fail).
5. **Look.** Render the four views and the sweep: `blender.preview {blend: <id>.blend, frame_start: 1, frame_end: 4,
   samples: 16}` with one camera per frame on a 0.18 grey world, then the kit's
   `sheets side-by-side spec.json` (views beside the turnaround) and `sheets contact spec.json` (sweep).
6. **Fix the one part that fails**, rebuild, recheck. Never patch the GLB by hand.

## 2D route assets

For a `2D` card, build cut-outs, not meshes, for `render-studio-animation`'s 2D variant: cut each part from the
look-development art with `image.remove_background` (one figure, `out/cutout.png`) or `image.segment` by labels
(`out/object_NN.png` per part); at least 3 depth planes (background, middle, foreground) painted past their edges; 9
mouth sprites A to H and X; `rig.json` with parts tree, pivots, z order and sprite swaps, driven by a HyperFrames page
or ThorVG (no Spine, no Grease Pencil). Gate: the voters' turnaround criteria plus `not-slide` on a posed frame.

## Matte loop

1. **Brief from the camera.** Choose the projection frame (the shot's widest view) and write `brief.json`: horizon
   row and the vanishing points of world X and Y projected through `camera.json` at that frame (never read off a
   picture), layer depths from the previs depth (`dump.json` metres), and each layer's overlap from the tear formula.
2. **Tear formula, before painting.** Gap in pixels = `f_px x B x (1/Z_near - 1/Z_far)`, with
   `f_px = width / (2 tan(HFOV/2))` and `B` the camera's largest travel from the projection point. Paint each layer at
   least that many pixels past its edge. Pans and tilts about the lens add no gap.
3. **Paint or generate the plate** at 3840x2160 from the previs clay frame, with the kit's `sheets guides spec.json`
   overlay (horizon and vanishing lines from `camera.json`) as the guide. Image models are outside the image (the
   generation gateway, not an engine operation); the prompt names the lens, the shot's light kit and three
   depth layers, and avoids the words the not-slide prompt lint bans (slide, card, title, label, caption, panel,
   layout, UI, infographic, poster, grid).
4. **Split into layers.** Depth Anything V2 Small (light set, `/opt/tools/ml`, from a bash entry) gives
   relative depth: confirm direction on a known near object, smooth it, cut 4 to 7 layers at the brief's depths, and
   extend each RGBA layer past its edge by its overlap. Base, Large and Giant are non-commercial: never use them.
5. **Project.** One plane per layer at its depth, sized to fill the projection camera's frustum, UVs from a UV
   Project modifier aimed through the projection camera, an emission shader at strength 1 (paint is already lit).
   The sky is a plane 1 km out with 0.5 to 1 degree of drift.
6. **Check.** `sandbox.run {runtime: bash, entry: run_asset_checks.sh, argv: ["matte", "<id>"]}` with `matte.blend`,
   `brief.json`, `camera.json`, `dump_matte.py` and `asset_checks.py`. Your dump (run as
   `/opt/render/blender/blender -b matte.blend …`) writes the projection camera and, per frame of the move, the camera
   location, lens, the holes left by `scene.ray_cast` on a 320x180 grid and each layer's distance. The script projects
   horizon and vanishing points through both the previs camera and the projection camera against the brief, and
   computes travel `B`, tear gaps and stretch ((projection distance / shot distance) x (shot lens / projection lens)).
   The plate's own painted perspective is not measured: the voters judge it on the `sheets guides` overlay. Render
   the move at 8 samples with `blender.preview`, then the kit's `picture` with `seams` (`{lines, image | frame}`).
7. **Fix by geometry, not paint first:** shorten the move, turn a truck into a pan, add overlap, or split a layer.

## The gates

**Asset gate** (all blockers): `asset.names` (objects and parents equal `parts.json`), `asset.signed_volume` (> 0
on closed parts), `asset.manifold` (0 open edges on closed parts), `asset.dims` (within 2%), `asset.tris` (within
budget), `asset.bones`, `asset.shapes`, `asset.joint_sweep` (no overlap outside `contacts` at 0, 0.25, 0.5, 0.75, 1),
`asset.glb_reimport` (same names and triangles, sizes within 1 mm, no bone lost), `asset.gltf_validate` (exit 0, no
error line). Then 3 voters from 3 model families see `views.png` and `sweep.png`: same object as the turnaround
(silhouette, proportion, colour); readable at thumbnail size; each shape and joint pose reads as its name. Pass is 2
of 3 with every criterion at 4 or more.

**Matte gate** (all blockers): `matte.horizon` (both cameras within 2 px of the brief), `matte.vanishing` (within 1%
of width), `matte.tear_gap` (gap at most the layer's overlap, or 4 px with none), `matte.holes` (0 uncovered samples
on every frame of the move), `matte.stretch` (at most 2.5x), the kit's `seam:<id>` rows, and `not-slide spec.json` on the
rendered frames. Voters see the guides sheet over the plate and the move's first and most-travelled frame: perspective
agrees with the guide lines; light direction agrees with the brief's key; no visible tear or smear. Pass 2 of 3.

On fail the driver retries twice with the fix note, then bounces to previs when the camera itself makes the matte
impossible (a truck too long for any overlap), or to look development when the turnaround is ambiguous.

## Rules

- **Export proves the asset.** A scene that only works in its own `.blend` is not an asset; the re-import is the test.
- **Named parts, always.** One merged mesh makes every fix a rebuild and hides which part failed.
- **Licence before import.** Bought-in or downloaded material is CC0 or ours, in `provenance`; no SMPL bodies, no non-commercial weights.
- **Paint to the camera, not the camera to the paint.** Moving the camera to fit a plate breaks previs and the cut.

## Worked example (courtyard portal)
Asset `gate_portal`, 7 parts, joint `open` 0 to 1 rotating the leaves 0 to 95 degrees. First check:
`gate_portal_leaf_r` signed volume -0.042 m3 (mirrored with scale -1), and `asset.joint_sweep` hit leaf to frame at
0.75. Applying scale and rebuilding the hinge as a coaxial barrel gave +0.042 m3, 0 sweep overlaps, 12,480 triangles
before and after re-import, sizes within 0.4 mm. Votes 5/4/4, 4/4/5, 4/3/4: passed 2 of 3.
Matte `courtyard` for shots S11-S12: 1920 px wide at 40 degrees HFOV, so `f_px` = 2,638. The camera trucks 0.08 m;
arcade at 6 m, tower at 40 m: gap = 2,638 x 0.08 x (1/6 - 1/40) = 29.9 px. The arcade had 24 px of overlap: fail.
Repainting it to 40 px passed; holes 0 on all 72 frames, stretch 1.06, horizon off by 0.8 px.

## Do not
- Trust a generated mesh as a rig, or use EEVEE-only tools (not offered) or a splat add-on: `blender.render`'s `splats` imports them.
- Grade or tone-map a plate inside Blender's view transform twice; see `render-studio-lighting`.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).
