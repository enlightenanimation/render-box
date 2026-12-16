# mesh.collision_set

Render Box operation · `op:mesh.collision_set`

Many meshes made collision geometry in one call, from a manifest .json: {"defaults": {threshold, max_hulls, scale}, "floor": true, "parts": [{mesh, name, pos, quat, free, rgba, threshold, max_hulls, scale}]}, 1 to 16 parts, every mesh...

- Source: ops.py (OPS['mesh.collision_set'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: mesh.collision_set, 多部件碰撞体生成

## Guidance

Many meshes made collision geometry in one call, from a manifest .json: {"defaults": {threshold, max_hulls, scale}, "floor": true, "parts": [{mesh, name, pos, quat, free, rgba, threshold, max_hulls, scale}]}, 1 to 16 parts, every mesh (.obj, .stl, .ply, .glb, .off) among the call's inputs. Each part runs mesh.collision's own steps (repair, CoACD hulls, at most 32, a MuJoCo drop) into out/parts/<name>/ (repaired.obj, hulls/, facts.json) and keeps its visual mesh beside them (visual.obj or visual.stl, the source bytes; another format uses the repaired solid). out/scene.xml is one MJCF of every part: a body at pos and quat, a free joint unless free is false, a visual geom (group 1, no contact, no mass) and the hull geoms (group 3), over a floor unless floor is false. out/metrics.json folds mesh.collision's checks across parts (a check passes when every part passes it; where names the failing parts), adds built (every part read and split; a part refused by name fails it without stopping the others) and scene (MuJoCo compiles out/scene.xml with one body a built part), all blockers but excess and settled. Use it to prepare a sim-ready asset set or a whole scene of parts in one call. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for many meshes made collision geometry in one call. Not for a single mesh: use mesh.collision.

## Choice

- Best for: many meshes made collision geometry in one call
- Not for: a single mesh
- Instead: `mesh.collision`
- Costs: cpu on cpu, start 45.0 s, 60 s per call (estimate)
- Limits: [{mesh, name, pos, quat, free, rgba, threshold, max_hulls, scale}]}, 1 to 16 parts, every mesh (; collision's own steps (repair, CoACD hulls, at most 32, a MuJoCo drop) into out/parts/<name>/ (repaired; a part refused by name fails it without stopping the others) and scene (MuJoCo compiles out/scene; wall 3600 s
- Evidence (best_for, row): ops.py OPS['mesh.collision_set'] guidance
- Evidence (costs, estimate): estimate from mesh.collision's bench: about 3 to 8 s a part, up to 16 parts
- Evidence (limits, row): ops.py OPS['mesh.collision_set'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.collision'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.collision_set: writes out/parts.json
- uses [coacd](../tool/coacd.md) (`tool:coacd`): ops.py row mesh.collision_set: its guidance names coacd
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row mesh.collision_set: its guidance names mujoco

## Linked from

- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo XML reference: geom group, contype and conaffinity](https://mujoco.readthedocs.io/en/stable/XMLreference.html) · Reviewed 2026-12-14 · mesh.collision_set gives each part a visual geom in group 1 with contype and conaffinity 0 and density 0, and its hulls in group 3, the usual split between what is drawn and what collides.
  **Limit** · Visual and collision groups are a convention, not enforced; a renderer that draws every group shows the hulls too.
- [CoACD paper and project](https://colin97.github.io/CoACD/) · Reviewed 2026-12-14 · Each part runs mesh.collision's CoACD decomposition with its own threshold and max_hulls.
  **Limit** · One threshold per part; a part with thin and thick regions may need its own lower threshold.
