# Lane toolkit: matte painting: what Render Box does today, and what is not available yet

Matte painting here covers painted or assembled backgrounds, their projection onto geometry for a moving camera, sky and environment plates, joining people and props to a plate, and the painted looks (brush, wash, stroke) that the two painted columns need.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `matte.render` | Projects painted cards from one camera with figures on the ground. Parameters: `scene`, `render` (keys, all, none), `samples`, `tier` (clay, fast, lit). Checks X01 to X06: horizon, vanishing points, figure scale against camera height, feet, seams. | Horizon and vanishing points are the painter's declared figures; reading them from the pixels is not built. Cards only: no fitted proxy geometry. Does not check light direction against the plate. |
| Skill `render-studio-assets-matte` | Brief from the camera, tear formula, layer split, UV projection, gates (horizon within 2 px, vanishing within 1 %, holes 0, stretch at most 2.5×). | The plate's own painted perspective is judged by voters on a guide overlay, not measured. Plates are painted or generated outside the engine. |
| `image.inpaint` | Fills a masked region (LaMa). | Large fills and outpainting beyond the frame are weak; no text-guided fill. |
| `image.geometry` | Depth, normals and a mask of what has depth from one picture (Depth Anything 3). | Relative scale; one frame. |
| `image.segment`, `image.cutout`, `image.remove_background` | Masks by label and cut-outs. | No edge colour clean-up against a new background. |
| `image.lift_to_splat` | One picture to a Gaussian splat for small camera moves. | Splats take no scene light; holes behind objects. |
| `video.depth`, `video.camera_solve` | Depth and camera for footage. | Not a matte tool by themselves. |
| `blender.render` | Cycles projection scenes, compositor paint filters (Kuwahara). | Cycles only; no EEVEE stroke shaders. |
| `image.edit` | Crop, resize, composite, text. | No LUT, no blend modes beyond opacity. |
| Library | 1,015 CC0 HDRIs (skies), textures. | No painted plates, no cloud or mountain cut-outs. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Brushstroke Tools** (GPL-3.0-or-later, inside Blender / none): Stroke layers bound to surfaces with editable flow. Proposed as: Blender extension. Size: small. Spec `brushstroke-tools`.
- **p5.brush** (MIT / none): Pencil, charcoal, marker and watercolour drawn in a page. Proposed as: Skill and vendored library. Size: small. Spec `brush-engine`.

Found and licence-clear, with no spec written yet:

- **GeoCalib** (Apache-2.0 / release assets of the same repository: OK; 0.12 GB per model): Focal length, horizon (tilt, roll) and distortion from one picture, so a painting is measured against the camera. No spec yet.
- **DBS_SceneProjection (method)** (MIT / uses models already in the image; 0): Auto proxy: floor, walls and fitted boxes from depth and masks, then projection. No spec yet.
- **libcom, PCT-Net route** (Apache-2.0 / model repository declares Apache-2.0; PCT-Net origin MPL-2.0: OK; 0.02 GB): Harmonise a cut-out with the plate's colour and light, with a harmony score. No spec yet.
- **painterPython (curved strokes)** (MIT / none; 0): Deterministic stroke painter; the stroke list doubles as a paint-on animation. No spec yet.
- In the image (graphics venv, for `sandbox.run`): `py360convert` (`e2c` cuts a panorama into cube faces, `c2e` stitches them back, `e2p` a lens-correct plate). Earlier entry: **py360convert** (MIT / none; small): Edit a sky as cube faces; cut a lens-correct plate from a panorama. No spec yet.
- **Museum open-access picture sources** (CC0 per museum terms, not re-read; varies): Public-domain paintings as plate material. No spec yet.
- **MI-GAN** (MIT / MIT; 0.02 GB): A 16 MB inpainting model for fast small fills. No spec yet.
- **skyseg, Dynamic Sky, FTW3DForge Image Projector** (model MIT; GPL-3.0-or-later inside Blender; small): A sky mask without the big model; procedural skies; a projection helper. No spec yet.
- **libmypaint and mypaint-brushes** (ISC; brushes CC0 / none; small): Real brush dynamics by script. No spec yet.
- **watercolor-simulation, threejs-cinematic skill** (MIT / none; 0): Polygon-wash method; a page-side cinematic recipe. No spec yet.
- **EbSynth** (public domain per its README, with a patent warning; small): Carries a painted key frame across a clip. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### https://www.youtube.com/watch?v=ua8CrGf6wP8 (YouTube standard licence: cite, copy nothing)

A painting projected on rough geometry for a little parallax. LightArchitect, 481k views.
- Show the painting as the camera's background image and match the camera's tilt to its perspective. Raise the camera's clip end (600 or more) so far geometry is not cut.
- Model only the big shapes (ridges, a hill line) from a subdivided plane, pulling vertices in camera view; more vertices where the outline is detailed.
- Material: emission with the painting as image texture. In camera view, select everything and unwrap by projecting from the view; the painting is now fixed to the geometry.
- The sky goes on a separate plane far behind.
- Use it only for the deep background and small camera moves. Near things are real 3D with their own light.
Operations: `matte.render`, `blender.render`.
Agent loop: **write source**, **render**, **judge** (the first frame equals the painting; a moved camera shows parallax between ridge and sky with no stretching).
Does not transfer: nothing else.

Not verified: `background_images` and `clip_end` exist; the project-from-view unwrap operator was not checked. Treat them as leads to look up, not as names to type.

## A painted finish

`image.paint` repaints a plate as layered brush strokes. `image.watercolour` repaints it as a wash: `flatten` removes detail, `bleed` wobbles the edges, `edge` darkens the border of each colour area and `paper` adds grain. Use one `seed` for every plate of a scene, and paint before the plate goes on its card in `matte.render`, so the projection moves the paint with the picture.

## The camera a painting implies

Before a painting is projected or figures are stood in it, read its camera with `image.perspective`. Give it the picture as `image` first: it finds the straight edges, groups them by where they meet, and writes them as `out/lines.json` beside the answer. Look at that file over the painting; if a group is wrong or the painting has soft edges, mark lines that are parallel in its world (two horizontal directions at right angles, and verticals if it has them) and it returns the horizon, the focal length, the field of view and the pitch. A `spread_deg` over half a degree means the painting's own perspective disagrees with itself: mark again or repaint. Use its horizon and focal length for the `matte.render` camera, and its `fov_x_deg` for `image.geometry`.
