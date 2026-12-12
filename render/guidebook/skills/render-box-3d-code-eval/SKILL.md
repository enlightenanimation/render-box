---
name: render-box-3d-code-eval
description: Score any LLM-written 3D program (build123d CAD, Blender Python, a mesh-writing script) against a reference shape on Render Box - run it, check it executed, measure six silhouettes and the Chamfer distance with measure.mesh_match, and keep every run in a world. Use when a model writes 3D as code and you need one reward for it.
---

# Score a 3D program against a reference

One loop scores every program that makes a shape: **run** it on the engine that speaks its language, check that it
**executed** and wrote a mesh, then **measure** the mesh against the reference with `measure.mesh_match` (six
silhouette IoUs and a Chamfer distance), and **keep** the program, the mesh and the report as one world version. The
report is a `studio.report.v1` run record, so `world_compare` ranks attempts and a training run reads its score.

## 1. Run the program on its own engine

| The program is | Run it with | Its mesh |
| --- | --- | --- |
| build123d (Python CAD on OCCT; binds `result`) | `cad.build {script}`, with `size`/`volume` when the brief gives them | `out/model.stl` (and `out/model.step`) |
| Blender Python (bpy) | `sandbox.run {runtime: bash, entry: run.sh}`, where `run.sh` is `/opt/render/blender/blender -b --factory-startup -P program.py` and the program ends with `bpy.ops.wm.obj_export(filepath="out/model.obj", export_materials=False)` | `out/model.obj` |
| Python that writes vertices and faces (NumPy, trimesh) | `sandbox.run {runtime: python, entry: program.py}` (the graphics venv has trimesh) | whatever `out/*.obj`, `.stl`, `.ply`, `.glb` or `.off` it writes |

Pass the program as an input file, never inline text you edited after the run: the file's SHA-256 is what the record
keeps.

## 2. Check that it executed

A run that failed, timed out or wrote no mesh scores 0 and is never measured: read the call's `state` and its
outputs first. `cad.build` already judges validity (`valid`, `solid`, `watertight`, `bounds`): a part that misses its
spec still writes a mesh, so measure it, but keep its own blockers beside the match.

## 3. Measure against the reference

```json
{"op": "measure.mesh_match",
 "params": {"candidate": "model.stl", "reference": "ref.stl", "align": "none", "min_iou": 0.9, "max_chamfer": 0.01}}
```

- `align`: `none` for parts with real dimensions (CAD: a wrong size is a wrong part); `centre` when the brief fixes the
  size but not the placement; `normalize` when only the shape counts (it also rescales the box diagonal). Nothing is
  rotated, so a program that built the part on its side scores low: say the axes in the brief.
- `candidate_scale` converts units first (0.001 turns a millimetre model into metres).
- Read `out/views.png` before anything else: grey is shared, **red** is reference the program missed, **blue** is
  candidate the reference lacks. Front, back, left, right, top, bottom, three to a row.
- Blockers: `silhouette` (mean IoU at least `min_iou`) and `chamfer` (mean surface distance at most `max_chamfer` of
  the reference's box diagonal). Warning: `worst_view`. The score is 0 when a blocker fails; `iou_mean` and
  `facts.chamfer.mean_rel` stay graded for a reward that must not be flat.

## 4. Keep every run

Write one world version per attempt (`world_change`): `runs/<n>/program.py`, `runs/<n>/model.stl`,
`runs/<n>/metrics.json` and `runs/<n>/views.png`, with the brief and the reference once at the root. Name the
version after the attempt. To pick the best, `world_compare {verifiers: ["measure.mesh_match"], candidates:
[{name, version, reports: {"measure.mesh_match": "runs/<n>/metrics.json"}}]}` ranks the attempts by their reports:
blockers first, then the score. Two attempts that both fail a blocker rank level: compare their `iou_mean` yourself.

## Refusals

| Code | Meaning | Next step |
| --- | --- | --- |
| `MESH_UNREADABLE` | trimesh could not read a file | Export OBJ, STL, PLY, GLB or OFF; a `.gltf` needs its buffers, so send `.glb` |
| `MESH_EMPTY` | No triangles | The program built nothing: read its log |
| `MESH_NOT_FINITE` | A coordinate is NaN or infinite | Fix the program's arithmetic |
| `MESH_TOO_LARGE` | Over a million triangles | Decimate (Blender's Decimate modifier) or lower the tessellation |
| `NOT_IN_IMAGE` | The image has no mesh set | Use an image whose bake labelled `meshmatch=v1` |

Read `lessons.md` before a new kind of program, and add one line when the loop scores a good program badly or a bad
one well.
