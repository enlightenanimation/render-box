---
name: render-box-3d-assets
description: Prepare MuJoCo collision hulls and Gaussian splats from depth or solved views. Convert, shrink, validate and build 3D models on Render Box with sandbox.run (trimesh, assimp, glTF Transform with gltf-validator, meshoptimizer and draco3dgltf, gltfpack, usd-core, kiln, and MVE with mvs-texturing for models built from photos). Load it when a person gives you an OBJ, glTF, GLB or USD file to convert, make smaller or check, or asks for a model made from photographs.
---

# 3D assets on Render Box

Read `render-box` first for the call flow. These tools handle model files; they never draw a shot. A model becomes
picture through `render-box-blender`: send the uncompressed `out/model.glb` (never `out/packed.glb`) and import it in the script with `bpy.ops.import_scene.gltf` (not run here). A `web.capture` page cannot load a GLB, because no GLTFLoader is vendored. And frames are film, not slides: no label, panel or
caption goes on a frame. Check the host's operation list before selecting a method. The command-line tools in the table run
inside `sandbox.run` with a `bash` entry on the **open image only**. They come from the image's second tool group, and `docs/ml-models.md` says both open images were built with that
group (28 November 2026) and each tool's check passed; those checks ran one small task per tool, so the commands below were not run as written. Probe first: `ls /opt/tools/bin /usr/bin/assimp /opt/tools/gfx/bin/python`.

## Where the tools are

| Tool | Where and how | Does |
| --- | --- | --- |
| assimp | `assimp export in out -f<format>` (`glb2`, `obj`, `collada` were checked), `assimp info file` | read and write many formats; `info` prints face counts |
| trimesh | `/opt/tools/gfx/bin/python`, `trimesh.load(path, force="mesh")`, `mesh.export(file_type="glb")` | read a mesh into numpy and measure or edit it |
| glTF Transform | `gltf-transform inspect`, `validate`, `meshopt`, `draco` (all four checked by the image build) | inspect and compress glTF; validation uses gltf-validator, compression uses meshoptimizer and draco3dgltf, which sit inside its npm tree |
| gltfpack | `gltfpack -i in.glb -o out.glb -cc` | meshopt-compress and re-pack a glTF (WASM build: no KTX2 texture compression) |
| usd-core | `/opt/tools/gfx/bin/python`, `from pxr import Usd, UsdGeom, UsdUtils` | author and read `.usda`, `.usdc`, `.usdz` (no `usdcat`, no `usdview`) |
| kiln | `kiln build file.kx.js --out out` | build GLB models and preview PNGs from a script, no Blender |
| MVE, mvs-texturing | `makescene`, `sfmrecon`, `dmrecon`, `scene2pset`, `fssrecon`, `meshclean`, `texrecon` on PATH | photographs to a textured mesh (structure from motion, SIFT only) |

MVE and `texrecon` link libtbb12, which the image carries.

## Fast paths

1. **Convert and check** (the recipe, [`recipe.sh`](recipe.sh)): `sandbox.run {runtime: "bash", entry: "recipe.sh",
   argv: ["model.obj"]}` with inputs `recipe.sh` and `model.obj` (plus any `.mtl` and textures the OBJ names).
   It writes `out/model.glb`, `out/packed.glb`, `out/validate.txt` and `out/faces.txt`.
2. **Shrink for the web or a page**: `gltfpack -i model.glb -o out/packed.glb -cc`, then `gltf-transform validate
   out/packed.glb`. The packed file uses `EXT_meshopt_compression`; a loader without that extension cannot read it, and quantisation may defeat an importer: it is not an input for Blender.
   Use `gltf-transform draco` instead when the consumer lacks meshopt.
3. **Make a model from a script**: copy `/opt/tools/kiln/examples/basics.kx.js`, edit it, run `kiln build
   basics.kx.js --out out`. Models land in `out/models/*.glb`, previews in `out/_preview/*.png`. Its own `SKILL.md`
   and `reference.md` are in `/opt/tools/kiln/`: read them for the script format before you write one.
4. **From photographs** (about 12 or more views of one still subject, 640 by 480 or larger, overlapping, textured
   surfaces): `makescene -i -c <focal>,0,0,0.5,0.5,1 images scene`, `sfmrecon --intrinsics-from-views scene`,
   `dmrecon -s1 scene`, `scene2pset -F1 scene pset.ply`, `fssrecon pset.ply surface.ply`, `meshclean -t2 -c200
   --delete-scale --delete-conf surface.ply clean.ply`, `texrecon scene::undistorted clean.ply textured`. `<focal>` is
   the focal length in pixels over the longer image side. The image build ran this chain on 12 synthetic views and
   needed 10 or more registered; the cost it measured was 8 CPU seconds per input view on amd64.

## A part made to measure: `cad.build`, `model.preview`

For a part with real dimensions (a bracket, an enclosure, a fitting), write build123d code and call `cad.build
{script, size?, volume?, solids?, view?}` with the script as input. It runs on OCCT, binds `result` to what the
script made (millimetres), and writes `out/model.step` (exact), `out/model.stl`, an F3D `out/preview.png`,
`out/facts.json` (validity, solid count, open shells, volume, area, bounds and size, the STL's open edges) and
`out/metrics.json`: `valid`, `solid`, `watertight`, `volume` (within `volume_tolerance`, default 1%), `bounds`
(each extent within `size_tolerance`, default 0.1 mm) and `preview`, each a blocker. Read `blockers_failed`, fix
the code and call again; a script that raises fails the call with its traceback in the log. Look at the preview
before you say the part is right, and draw it from another side with `model.preview {model, view}` (`iso`,
`front`, `side`, `top`), which also draws any STEP, STL, OBJ, PLY, glTF or 3MF you were given. Both arrive with the
next image bake, on amd64 images only; until then they are refused `NOT_IN_IMAGE`.

## Collision meshes for physics

Use `mesh.collision` on one triangulated `mesh` before simulation. Set `scale` to convert source units to metres
(0.001 for millimetres). Close open holes in the source on `MESH_NOT_WATERTIGHT`. Inspect `out/metrics.json` for
watertightness, convexity, coverage and the contact drop test. If hulls fill important gaps, lower `threshold`
and check that the hull count still fits `max_hulls`. Keep `out/collision.xml` beside its `hulls/` directory.
Use the hulls for contact and the original surface for appearance.

## Gaussian splats from a photograph or a moving camera

- For a small move near one view, pass `image.lift_to_splat` the perspective `image` and its own `image.geometry`
  output `geometry.npz` as `geometry`. With relative depth only, supply `depth_scale` in metres and `fov_x_deg`.
  Match the camera in `out/report.json` to the source, then inspect the furthest intended view for holes.
  A single view cannot supply hidden surfaces or panoramic depth.
- For parallax, train on multiple views with `splat.train`. Send `cameras` from `video.camera_solve`, the same
  `video` or 8–600 ordered `frames`, and a coloured `points` PLY if available. Budget minutes on GPU. Compare
  withheld views in `out/preview.png` and inspect `out/metrics.json`. On `SPLAT_TRAIN_UNRELIABLE` check camera
  alignment and view coverage before spending more steps. Default minima are 22 dB PSNR and 0.70 SSIM.

Both paths produce `out/splats.ply`. Give it to `blender.render` as `splats`, using Standard for the original colours.
For the move, run `splat.camera_path` on the same `splats` with the solve's `cameras` (`path` orbit, dolly, push_in or
follow) and pass its `out/camera_path.py` as `blender.render`'s script; a `near_capture` or `facing_capture` failure in
`out/report.json` means the path leaves the captured views, where splats smear: shorten the move or pick follow.
To move the splats themselves (a dissolve, a reveal, a simulated wind or flood), run `splat.animate` and pass its
`splat_motion.py` as the script with `motion.npz` among the inputs. For CG in the scan, `splat.proxy` on the splats or
the solve's `points.ply` gives a floor that catches shadows and, with `plate`, carries the plate for glass to refract.

## Mistakes people make

- **Trusting a convert because the file exists.** Run `gltf-transform validate` on the output and read it; an empty
  or broken GLB still has a size. Count faces before and after (`assimp info`, or `len(mesh.faces)` in trimesh): a
  count that goes down lost geometry; one that goes up is explained only by triangulated quads or polygons, so say which.
- **Losing the textures.** An OBJ names its `.mtl` and images by relative path: send all of them as inputs under the
  same names, or the GLB comes out untextured.
- **Packing twice.** `gltfpack` output is already compressed; do not run `gltf-transform meshopt` on it again.
- **Feeding photographs of people or moving subjects to MVE.** It needs a still subject and overlapping views;
  fewer than 10 registered views means stop and shoot again, not tune.

## Prove it

- `gltf-transform validate` prints no error for the final file, and `out/validate.txt` is in the result.
- Face count in and out are both written down, with the reason when they differ.
- For a USD file, reopen it with `Usd.Stage.Open` and count prims; reopen `.usdz` too.
- For a photo model, report the registered view count (`meta.ini` files in `scene/views/*` with a focal length) and
  the face count of `clean.ply`, and look at a render of it from `render-box-blender` before you call it done.
- Numbers the repository states: assimp 0.103 CPU seconds a conversion, gltfpack 0.0677 a file, usd-core 0.789 per
  1000 animated prims, kiln 0.437 a model (amd64).

## Cannot do

No mesh from one picture, no rigging or animation retargeting, no KTX2 textures (gltfpack's WASM build, and the
KTX library was left out of the image), no video of the model (that is Blender or three.js). `assimp` has had parser
bugs on hostile files: it runs only inside the sandbox, on files you were given, and never on a path outside the call.

## Do not

- Do not run a long chain in separate calls. Put it in one `bash` script and one call.
- Do not claim a model is "clean" or "optimised" without the validate output and the two face counts.
- Do not use `kiln render`: it needs Blender fetched at first use, so use `render-box-blender`.

## Choosing and checking image components

For intersecting solids, try `manifold3d` for a watertight union. Use `rtree` to narrow triangle candidates and check the actual surface before declaring contact. For a collision proxy, `coacd` splits a concave solid into convex parts. Compare volume and clearance to the original. A blocked doorway signals an over-coarse proxy. For CAD via `cadquery-ocp-novtk`, compare the exported shape's units and bounding box before triangulating.
