# Rigs, face shapes, mouth shapes and cloth

Four small operations. None has run on a hosted machine yet (not yet verified): look at each result before building
on it. Every one writes a report; a call that cannot give a usable result fails under a named code.

## `rig.auto`: a control rig from a template

`{"op": "rig.auto", "inputs": ["hero.glb"], "params": {"mesh": "hero.glb", "template": "human", "bind": "auto"}}`

- It scales one of Rigify's templates (`human` with face and fingers, `basic_human`, `basic_quadruped`) to the
  model's height, generates the rig and binds every mesh with automatic weights (envelope weights if those leave a
  vertex with none).
- The model must stand along Z, hold no armature, and be in a T or A pose with ordinary proportions. The template's
  bones are not moved to the model's joints. For a stylized figure, open `out/<name>.blend` in a `blender.render`
  script, move the kept `metarig`'s bones in edit mode, and generate again there.
- `out/report.json` gives `unweighted_vertices` by mesh and the bind used. `RIG_UNWEIGHTED` means the template does
  not sit inside the model: check pose, scale and up axis.
- Weights that exist are not weights that bend well. Render five stress poses (arms up, arms forward, squat, twist,
  head turn) before animating.
- A `human.build` figure already has a rig: do not send it here.

## `face.shapes_from_template`: shape keys for a head that has none

`{"op": "face.shapes_from_template", "inputs": ["head.glb", "donor.blend"], "params": {"target": "head.glb", "template": "donor.blend"}}`

- The donor is any head with shape keys; a `human.build` head carries the 52 ARKit keys under `face.from_audio`'s
  names, so a head that receives them plays that operation's `face.json`.
- Send heads alone, facing the same way, mouths closed, eyes open. The two bounding boxes are laid over each other,
  so hair, a hat or a body in either file shifts everything.
- Teeth, tongue and eyes that are separate meshes get no keys. `strength` (0 to 2) scales every key.
- Render each key at 1 (a sheet with `image.sheet`) before use: lips that touch in the neutral pose can smear.

## `face.visemes`: mouth shapes from a transcript

`audio.transcribe` first, then
`{"op": "face.visemes", "inputs": ["transcript.json"], "params": {"transcript": "transcript.json", "fps": 24}}`

- It reads spelling, not sound: nine shapes (A closed, B teeth, C open, D wide, E rounded, F puckered, G lip on
  teeth, H tongue up, X rest), cartoon accuracy, English. `shapes: 6` for a six-mouth sprite set.
- `out/frames.json` is the shape at each frame, for a 2D mouth swap. `out/face.json` plays in `puppet.render` and
  keys in Blender like `face.from_audio`'s file.
- For a realistic face use `face.from_audio`. Fix the transcript first if a word is wrong: the mouth follows it.

## `cloth.drape`: loose cloth with Blender's solver

`{"op": "cloth.drape", "inputs": ["scene.blend"], "params": {"blend": "scene.blend", "cloth": "Cape", "colliders": ["Body"], "pin_group": "pin", "preset": "cotton", "frame_start": 1, "frame_end": 96}}`

- For capes, skirts, flags, curtains and tablecloths. The result, `out/<name>.blend`, carries the baked cache: render
  it with `blender.render`, any range, on any number of machines.
- Read `out/measures.json`: `max_stretch` near 1 is cloth, over 1.5 is rubber (raise `quality` or stiffen the
  preset); `end_speed_m_s` near 0 means it settled. `CLOTH_EXPLODED` fails the call.
- Give the cloth 20 to 50 frames before the shot to settle from its modelled shape, and start the cache there.
- Name objects and the pin group with letters, digits, `_` and `-`.
- Not for garments sewn onto a body or fast contact. `recipes.bake_cloth` does the same inside your own script.

## `rig.spring`: spring bones baked onto a 3D rig

`{"op": "rig.spring", "inputs": ["fox.blend", "tail.json"], "params": {"blend": "fox.blend", "chains": "tail.json"}}`

- The chains file (`render.spring_bones.v1`) lists each chain's bones root first (each the child of the one before)
  with `stiffness`, `damping`, `gravity` and `drag`. Tails, hair, ears, straps and a cape's strips lag behind the
  animated parent, swing past it and settle; every frame's rotation is keyed, so the GLB carries it.
- Animate the body first (`motion.retarget`, keys in a `blender.render` script), then bake the springs last. The
  report gives each chain's tip lag and whether it settled; look at the clip in motion. Not yet run on a hosted machine.

## `rig.build`: any rig a script writes

`{"op": "rig.build", "inputs": ["crab.glb", "crab_rig.json"], "params": {"mesh": "crab.glb", "spec": "crab_rig.json"}}`

- The spec (`render.rig_spec.v1`) names every bone (head, tail, `roll_deg`, `parent`, `connect`, `deform`), the
  constraints that make controls (`IK` with `chain`, `DAMPED_TRACK`, `COPY_ROTATION`, `COPY_LOCATION`, `STRETCH_TO`;
  limits go in a `blender.render` script), and `bind`: `auto`, `envelope`, `weights` (vertex by vertex, per mesh) or `none`.
- Use it where `rig.auto`'s Rigify templates do not fit: creatures, props, machines, stylized figures.
- Fails `RIG_SPEC` before Blender touches the model when a name repeats, a parent is unknown or loops, or a weight
  names a bone that does not deform. Not yet verified on a hosted machine.

## Pins and contact on `cloth.drape`

- `pin_top: 0.1` pins the top tenth of the cloth's height in a group it makes (`pin_top`); send it or `pin_group`.
- `pin_stiffness` (0 to 50) is how hard pins pull back; `collider_thickness` (metres) and `collider_friction` (0 to
  80) go onto every collider's Collision settings. The report's `pinned_vertices` says how many vertices hold.

## `model.sprite_sheet`, `kit.isometric`, `nodes.build`

`{"op": "model.sprite_sheet", "inputs": ["hero.glb"], "params": {"mesh": "hero.glb", "ppm": 64, "projection": "isometric", "angles": 8, "frame_start": 1, "frame_end": 12}}`

- One `ppm` for a whole game keeps every sheet on one grid: the cell is the model's bounding sphere at that scale,
  so it never changes size between views or frames. A side view's drawn height is measured (`SPRITE_SCALE`).
- `kit.isometric` builds floor, wall, wall_door, wall_window, corner, roof and stairs on `unit`-metre tiles and draws
  each from the same camera, anchored at the tile's centre; restyle the kept `kit.blend` in `blender.render`.
- `nodes.build` takes trees as data (`render.node_tree.v1`) and returns `out/nodes.py`, plain Python with no add-on
  that a `blender.render` script can run; send `blend` alone to turn a file's trees into Python.
- All three not yet verified on a hosted machine.
