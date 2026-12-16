# Generated scenes, line art and simulation recipes

- **Rooms, landscapes and block worlds.** `procgen.room` builds walls, door and window openings, floor, ceiling and
  cabinets from a plan; `procgen.terrain` erodes fractal noise and scatters trees and rocks (their places in
  `out/scatter.json`, to swap for library models); `procgen.blocks` stacks cubes from rows of height digits for
  isometric dioramas, buildings and icon kits. Each writes a GLB with vertex colours: import it in the scene script
  and render with `blender.render`.
- **Line drawings.** `blender.lineart_svg` exports what the scene camera sees as SVG paths through Line Art (no
  extension): plans, plotter art and engraving contours. Tone comes from `image.hatch` or `image.streamlines` on a
  render of the same frame.
- **Liquid you can render.** `liquid.surface` turns `particles.batch` or `physics.run` particles into an OBJ
  sequence: `mode: "surface"` (marching cubes) for a skin, `mode: "voxels"` for chunky cubes.
- **Smoke.** Mantaflow is inside Blender: in the scene script add a smoke domain and a flow emitter
  (`bpy.ops.object.quick_smoke()` on the emitter), bake it with `bpy.ops.fluid.bake_all()`, and render the range
  with `blender.render`. For a limited-palette or noir look, put `image.palette_lut` on the frames.
- **A loop.** Simulate the length you need plus an overlap of a second, render it all with `blender.render`, then
  join the last second onto the first with `video.transition` (`transition: "dissolve"`) and cut to length with
  `ffmpeg.run`; check the seam with `measure.cuts`.
- **A 3D element on footage.** `video.camera_solve` the plate, render the element with a shadow catcher and a
  transparent film in `blender.render`, keep its alpha with `video.alpha`, lay it over the plate with `ffmpeg.run`
  (`overlay`), match its grade with `video.grade_match`, and match grain with `measure.grain` and `image.film_look`.
