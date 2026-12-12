---
name: render-box-procedural
description: Make terrain, scatter, textures and other procedural elements as pure functions of coordinates, a seed and parameters, and prove that every renderer that draws them (Python, a page, a shader, Blender) agrees; load it before any noise, Geometry Nodes or seeded generation on Render Box.
---

# Procedural elements on Render Box

Read `render-box-timefunc` first. A procedural element (a heightfield, a rock scatter, a cloud texture, a
crowd's placement) is a function: same coordinates, seed and parameters in, same value out, on any machine and in
any renderer. This skill gives one reference function, its ports, and the checks that prove a port or a tile
matches it, so a world can be built in Blender, previewed in three.js and textured in a shader without drifting.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame; picture and sound carry the story. Procedural work makes places and matter (ground, rock, water, haze);
a raw noise field or a node graph is never a shot. Reason: it reads as a diagram and fails the slide question.

## The reference and its ports (`noise/`)

| File | Runs in | Use |
|---|---|---|
| `noise.py` | `sandbox.run` (python: numpy, Pillow) | the reference; writes 8-bit or 16-bit heightmap PNGs, or `--probe x y` |
| `noise.js` | pages (`render-box-timefunc`, `render-box-threejs`), Node | `Noise.fbm(x, y, seed)` |
| `noise.glsl` | `glsl.render` | the same fBm as grey, row 0 at the bottom; seed and scale are constants |

All three are value-noise fBm on the PCG integer hash: octave `o` uses seed `seed + o`, frequency `2^o`, amplitude
`0.5^o`, five octaves, quintic smoothing, float32 coordinates. Integer hashing makes the lattice exact everywhere;
only the float blend can differ, by under one 8-bit level.

## Rules, each with its reason

1. **Seeds live in `seeds.json`, one integer per element or shot** (`{"world": 7, "rocks": 1007, "s04": 7}`).
   Code reads them; nothing derives a seed from the clock, a loop index or a list position. Reason: adding one
   rock must not reshuffle the others, and a reviewer's "keep this one" must survive a rerun.
2. **Child seeds come from stable ids:** `seed_child = pcg(seed + id)` with `id` an integer written on the asset.
3. **Sample world coordinates, never pixel or vertex indices.** A tile at offset `(tx, ty)` samples
   `(tx * (n - 1) + i, ty * (n - 1) + j)` cells, so neighbours share their edge row exactly (`noise.py --tile`).
4. **Levels of detail nest.** Coarse cell sizes are powers of two times the finest, so every coarse vertex is also
   a fine vertex; hide the remaining T-junction cracks with a skirt (an edge ring dropped 2 m). Reason: seams show
   as bright or dark lines under a low sun.
5. **One implementation decides; ports are tested against it.** A new port passes `procedural.renderer_agree`
   before any shot uses it. In Blender, do not rebuild the noise in nodes: bake it (`noise.py --bits 16`) and
   displace by the image, so Blender and three.js read the same numbers.
6. **Scatter is seeded too.** Geometry Nodes' Distribute Points on Faces takes its `Seed` from `seeds.json`
   (`geometry_nodes.md`); a page's scatter uses `rng(seeds.rocks)` at load.

## Inputs and artefacts

Inputs: the shot card or the environment brief (scale in metres, look), `seeds.json`, and the board. Artefacts:
`seeds.json`, `height_<seed>.png` (8-bit, for checks) and `height_<seed>_16.png` (for displacement), per-renderer
frames (`ref.png`, `glsl.png`, `page.png`), `geometry.json` from Blender, and `reports/frames.json`.

## The loop

1. **Make the reference.** `sandbox.run {runtime: python, entry: noise.py, argv: ["--seed", "7", "--size", "512",
   "512", "--scale", "0.01", "--out", "out/ref.png"]}`. It prints min, max and mean; look at the PNG. Change only
   `scale`, `octaves` or the seed until the forms read at the shot's scale (0.01 per pixel puts a hill every ~100 px).
2. **Probe a port.** Before a new port is used, its value at `(1.25, -3.5)` with seed 7 must print `0.314626`, the
   reference's (`noise.py --seed 7 --probe 1.25 -3.5`; `noise.js` gives the same digits).
3. **Prove agreement.** Render the same field in the port: `glsl.render {shader: "noise.glsl", still: true, width:
   512, height: 512}` (compare with `noise.py --origin bottom`), or a page that writes `Noise.fbm` per pixel into
   `ImageData` (compare with the default top origin). Run `frames.py` op `region` over the whole frame,
   `box_a: [0, 0, 512, 512]`, `box_b: [0, 0, 512, 512]`, `max_diff: 1`, as `procedural.renderer_agree`.
4. **Prove the seed.** Two reference runs with one seed: op `same` as `procedural.seed_repro`. The next seed: op
   `differ` with `min_mad: 8` as `procedural.seed_changes` (a seed that barely changes the picture is a bug).
5. **Prove the tiles.** Write tiles `(0, 0)` and `(1, 0)` with `--size 129 129 --tile ...`; op `region` with
   `box_a: [128, 0, 129, 129]`, `box_b: [0, 0, 1, 129]`, `max_diff: 0` as `procedural.lod_seam`.
6. **Blender.** If `ops_list` shows `blender.*` unavailable, ask the operator (see `render-box-blender`). Bake
   `--bits 16`, run `geometry_nodes.md`'s script twice and once with the next rocks seed: `procedural.gn_repro` (op
   `same_bytes`, one Blender build) and `procedural.gn_seed_changes` (op `json_differ` on `sha256`). Then
   `blender.preview` the scene.
7. **Use it in the shot** (`render-box-threejs`, `render-box-glsl`, `render-box-blender`) and run that
   skill's loop. For a Blender and a three.js view of one place, render both as mattes (ground black, sky white)
   with the same camera (`filmGauge = 36`, same lens) and run op `iou`, `min_iou: 0.97`, as
   `procedural.silhouette_agree`.

## The gate

- **Blockers:** `procedural.seed_repro`, `procedural.seed_changes`, `procedural.renderer_agree` (each port in use),
  `procedural.lod_seam` (tiled or LOD terrain), `procedural.gn_repro` and `procedural.gn_seed_changes` (Blender
  scatter), `procedural.silhouette_agree` (when two renderers show one place), then the shot skill's own blockers
  and the kit's `not-slide` (`not_slide.json`) and `picture` (`picture.json`, `colour_*:<shot>`
  against the card's `colour_target`; see timefunc).
- **Reviewers see:** the reference heightmap, a lit still of the element in the shot at three moments, the
  environment brief, and the board. Criteria: scale reads (a hill looks like a hill, not a bump), no visible
  repetition or grid, no seams, matches the board; the slide question.
- **Pass:** no blocker failed, then 2 of 3 voters with every criterion at 4 or more. **On fail:** WHERE / PROBLEM /
  CHANGE / KEEP; change parameters or seed in `seeds.json` and record the change, rerun from step 1 for that element.

## Worked example: the seed world (measured locally with the files here)

Seed 7, scale 0.01, a 256 x 256 reference: heights from 0.318 to 0.808, mean 0.575. Seed 8: mean 0.495, and the
mean absolute difference between the two maps is 42.1 levels, so `procedural.seed_changes` passes with room. The
JavaScript port drew the same 256 x 256 map with a largest difference of 0 levels over 65,536 pixels
(`procedural.renderer_agree`: value 0). Tiles `(0, 0)` and `(1, 0)` at 129 px and scale 0.02 share their edge
column with a largest difference of 0 (`procedural.lod_seam`). The GLSL port has not been rendered yet: expect at
most 1 level, and record the measured value in `lessons.md` the first time it runs.

## Do not

- Do not call `Math.random`, `np.random` without a seed, or Blender's random nodes without a `seeds.json` seed.
- Do not sample by vertex index or screen pixel: the world then changes when the camera or the grid moves.
- Do not copy noise or shader code from a page that states no licence (most shader sites are share-alike or
  non-commercial). The PCG hash and value noise here were written from their published definitions.
- Do not tune by eye alone: every claim about a seed, a port or a seam has a check above.
