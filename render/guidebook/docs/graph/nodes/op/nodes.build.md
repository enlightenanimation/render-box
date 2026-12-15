# nodes.build

Render Box operation · `op:nodes.build`

Node trees as plain Python, with no add-on.

- Source: ops.py (OPS['nodes.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: nodes.build, 节点树代码构建

## Guidance

Node trees as plain Python, with no add-on. spec is a JSON file (render.node_tree.v1): trees, 1 to 32, each name, kind (shader, geometry or compositor), attach (a mesh object, or for a compositor tree the scene), interface (a geometry or compositor group's sockets: name, in_out INPUT or OUTPUT, socket_type), nodes (1 to 400: name, type as Blender's node type name such as ShaderNodeBsdfPrincipled or GeometryNodeMeshGrid, location, props, inputs by socket name or #index) and links ([from node, output, to node, input]). The spec becomes Python, that Python builds the trees in blend (or a new file), and the built trees are read back: any node, value or link the readback lacks fails the call NODES_READBACK. With blend alone, its trees are read and written out as Python. Writes out/nodes.py (runs inside any blender.render script), out/nodes.json (the trees as built, render.node_tree.v1), out/<name>.blend and out/report.json. Fails NODES_SPEC (an unknown kind, a node type the kind does not take, a repeated name, a link to an undeclared node), NODES_BUILD (Blender refused a type, socket or value), NODES_ATTACH. Not yet run on a hosted machine. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for Blender node trees from JSON. Not for tileable materials as pictures: use material.synth.

## Choice

- Best for: Blender node trees from JSON
- Not for: tileable materials as pictures
- Instead: `material.synth`
- Costs: cpu on cpu, start 45.0 s, 10 s per call (estimate)
- Limits: trees, 1 to 32, each name, kind (shader, geometry or compositor), attach (a mesh object, or for a compositor tree the scene), interface (a g; name, in_out INPUT or OUTPUT, socket_type), nodes (1 to 400; Fails NODES_SPEC (an unknown kind, a node type the kind does not take, a repeated name, a link to an undeclared node), NODES_BUILD (Blender ; wall 600 s
- Evidence (best_for, row): ops.py OPS['nodes.build'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, a few hundred nodes made and read back in Python, a .blend saved; not yet measured
- Evidence (limits, row): ops.py OPS['nodes.build'] params and guidance
- Evidence (instead, row): ops.py OPS['material.synth'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row nodes.build: writes out/nodes.json
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row nodes.build: its guidance names Blender

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Python API: NodeTree](https://docs.blender.org/api/current/bpy.types.NodeTree.html) · Reviewed 2026-12-14 · nodes.build writes Python that makes nodes and links through NodeTree.nodes.new and NodeTree.links.new, then reads the tree back.
  **Limit** · Node type and socket names change between Blender versions; the readback catches a name the pinned Blender refuses, but a spec written for another version may need renaming.
