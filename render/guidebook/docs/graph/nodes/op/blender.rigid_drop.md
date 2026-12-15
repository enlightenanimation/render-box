# blender.rigid_drop

Render Box operation · `op:blender.rigid_drop`

Drops pieces onto a floor in Blender's rigid body world (Bullet): pieces are .obj, .glb, .gltf, .fbx or .blend files (mesh.fracture's out/pieces/piece_NNN.obj), each mesh one convex-hull body with its mass from its volume times density...

- Source: ops.py (OPS['blender.rigid_drop'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: blender.rigid_drop, pieces fall and settle, rigid body drop, 刚体掉落模拟

## Guidance

Drops pieces onto a floor in Blender's rigid body world (Bullet): pieces are .obj, .glb, .gltf, .fbx or .blend files (mesh.fracture's out/pieces/piece_NNN.obj), each mesh one convex-hull body with its mass from its volume times density (default 2400 kg/m3, stone), lifted so the lowest point is drop metres (default 0.5) above the floor, simulated for frames (default 96) at fps (default 24) with friction (0.5) and bounce (0.1). Writes out/drop.glb (the pieces with their fall baked to keyframes, no floor), out/tracks.json (each piece's mass and its position and rotation every frame) and out/report.json: min_z_m (the lowest any point went; SANK stops the call under 2 cm below the floor), final_speed_max_m_s and settled (every piece under 5 cm/s on the last frame). Best for destruction and product shots where pieces fall, tumble and come to rest, rendered in Blender. Not for measured physics with contacts and joints: use physics.run; not for cloth: use cloth.drape. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for fractured pieces falling and settling on a floor. Not for breaking the object into pieces: use mesh.fracture.

## Choice

- Best for: fractured pieces falling and settling on a floor
- Not for: breaking the object into pieces
- Instead: `mesh.fracture`
- Costs: cpu on cpu, start 45.0 s, 60 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['blender.rigid_drop'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['blender.rigid_drop'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.fracture'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): ops.py row blender.rigid_drop: writes out/drop.glb
- uses [JSON](../format/json.md) (`format:json`): ops.py row blender.rigid_drop: writes out/tracks.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.rigid_drop: its guidance names Blender

## Linked from

- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: rigid body collisions](https://projects.blender.org/blender/blender-manual/raw/branch/main/manual/physics/rigid_body/properties/collisions.rst) · Reviewed 2026-12-14 · blender.rigid_drop: primitive and mesh collision shapes; convex hull stable, triangle mesh slow and unstable
  **Limit** · Each mesh is one convex hull; mass is volume times density.
- [Animated body collision geometry has unapplied scale for the first frame](https://projects.blender.org/blender/blender/issues/109108) · Reviewed 2026-12-14 · blender.rigid_drop: non-unit scale gives wrong collision geometry at the first frame
  **Limit** · Each mesh is one convex hull; mass is volume times density.
- [Making a mosaic fly apart corner to corner](https://blender.stackexchange.com/questions/315614/making-a-mosaic-fly-apart-corner-to-corner) · Reviewed 2026-12-14 · blender.rigid_drop: a user's difficulty with physics settings for objects close together
  **Limit** · Each mesh is one convex hull; mass is volume times density.
