# Writing a script that runs in background Blender

`blender.preview` and `blender.render` run your script with no window. These rules keep it from failing there, or
from finishing "successfully" with a wrong scene. Names were checked against the Blender 5.3 source.

## Rules for background mode

- Write through data, not operators: `bpy.data`, `bmesh`, `mesh.attributes`, `foreach_get` and `foreach_set`. Many
  `bpy.ops` operators need a 3D View, which background mode does not have, and an operator in a loop is slow.
- When an operator is the only way, run it inside `bpy.context.temp_override(...)` and stop unless it returns
  `{'FINISHED'}`.
- Find nodes by `type`, never by `name`: default names change with the interface language.
- Never rely on default object names (`Cube.001`). Name what you make and look it up by that name.
- Never keep a Python reference across a modifier apply or a removal: collect names first, then look them up again.
- Evaluated geometry: `obj.evaluated_get(depsgraph).to_mesh()`, and always `to_mesh_clear()` after. Call
  `view_layer.update()` before you read `matrix_world`.
- An enum's allowed values are in `bl_rna.properties["<name>"].enum_items`. Lists Blender fills at run time (view
  transform, look) under-report there: assign inside `try/except TypeError` and read the message, which lists them.
- 1 unit is 1 metre. Apply rotation and scale before bevels, distance-based modifiers, physics, baking and export.
- A raised exception fails the call; do not catch one to "keep going".

## Leave a result file

End the script by writing a small JSON file beside the frames, for example `out/result.json`: object and face counts,
world-space bounds of the subject, the engine and samples used, and a list of warnings. Judge from that file and
from the frames; never from the log. Exit code 0 only means the script did not raise.

## Audit before a long render

`blender.check` answers most of this for a `.blend`. In a script that builds its scene, check the same things
yourself and put failures in the result file:

- nothing buried or floating: each object's evaluated world-space bounds against the floor height;
- nothing overlapping that should not: `mathutils.bvhtree.BVHTree.FromObject` on both objects, then `overlap`;
- the subject is in frame: `bpy_extras.object_utils.world_to_camera_view` on its bounds corners, each inside 0 to 1;
- normal, roughness and other data maps have `image.colorspace_settings.name = "Non-Color"`;
- no unapplied or negative scale, no missing image, no object left at a default name.

Origins that save work later: a prop at its bottom centre on Z = 0, a character at the world origin between the
feet, a door at its hinge. One collection per asset.

## Samples to start from

Preview at `samples` 64 and half size; a kept final at 256 to 512 with `denoise`; a product still at 1024 with a
transparent film. Interiors need at least 4 diffuse bounces (`scene.cycles.diffuse_bounces`), glass 8 or more
transmission bounces. Use the preview numbers for every iteration and the final numbers only for the state you keep.
