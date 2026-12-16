# Lane: procedural code systems

## Today

| Operation or skill | What it does | What it cannot do |
| --- | --- | --- |
| `blender.preview`, `blender.render` | Run any scene script, so a generator is code in the world. `geometry_nodes.md` here teaches a tree built by script; `render-box-blender` has `scripts.md`, `recipes.md`, `looks.md`, `hardsurface.md` | No node-tree helper library in the image: trees are written against Blender's own API |
| `blender.check` | A file's facts (counts, bounds, scale, missing files) before any pixel | It does not judge a generator's variety |
| `cad.build` | Exact solids from build123d code, as mesh or STEP | Organic shapes and scenes |
| `material.synth` | Tileable PBR texture sets | No bake of a Blender node network |
| `glsl.render` | Fragment shaders to frames | No mesh output |
| `web.capture` | A page (three.js and others) to frames | Generators must be loaded by the page; none is packaged |
| `image.pixel_clean`, `image.sheet` | Pixel clean-up and contact sheets | Pixel art only; sprites from a model come from `model.sprite_sheet` |
| `model.sprite_sheet`, `kit.isometric` | A model as sprites at a fixed number of pixels a metre (isometric, dimetric, side or top, turned through up to 16 views and its frames); a seven-piece grid building kit drawn from the same camera, with its GLB | Not yet verified on a hosted machine; the report measures the drawn scale |
| `nodes.build` | Shader, geometry and compositor node trees written as data, returned as plain Python with no add-on, built and read back; or a .blend's trees written out as Python | Not yet verified on a hosted machine |
| `sandbox.run` | Python with trimesh, usd-core, gltfpack, meshoptimizer | No signed-distance mesher, no erosion code |
| `rig.auto`, `rig.build`, `cloth.drape` | A template rig for a generated figure, or any rig a script writes; loose cloth baked and measured | Not yet verified on a hosted machine |

## Not available yet

Typed Python front ends for node trees (nodebpy, Geometry Script), a measured-metal node group, signed-distance node
groups and a signed-distance mesher, packaged tree, rock and building generators for three.js pages, Infinigen's
generators, MaterialX output, and a contact cloth solver. Until one is there: write the generator in a scene script,
keep its seed and parameters in a small JSON file in the world, and check counts before pixels.

## Guide notes

- A generator is source: its script, seed and parameter file are what the world keeps. Renders are derived.
- Expose a seed and few parameters (density, scale range). Same seed, same bytes: `procedural.gn_repro` checks it.
- Add one stage per saved state (base shape, large scatter, small scatter, mood) and compare states side by side.
- Bake anything simulated inside the script: a long range runs on several machines.
