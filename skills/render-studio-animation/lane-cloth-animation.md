# Lane: cloth animation: what Render Box does today, and what is not available yet

Covers garments on moving characters, loose cloth (flags, curtains, capes, tablecloths), soft shells that squeeze and inflate, and the making of garments as sewing patterns.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `blender.render`, `blender.preview` | A script can add Blender's Cloth and Collision modifiers and bake them before rendering. | No taught recipe; the built-in solver passes through itself in layered or tight clothing, and through fast-moving bodies. |
| `hair.batch` | XPBD strands on a GPU with Warp. | Strands only. It shows the pattern a cloth operation would follow (rows, measures, a state hash). |
| `human.build`, `motion.match`, `motion.retarget` | An open human figure and motion on it: the body a garment would be worn on. | The figure comes without simulated clothes. |
| `physics.run`, `physics.batch` | MuJoCo has a simple cloth-like composite. | Not garment quality; no sewing, no fabric presets. |
| `particles.batch` | MPM fluid. | No sheets or shells. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **ZOZO contact solver (ppf-contact-solver)** (Apache-2.0 solver (its Blender add-on is GPL-3.0-or-later, usable inside Blender); none): Cloth, shells and rods in tight contact with no pass-through; layered garments; sewing by stitches; pins. Proposed as: New operation `cloth.run`. Size: Docker image about 1 GB; no weights. Spec `zozo-contact-solver`.
- **Blender cloth modifier through bpy** (GPL-2.0-or-later inside Blender; none): Capes, skirts, flags, curtains with no new code. Proposed as: Skill recipe. Size: none. Spec `cloth-blender-modifier-through-bpy`.
- **Newton cloth solvers (Style3D, VBD, XPBD)** (Apache-2.0; none): Many rows of one garment with different fabric values on the Warp stack already shipped. Proposed as: Wider operation (a cloth sibling of `hair.batch`). Size: in image family. Spec `cloth-batch-newton-solvers`.

Found and licence-clear, with no spec written yet:

- **NeDO (Neural Deformable Optimizer)** (Apache-2.0; checkpoint in the same Apache repository, under 2 MB, but trained with the SMPL body model (read); tiny): A learned solver for single-layer garments on human motion; fast. No spec yet.
- **libuipc** (Apache-2.0; none; pip): An alternative contact solver with a plain pip wheel. No spec yet.
- **Devil Designer** (GPL-3.0-or-later inside Blender; none; small): Pattern drafting and drape inside Blender. No spec yet.
- **Unravel and Origa (Blender extensions)** (GPL-3.0-or-later inside Blender; none; small): Worn and torn cloth; folded and crumpled paper. No spec yet.
- **Mesh2Rig** (GPL-3.0-or-later inside Blender; none; small): Bakes a cloth vertex cache onto bones so a game engine can play it. No spec yet.
- **tinyNeDO** (Apache-2.0; weights in repository; 22 KB network): Cloth and soft bodies in a page at 60 fps. No spec yet.
- **Gaia** (Apache-2.0; none; -): Reference code for vertex block descent. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### arjun988/blender-skills/.claude/skills/cloth-sim (MIT; copies in huytran1120/vie-agentic-skills and sickn33/agentic-awesome-skills)

The order of work and the names a garment needs, which this skill states only as solver settings.
- Order: quad garment mesh → vertex groups → Cloth modifier → colliders → **pre-roll settle** → simulate → art-direct fixes → bake → clean up → export.
- Mesh: quads, even density where it folds, no long thin triangles, scale applied, garment separate from the body collider. Collide against a simplified body, not the render mesh.
- Vertex groups by role: a pin group (waist, shoulders, collar), an optional no-collide group, a stiff group for belts and seams.
- Starting values (Cloth `quality` steps / time scale / bending): soft dress 8 to 12 / 1.0 / low; stiff coat 5 to 8 / 1.0 / higher; flag or cape 8 to 10 / 1.0 to 1.5 / low to mid. Tune mass and air viscosity to scale.
- Bake target by use: shape keys for a few poses or a game; Alembic or USD cache for a film shot; armature weights when it becomes deform-only.
- Never simulate on a dense sculpt mesh; never skip the pre-roll (the cloth starts mid-air or explodes).
Agent loop: **write source** (the order), **add complexity** (settle first, then motion, then fixes), **judge** (no frame-1 explosion: bounding box growth between frames 1 and 2 stays small).
Does not transfer: MCP tool names; the pack's reference files were not read.
