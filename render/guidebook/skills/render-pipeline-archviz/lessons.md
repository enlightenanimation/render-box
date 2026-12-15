# Lessons

Kept from reading and from earlier archviz work in this repository. Each names where it came from (SOURCES.md).

- Furniture placed before the view is decided costs a re-dress per camera: lock cameras first (imeshh tutorial).
- Tilted verticals are the first thing a client sees; use lens shift, not tilt (VDCI, Columbia GSAPP camera module).
- A lens so wide the room inflates looks cheap; start interiors at 16 to 20 mm and stop widening there (VDCI).
- A dark mood render disappoints a client who expected a bright room: agree the hour and exposure at intake (imeshh).
- 8K textures do not make realism; light and framing do (imeshh).
- Read exposure on a waveform, 0 to 100 for SDR, so blacks are not crushed and windows not clipped (frame.io).
- Correct proportions in the rooms file, never in the mesh: the rooms file is what every check reads (ours).
- Two sources disagree on interior lenses (16 to 20 mm against 24 to 35 mm usual): take the narrower lens the room
  allows and widen only to fit it (VDCI; open archviz skill).
- A lamp in the shot needs a dark world (strength about 0.1 to 0.2), a weak fill, and at least 16 light bounces, or
  its light never leaves the shade (open Blender lighting skill, practical-light recipe).
- Rendering from each reference photo's own solved camera gives a photo-against-render pair for review (OpenHouse 3D).
- Nothing in this kind skill was rendered before its proof; sample counts and exposure limits are starting values.
- From practitioners (14 Dec): log every reference with its room, direction, lens and rights, and keep each dimension's
  source and confidence; measure one real anchor (a door, a stated size) and never invent an exact figure.
- Keep one plan file that makes both the plan drawing and the model; plan checks (overlaps, door swings, clearances)
  pass before anything renders, and a client change goes through that file, never into the render.
- Strip a construction model to what is seen (no services, no structure behind finishes) before import.
- Dress in order: large props, then light on a clay override, then materials and small props; check contact shadows,
  since objects hovering just off a surface are the usual fault, and keep planting from competing with the building.
- Judge base colour under neutral light and roughness on its own; small roughness variation and cloth wrinkles do more
  for realism than samples.
- Balance inside against outside: a lit interior needs a brighter window view; a few coves or downlights, never large
  emissive panels flooding the room.
- Sample the camera at the delivery frame rate and check its turning speed as well as its travel speed; turn on an
  arc, never pivot in place. An automatic walk catches collisions, not framing, so read frame sheets too.
- Walkthrough flicker comes mostly from the denoiser: measure it between neighbouring frames (a `sandbox.run`
  difference; no op measures it yet) before raising samples. Render a few test frames to price a long job first.
- Grade lightly; heavy contrast, saturation and foliage pull the eye off the building. Compare native and denoised
  frames for ghost edges.
- A note like "more realistic" changes nothing; a per-shot list of differences does.
- Proof (farm, 14 Dec): `image.perspective` on a plain white room still found 2 edges and refused; the model's edges
  projected through the shot camera read the camera's roll and pitch exactly. `blender.check` names a mesh's size
  `dims`, and `measure.grade` reports clipping as percent under `clipped.white`.
