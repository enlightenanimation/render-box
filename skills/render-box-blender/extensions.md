# Blender extensions a call may name

For `extensions` on `blender.preview` and `blender.render` (see SKILL.md). At most 8 ids a call.

| id | Adds | Call from the script |
| --- | --- | --- |
| `stepped_animation` | Holds on twos, threes or fours from smooth keys | `bpy.ops.anim.stepped_bake(step=2)` on the selected objects; `anim.stepped_restore()` undoes it |
| `stop_motion_style_animator` | Stepped and noise curve modifiers | `bpy.ops.anim.stop_motion_apply()`, `anim.stop_motion_reset()` |
| `antlandscape` | Noise terrain, erosion, a slope map | `bpy.ops.mesh.landscape_add(subdivision_x=128, subdivision_y=128, random_seed=0)`, then `mesh.eroder()`, `mesh.ant_slope_map()` |
| `archimesh` | Rooms, doors, windows, stairs, roofs, shelves | `bpy.ops.mesh.archimesh_room()`, `mesh.archimesh_door()`, `mesh.archimesh_window()`, `mesh.archimesh_stairs()`, then `object.archimesh_cut_holes()` |
| `cycles_tooner` | Toon BSDF materials for Cycles and a hull outline | `bpy.ops.object.to_toon_converter()`, `object.add_toon_outline()` on the selected object |
| `freestyle_svg_exporter` | Freestyle lines as SVG | No operator: set `scene.render.use_freestyle = True` and `scene.svg_export.use_svg_export = True`, then render |
| `mat_baker` | A Principled material baked to a texture pack | `bpy.ops.mat_baker.export_pack()` |
| `vecbake` | A 3D view as SVG, animated SVG or Lottie | `bpy.ops.vecbake.export()`; `vecbake.analyze()` reports what will export |
| `crosshatch` | Hatched images from render passes | `bpy.ops.crosshatch.enable_passes()`, `crosshatch.set_exr_output()`, render, then `crosshatch.hatch_files(directory=..., files=[...])` |
| `curiomesh` | All-quad retopology with metrics | `bpy.ops.curiomesh.remesh(target_faces=8000)`, `curiomesh.compute_metrics()` |
| `blender_magicavoxel` | MagicaVoxel `.vox` files as meshes | `bpy.ops.import_scene.vox(filepath=..., voxel_size=0.1)` |
| `easy_clouds` | Cloud volumes | `bpy.ops.easyclouds.create_cloud()`, `easyclouds.create_layer()`, `easyclouds.create_sphere()` |
| `vrm` | VRM avatars in and out, humanoid bones and expressions kept | `bpy.ops.import_scene.vrm(filepath=...)`; `bpy.ops.export_scene.vrm(filepath=...)` with the armature selected. A model whose VRM licence forbids the use stops with the add-on's licence warning: honour it |
| `h_style_rbd_nodes` | Rigid-body destruction: Voronoi fracture with glue, one Bullet bake, and the result as Alembic, FBX bones or a vertex-animation texture | select a closed mesh, `bpy.ops.hrbd.setup(template="FRACTURE")` (`"PIECES"` for a model already modelled in pieces, glued where they touch), `hrbd.check_mesh()`, `hrbd.bake()`; then `hrbd.export_alembic(filepath="out/debris.abc")`, `hrbd.export_fbx(filepath="out/debris.fbx")` or `hrbd.export_vat(filepath="out/debris.json", basis="UNITY")`. Piece count, material and solver settings are inputs of the RBD nodes in the modifier's node group |
| `smear` | Smear frames from the animation: elongated in-betweens, multiple in-betweens, motion lines | set its panel's options on the scene, then `bpy.ops.scene.bake_deltas_and_trajectories()`; `scene.unbake_smear()` undoes it |
| `sequence_loader` | A mesh or particle file sequence another program wrote (one `.obj`, `.ply`, `.vtk`, `.vtu`, `.bgeo` or other meshio file a frame) swapped in frame by frame | `s = bpy.context.scene.BSEQ; s.use_relative = False; s.use_pattern = True; s.path = os.path.abspath("seq"); s.pattern = "frame_####.obj"; bpy.ops.sequence.load()`; then `bpy.ops.bseq.set_start_end_frames()` with the new object selected sets the scene's range to the files. Check: the rendered frame count equals the file count, and the object's bounds on the first and last frame match the files' |
| `flip_fluids_addon` | FLIP liquid with splash, pour and spread, baked to a mesh cache (built from source; GPU-tools image on amd64 only) | select each object, `bpy.ops.flip_fluid_operators.flip_fluid_add()`, then `obj.flip_fluid.object_type = 'TYPE_DOMAIN'` (one box) or `'TYPE_FLUID'`, `'TYPE_INFLOW'`, `'TYPE_OBSTACLE'`; `dprops = scene.flip_fluid.get_domain_properties()`, `dprops.simulation.resolution = 64`, `dprops.cache.cache_directory = <absolute folder>`; save the .blend, then `bpy.ops.flip_fluid_operators.bake_fluid_simulation_cmd()`; each frame's surface is `<cache>/bakefiles/<frame>.bobj`. Proved at bake: a 0.8 m block falls in a 2 m domain at resolution 40 and keeps its volume |

- All are GPL add-ons that run inside Blender only, pinned by version and hash when the image is made.
- `h_style_rbd_nodes` is the one measured when the image is made: a fractured 2 m cube must bake into at least two
  pieces that keep its volume within 5% and fall. Fracture only a closed, welded mesh (`hrbd.check_mesh()` reports open
  edges); give flat sheets thickness first. Bake before any export: the exports read the bake.
- Not yet verified: no call has run any of them on a hosted machine. Operator names were read in each archive;
  settings that live on scene properties were not all read, so print `dir()` of an operator's property group in a
  one-frame `blender.preview` before you rely on a setting.
- An id outside the table is refused at once. An image made before the set was added, or an extension that does not
  register, fails the call with `BLENDER_EXTENSION_UNAVAILABLE`; nothing renders without what the call asked for.
- A call with `extensions` renders one-shot. A session does not take `extensions`.
- Files an extension writes come back only when the script writes them under `out/` and the call has a free output
  slot for each.
- After `stepped_animation`, turn motion blur off for the stepped shots and leave the camera unstepped unless the
  brief asks for a fully handmade feel.
