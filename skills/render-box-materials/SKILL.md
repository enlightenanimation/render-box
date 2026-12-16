---
name: render-box-materials
description: Make tileable physically based materials on Render Box with material.synth - a small graph of real material names (Brick, Concrete, Rust, Stainless Steel, 122 measured in Physically Based's CC0 table) and a pattern, drawn into albedo, normal, roughness, metallic and height maps that are checked to tile and to stay within measured values, with a Blender helper that puts them on objects. Load it before you texture a Blender scene, pick a material's colour or roughness by hand, or make a texture that must repeat.
---

# Materials on Render Box

Read `render-box` first for the call flow and `render-box-blender` for scenes. A surface takes its numbers from a
measurement, never from a guess: `material.synth` reads Physically Based's table (CC0-1.0, 122 materials: linear sRGB
albedo, metalness, roughness, IOR, the metals' F82 tint) by name, and refuses a name it does not hold with the nearest
ones.

## The graph

```json
{"schema": "studio.material_graph.v1", "name": "old_wall", "size": 1024, "seed": 7, "tile_m": 2.0,
 "base": "Brick", "pattern": "bricks", "second": "Concrete", "rows": 16, "cols": 4, "joint": 0.08,
 "variation": 0.15, "roughness_variation": 0.1, "relief_mm": 6, "dirt": 0.2, "objects": ["Wall"]}
```

| pattern | what it draws | its fields |
| --- | --- | --- |
| `none` | the base alone, with fine noise | `scale` |
| `noise` | patches of `second` (rust on iron, moss on stone) where noise passes `amount` | `amount`, `scale` |
| `bricks` | `rows` (even) by `cols`, every other row offset by half, `second` in the joints | `joint` (share of a brick's height) |
| `tiles` | the same grid unoffset | `rows`, `cols`, `joint` |
| `cells` | about `cells` stones with `second` between them | `cells`, `joint` |

`variation` (0 to 0.3) tints each brick, tile or stone and the grain; `roughness_variation` (0 to 0.3) varies the
roughness; `relief_mm` is the depth the normal map shows over `tile_m` metres; `dirt` (0 to 0.4) darkens the
hollows by up to a fifth. Every field is periodic over the tile, so the maps tile by construction.

## The call and what comes back

```json
{"op": "material.synth", "params": {"graph": "old_wall.json"}, "inputs": ["old_wall.json"]}
```

`out/albedo.png` (sRGB), `normal.png` (OpenGL, green up), `roughness.png`, `metallic.png`, `height.png` (16-bit),
`preview.png` (the albedo tiled 2x2, so a seam shows), `material.json` (each material's measured values and its
Principled BSDF inputs), `pb_material.py` with `pb_materials.json`, and `metrics.json`. Blockers: `seamless` (each
map's wrap edge steps no more than 1.25 times its largest inner step) and `physical_range` (albedo within 0.3 to 1.5
times the measured span of the named materials, its mean within 25%, metalness and roughness as measured).

## Into Blender

Send the synth's outputs as inputs of `blender.render`, all in one folder, with `pb_material.py` as the call's
`script`: it builds the material and puts it on every object the graph named in `objects` (a missing name stops the
render). The maps tile once per UV unit; unwrap so one unit is `tile_m` metres. In your own scene script,
`from pb_material import pb_material` then `pb_material("Railing", base="Stainless Steel")` gives a Principled BSDF
set from the measured row with no maps.

## Rules

- Name the material a person would see. A painted wall is the paint's material, not the wall's.
- Keep `relief_mm` true to the surface: brick joints 5 to 10 mm, polished stone under 1 mm.
- Look at `preview.png` before you use a material, even when `seamless` passes: a large feature that repeats every
  tile reads as a pattern from far away; raise `size` or `tile_m` instead.

## Choosing and checking image components

Inspect the channel names and linear values with OpenImageIO before reading an `openexr` pass. Use `colour-science` to compare primaries and white points. If a neutral patch shifts, verify the input space and apply the display transform once, after compositing.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json` and `src/graph.json` · check: the target is written first, for example a tileable brick that shows no seam at 2 by 2; `world_files` lists every path the recipe names · search: "materials", "materials"
2. **Graph** · ops `material.synth` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the graph names real materials · search: "material graph", "PBR"
3. **Into Blender** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the material renders on a test object · search: "into Blender", "test object"
4. **Lay out the parts on trunk** · ops `blender.render` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `blender.render` · world `world_branch {world_id, name}` per part: `base`, `wear`, `detail` · check: `base` writes `src/mat/base.json` (the base material); `wear` writes `src/mat/wear.json` (wear and dirt); `detail` writes `src/mat/detail.json` (detail); each passes its own check alone · search: "tileable", "PBR"
6. **Assemble by merge** · ops `blender.render` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge graph"
7. **Branch and compare** · ops `blender.render` · world `world_branch {world_id, name}` per alternative (two roughness levels), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "roughness"
8. **Verify** · ops `material.synth` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Rules above holds · search: "how it is verified", "rules"
9. **Finish and tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "materials delivery", "render"
### Assemble by merge
Merge base, then wear, then detail; type the JSON `json` so nodes merge by key. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a node both changed is `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two roughness levels) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
