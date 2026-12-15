# Geometry Nodes scatter with a seed, and its geometry hash

`gn_seed.py` runs inside Blender.
It builds a ground displaced by the baked heightmap from `noise/noise.py --bits 16`, scatters rocks with a
Geometry Nodes tree whose every seed comes from `seeds.json`, realises the instances, and writes the sha256 of the
evaluated vertex positions (rounded to 0.1 mm). Run it from a bash entry in `sandbox.run`. If `ops_list` shows
`blender.*` unavailable, Blender is not enabled on this host: ask the operator (see `render-box-blender`); enabling
it is an operator step with a restart, not an agent's call.

```bash
#!/bin/bash
set -euo pipefail
mkdir -p out
/opt/render/blender/blender -b --factory-startup --python-exit-code 1 -P gn_seed.py -- seeds.json height_7_16.png out/geometry.json
```

Inputs: `gn_seed.py`, `seeds.json` (for example `{"world": 7, "rocks": 1007}`), the 16-bit heightmap and the bash
entry. Node and socket names below are Blender 4.x and 5.x names; if Blender raises on one, print
`[s.identifier for s in node.inputs]` once and use the identifier, never a position.

The script is [`gn_seed.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/skills/render-box-procedural/gn_seed.py).
It runs inside Blender, so it is GPL-3.0-or-later and lives in the render-box-blender repository:
`python3 render/blender_files.py examples`, run in a checkout, puts it beside this page. Send it as an input of the call.

Checks on the output (`render-box-timefunc/checks/frames.py`):

- `procedural.gn_repro`: two runs with the same inputs, as two calls with different `idempotency_key`s, op
  `same_bytes` on the two `geometry.json` files. They must be byte-equal (the JSON holds no time or path). Compare
  only within one Blender build: the JSON records `bpy.app.version_string`, and the blender.org amd64 build and
  Ubuntu's own package on an arm64 host can differ in version and rounding. First run op `json_same` with
  `field: "blender"` on the pair; if it fails, rerun both on one build before reading `gn_repro`.
- `procedural.gn_seed_changes`: run again with `"rocks": 1008`; op `json_differ` with `field: "sha256"` on the two
  files must pass. (The heightmap's `procedural.seed_changes` in the skill is a different check.)
- Look at the result with `blender.preview` on a script that loads the same tree, before any `blender.render`.

## Building a tree by script

Names below were checked against the Blender 5.3 source.

- Sketch the data flow first: source geometry, selections and masks as fields, generate or instance, transform and
  randomise, realise and merge, set material and shading, output. Add one stage per saved state.
- Keep the tree as a small JSON spec in the world (nodes with type and properties, links by socket name, interface
  inputs) and let one fixed function in the script build it. Two states then differ in a readable file.
- Ask before you guess a socket name: make the node in a scratch tree and print each input's and output's `name`,
  `identifier`, `type` and `enabled`. A disabled socket keeps its name, so pick the enabled one, and set `data_type`
  or `mode` before linking.
- Interface sockets: `tree.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")`. Set
  `tree.is_modifier = True`.
- Zones are node pairs: make `GeometryNodeSimulationInput` and its output (or `GeometryNodeRepeatInput`,
  `GeometryNodeForeachGeometryElementInput`), then `input_node.pair_with_output(output_node)`; declare state items on
  the output node. Bake a simulation zone in the script: a range longer than 24 frames runs on several machines.
- A field is evaluated on the node that consumes it, in that node's domain. Capture Attribute freezes a field before
  topology changes. Store Named Attribute keeps a value past the modifier: that is how it reaches a shader (the
  Attribute node) or an exporter.
- Always expose a Seed. Feed Random Value from the ID or index field, so results hold when counts change.
- Instances are cheap: realise (`GeometryNodeRealizeInstances`) as late as possible, and only for per-instance edits
  or a single-mesh export.
- Set Material goes inside the tree, and the material must already exist. Add Set Shade Smooth, or the output is
  flat. Primitive UVs are lost unless stored as a face-corner 2D vector named `UVMap`.
- Report evaluated vertex and face counts in the script's result file and judge those before any pixel.

## Scatter and terrain: numbers to start from

- One scatter modifier per layer: `GeometryNodeDistributePointsOnFaces` in Poisson disc mode with a density per square
  metre and a minimum distance, kept where the slope is under a maximum and the height inside a band, then
  `GeometryNodeInstanceOnPoints` with random yaw and a scale range. Layer large to small and mask each layer away
  from the one before.
- Densities per square metre: forest trees 0.01 to 0.05 (4 to 8 m apart), bushes 0.05 to 0.2, rocks 0.01 to 0.1,
  grass clumps 2 to 20 near the camera only. Trees stand upright; rocks lean 0.6 to 1 toward the surface normal.
- Terrain: store slope and height as point attributes and let one material read them: rock above 35 degrees, snow
  above three quarters height on slopes under about 40 degrees, edges broken by noise. Flatten build areas with a
  smoothstep disc.
- Apply scale before scattering. Very large Poisson counts are slow: scatter per tile.
- A modular kit: one 0.5 m grid, modules of 1, 2 or 4 m, walls 3 to 4 m high, doors at least 1 by 2.2 m, eye height
  1.6 m, stairs 0.18 m rise and 0.28 m run, pivots at a corner.
