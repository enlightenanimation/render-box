# Blender script recipes

For `blender.preview` and `blender.render`. Each is your own script's work: no operation does it for you. The
functions are in [`recipes.py`](https://github.com/enlightenanimation/render-box-blender/blob/main/skills/render-box-blender/recipes.py),
which runs inside Blender; its first lines show how to send and import it.

Not yet verified: nothing here has been rendered on a hosted machine. Property names were read in the Blender 5.3
source; node names are the ones the node menu shows. Preview one frame before a long range.

## Turnaround of a model

`recipes.turnaround(scene, frames=48)`, then one call with `frame_start: 1, frame_end: 48`. The camera turns once
around the centre at an even speed and the range loops. Set `scene.render.film_transparent = True` for frames with
alpha.

## Sprite frames at a fixed scale

`recipes.sprite_camera(scene, pixels_per_unit=32, size_units=4.0)` makes the camera orthographic and the frame square
(128 px here; `recipes.sprite_cell(32, 4.0)` gives the number alone), so every direction and action has the same
pixels per unit.

- Directions: `recipes.turnaround(scene, frames=8)` gives 8 yaws; tilt the camera 30 degrees down for a top-down game.
- Keep the pivot fixed for every direction and action, so the sprite does not slide between frames.
- Pack the frames into a sheet with `ffmpeg.run` and its `tile` filter (`tile=8x1` for 8 directions in a row).
  `image.sheet` is a contact sheet for looking, with borders and labels: not a sprite sheet.
- Hard alpha and a fixed palette for pixel art: `image.pixel_clean` on the frames.

## Cloth with Blender's own solver

`recipes.bake_cloth(scene, flag, colliders=[pole], start=1, end=96, pin_group="pin")`.

- It bakes in the script. A range longer than 24 frames is split across machines, and each machine runs the script
  again: without the bake, an item that starts at frame 49 would render unsimulated cloth. The bake costs its time
  on every item, so keep the cache range as short as the shot.
- Raise `quality` before anything else when the cloth passes through itself. Put Subdivision after the Cloth
  modifier, not before.
- The same solver on both engines.

## A liquid surface from particle positions

For points a simulation wrote (positions a frame), not for Mantaflow, whose surface `liquid: true` already bakes.

1. Read one frame's positions in the script and call `recipes.points_mesh(scene, "spray", points)`.
2. Add a Geometry Nodes modifier: Mesh to Points, then Points to Volume (radius about 1.5 times the particle
   spacing, voxel size about half the spacing), then Volume to Mesh, then Set Shade Smooth.
3. For an animation, a frame handler in the script swaps in each frame's positions; like the cloth bake, it runs on
   every item's machine.
4. Glass BSDF with IOR 1.33 in Cycles; give the liquid a floor to rest on, or its underside shows.

A radius under the spacing leaves holes; a voxel size above the radius makes blobs. Check one frame at the densest
moment.

## Particles as voxel cubes

The same `recipes.points_mesh`, then Geometry Nodes: Set Position with the position snapped (Vector Math, Snap, the
cube size), Mesh to Points, Merge by Distance (points that share a cell become one), Instance on Points with a Cube
of the same size, Realize Instances. Shade it flat.
