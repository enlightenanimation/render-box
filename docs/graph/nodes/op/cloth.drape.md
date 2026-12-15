# cloth.drape

Render Box operation · `op:cloth.drape`

Simulates loose cloth (a cape, skirt, flag, curtain, tablecloth) with Blender's own solver on one mesh of a .blend and bakes it into the file.

- Source: ops.py (OPS['cloth.drape'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: cloth.drape, 布料垂坠模拟

## Guidance

Simulates loose cloth (a cape, skirt, flag, curtain, tablecloth) with Blender's own solver on one mesh of a .blend and bakes it into the file. cloth is the object's name; colliders, up to 16 object names, get a Collision modifier; pin_group is a vertex group that holds the cloth; preset sets mass and stiffness (silk, cotton the default, denim, leather, rubber); quality is solver steps a frame (default 8; raise it first when cloth passes through itself); self_collision defaults to true; frame_start and frame_end default to the scene's range. Object and group names here are letters, digits, _ and -. Writes out/<name>.blend with the baked cache, to render with blender.render, and out/measures.json (render.cloth_measures.v1: per frame the longest edge over its rest length and the mean vertex speed; max_stretch; end_speed_m_s, near 0 when the cloth has settled). Stretch is measured only when no later modifier changes the mesh's edges. Fails CLOTH_EXPLODED (an edge over 3 times its rest length, or a vertex not finite), CLOTH_OBJECT, CLOTH_COLLIDER, CLOTH_PIN_GROUP, CLOTH_RANGE. Pins and contact: pin_top (0 to 0.5) pins the top share of the cloth's height in a group it makes, named pin_top (send it or pin_group, not both); pin_stiffness (0 to 50) is how hard pins pull back; collider_thickness (metres, outer distance the cloth keeps from each collider) and collider_friction (0 to 80) set every collider's Collision settings. The report adds pinned_vertices. Not yet run on a hosted machine. Garments sewn onto a body and fast contact are beyond this solver. preset hair is hair cards (a mesh of strips) pinned at their roots. loop (frames of one cycle of the body's motion) makes the cloth or hair loop: every action is set to repeat, the solver runs loop_warm cycles (default 1) and one more plus a blend of a quarter cycle (at most 12 frames), the frames after the cycle ease into its start, and the cloth plays out/<name>_loop.pc2 round and round through a Mesh Cache that replaces the modifiers up to the cloth; the report's loop gives each action's length (it should equal loop) and seam_jump, the last-to-first move over the mean frame step, near 1 when the seam is invisible. solver shell is a thin shell for paper and card (preset paper, the default here, or card; worker/cloth_shell.py, NumPy): edges keep their length, each pair of triangles keeps its fold angle, and a fold past the material's yield stays as a crease; pushed 2 mm out of every collider each step, with no self-collision, up to 6,000 vertices (CLOTH_SHELL_TOO_DENSE); it plays out/<name>_shell.pc2 and reports creased_stencils. fit_to names a body mesh the cloth object is fitted to before anything else: every vertex inside the body or nearer than fit_offset (default 4 mm for fit garment, 10 mm for fit armour) moves out along the body's normal, the moves smoothed over the piece's edges. A garment then drapes with the body as a collider; armour (a suit, plates, a helmet) is not simulated: it takes the bone weights of the nearest body polygon and follows the body's armature, written as out/<name>.blend and out/<name>.glb. The report's fit gives inside_before, inside_after, max_move_m, mean_gap_m and, for armour, bones_used and unweighted_vertices. Fails CLOTH_FIT_BODY, CLOTH_FIT_NO_RIG (the body has no Armature modifier), CLOTH_SHELL_PRESET. Pose the figure in a few frames before trusting armour: rigid plates bend where the body bends. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for Blender cloth baked into a .blend for rendering. Not for judged XPBD sheets or ropes: use cloth.sim.

## Choice

- Best for: Blender cloth baked into a .blend for rendering
- Not for: judged XPBD sheets or ropes
- Instead: `cloth.sim`
- Costs: cpu on cpu, start 45.0 s, 1 s per frame (estimate)
- Limits: colliders, up to 16 object names, get a Collision modifier; every action is set to repeat, the solver runs loop_warm cycles (default 1) and one more plus a blend of a quarter cycle (at most 12 frames); pc2 round and round through a Mesh Cache that replaces the modifiers up to the cloth; wall 3600 s
- Evidence (best_for, row): ops.py OPS['cloth.drape'] guidance
- Evidence (costs, estimate): design estimate: Blender's cloth solver at quality 8 on about 10,000 vertices on 16 cores, then each frame's edges measured in Python; not yet measured
- Evidence (limits, row): ops.py OPS['cloth.drape'] params and guidance
- Evidence (instead, row): ops.py OPS['cloth.sim'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row cloth.drape: writes out/measures.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row cloth.drape: its guidance names Blender
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row cloth.drape: its guidance names numpy

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Cloth drape and reveal](../style/abstract-3d-motion-design--cloth-drape-and-reveal.md) (`style:abstract-3d-motion-design/cloth-drape-and-reveal`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: Cloth simulation](https://docs.blender.org/manual/en/latest/physics/cloth/index.html) · Reviewed 2026-12-13 · cloth.drape runs Blender's cloth solver on one mesh, with Collision modifiers on the named colliders and a pin group, and bakes the result into the file.
  **Limit** · The solver is not a garment tool: quality steps and collision distance decide whether cloth passes through itself or a collider, and a baked result has to be looked at, not assumed.
