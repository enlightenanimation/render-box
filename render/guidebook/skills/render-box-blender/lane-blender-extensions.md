# Lane: Blender extensions

## Today

`extensions` on `blender.preview` and `blender.render` enables up to 8 of the twelve pinned extensions before the
script runs: `extensions.md` lists each with what it adds and its operators. Not yet verified: no image carries the
set until the next one is made, and until then a call naming one fails `BLENDER_EXTENSION_UNAVAILABLE`.

## Not available yet

Read from the extensions site's listing, GPL, no network permission; each still needs its operators read and a
background-mode test: `sapling_tree_gen`, `scatter_objects`, `erosion_terrain_extension`, `dynamic_sky`,
`sprite_sheet_generator`, `isometric_scene_setup`, `geo_bake_batch`, `bake_instance_animation`, `attrio_csv`,
`spreadsheet_import`, `node_to_python`, `tree_clipper`, `maze_generator`, `wfc_3d_generator`, `voxel_lite`,
`brushstroke_tools`. Until then: write the same result in your own script (`recipes.md`, `looks.md`, and the
geometry nodes page of `render-box-procedural`).

## Guide notes

A script cannot install an extension: the machines have no route to the extensions site. An extension that is only
panels, keymaps or modal tools does nothing in background mode.
