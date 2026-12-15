# real2sim.mjcf

Render Box operation · `op:real2sim.mjcf`

Assembles reconstructed parts into one MuJoCo scene with each moving part's joint fitted from how it moved between captures (NumPy; Open3D surfaces point clouds), on CPU.

- Source: ops.py (OPS['real2sim.mjcf'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: articulated scene from scan, joint axis estimation, real2sim.mjcf, scan to mjcf, 铰接场景重建

## Guidance

Assembles reconstructed parts into one MuJoCo scene with each moving part's joint fitted from how it moved between captures (NumPy; Open3D surfaces point clouds), on CPU. parts lists the part files (.obj meshes, or .ply meshes or point clouds: real2sim.reconstruct's reference/objects/<name>.ply) in world coordinates of the first captured state; scene is a .json {parts: [{name, file, parent, poses, joint, density, mass}], ground}: poses are 4x4 transforms (16 numbers) taking the part from the first state to each later one, real2sim.fit_pose's transform for the part between two captures (a drawer pulled, a door opened); joint auto (a child's default) fits a hinge when the part turns past 2 degrees relative to its parent (axis, axis point by least squares over every state, range the angles seen), else a slide past 5 mm (axis the motion's principal direction, range the distances seen), else fixed; hinge, slide, fixed or free (a loose root object) force the type. A point cloud is surfaced by screened Poisson and reduced to triangles (20,000). Writes out/scene.xml (bodies nested by parent, one mesh geom each, collided by its convex hull, mass from density (500 kg/m3) or mass, a ground plane under the lowest point unless ground is false), out/meshes/<name>.obj, out/scene.json (each joint's axis, point, range and residual: a hinge's slip along and off its axis, a slide's motion off its axis; each part's volume) and out/report.json. Then physics.run on scene.xml, mesh.collision_set for a concave part and measure.xray against the reconstruction. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for reconstructed parts into a jointed MuJoCo scene. Not for CAD assemblies: use assembly.mjcf.

## Choice

- Best for: reconstructed parts into a jointed MuJoCo scene
- Not for: CAD assemblies
- Instead: `assembly.mjcf`
- Costs: cpu on cpu, start 45.0 s, 20.0 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['real2sim.mjcf'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a Poisson surface of a part's points at depth 8 takes a few seconds in Open3D; a mesh part, the joint fit and the XML take wel
- Evidence (limits, row): ops.py OPS['real2sim.mjcf'] params and guidance
- Evidence (instead, row): ops.py OPS['assembly.mjcf'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row real2sim.mjcf: writes out/scene.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row real2sim.mjcf: its guidance names mujoco
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row real2sim.mjcf: its guidance names numpy
- uses [open3d](../tool/open3d.md) (`tool:open3d`): ops.py row real2sim.mjcf: its guidance names open3d

## Linked from

- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Sturm, Stachniss and Burgard, A probabilistic framework for learning kinematic models of articulated objects (2011)](https://doi.org/10.1613/jair.3229) · Reviewed 2026-12-14 · Fitting a revolute or prismatic model to a part's observed relative poses and keeping the better one is the method real2sim.mjcf's joint fit follows.
  **Limit** · Two captured states fit one degree of freedom per part; a part that both turns and slides (a screw) is fitted as the larger motion and its residual shows the rest.
- [Kazhdan and Hoppe, Screened Poisson surface reconstruction (2013)](https://doi.org/10.1145/2487228.2487237) · Reviewed 2026-12-14 · The surface real2sim.mjcf builds over a part's point cloud before it becomes a mesh geom.
  **Limit** · Poisson closes holes with a smooth guess: a part seen from one side gets an invented back.
