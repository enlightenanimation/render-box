# face.shapes_from_template

Render Box operation · `op:face.shapes_from_template`

Carries a template head's shape keys onto another head in the image's Blender.

- Source: ops.py (OPS['face.shapes_from_template'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: face.shapes_from_template, 脸部形态键迁移

## Guidance

Carries a template head's shape keys onto another head in the image's Blender. template is a file whose mesh with the most shape keys is the source (a human.build head carries the 52 ARKit keys under face.from_audio's names; at most 128 keys); target is the head to receive them (its mesh with the most vertices). Both are .blend, .glb, .gltf, .fbx or .obj. The two heads' bounding boxes are laid over each other, each target vertex takes the move of the nearest template vertex, scaled to the target's size and by strength (0 to 2, default 1). So the heads must face the same way in the same neutral pose, and each file should hold the head alone: a body, hair or a hat in either file shifts the boxes. Teeth, tongue and eyes that are separate meshes get nothing. Writes out/<name>.blend, out/<name>.glb and out/report.json (render.face_shapes.v1: per key, the vertices it moves more than half a percent of the head's height and the largest move in metres). A key that moves no template vertex past that is named in still_in_template and not added. Fails FACE_KEYS_EMPTY when the target takes less than half a key's own move, FACE_TEMPLATE_NO_KEYS, FACE_KEY_EXISTS (the target already has a key of that name), FACE_NO_MESH, FACE_TOO_MANY_KEYS. Not yet run on a hosted machine. Render each key at 1 before trusting it: nearest-point transfer smears where the lips meet. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for carrying shape keys from a template head. Not for 2D puppets: use puppet.from_layers.

## Choice

- Best for: carrying shape keys from a template head
- Not for: 2D puppets
- Instead: `puppet.from_layers`
- Costs: cpu on cpu, start 45.0 s, 30 s per call (estimate)
- Limits: at most 128 keys); wall 900 s
- Evidence (best_for, row): ops.py OPS['face.shapes_from_template'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, two heads read, a nearest-point search for each target vertex and up to 128 keys written in Python; not yet measured
- Evidence (limits, row): ops.py OPS['face.shapes_from_template'] params and guidance
- Evidence (instead, row): ops.py OPS['puppet.from_layers'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row face.shapes_from_template: its guidance names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row face.shapes_from_template: its guidance names boxes

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: Shape keys](https://docs.blender.org/manual/en/latest/animation/shape_keys/index.html) · Reviewed 2026-12-13 · face.shapes_from_template writes shape keys on the target head, each one the move of the nearest template vertex scaled to the target.
  **Limit** · Nearest-vertex transfer follows position, not anatomy. Heads of different proportion or topology get keys that need a look at each shape, and lips that touch can take each other's moves.
