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
