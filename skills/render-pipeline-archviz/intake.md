# Archviz stage 1: intake

The kind owns this stage: no studio stage skill reads drawings.

**For.** Every later check compares against numbers taken here, so intake turns drawings into data, never into a
mesh. **Takes.** Plans, sections and elevations (image, PDF or CAD), a room-size list or a description; the brief:
audience (client, buyer, planning board), the views wanted, the hour and season, the style.

**Makes.**
1. The rooms file: walls as segments with thickness and height, openings with sill and head heights, room names,
   all in metres.
2. The view list: each still (position, lens, target) and the route as ordered waypoints with seconds per leg.
3. The assumptions list: every dimension that was not on the drawings, with the value used and why.
4. The material and furniture schedule: floor, walls, ceiling, joinery, key furniture, each with colour and finish.

**Operations.** Draw the traced rooms file back as SVG and rasterise it with `svg.render`; compare it with the
supplied plan with `measure.visual` (same framing, same scale).

**Check that ends it.** The drawn-back plan overlays the source plan; every room has two dimensions; the
assumptions list is shown to the person before modelling.

**World holds.** The rooms file, view list, schedule and assumptions list as source; the supplied plan under assets.

**Usual failures.** Tracing walls by eye with no overlay. An overall dimension guessed and never written down. A view
list that names rooms but no camera height or lens.

**Hosted.** Code first: dimensions must be true. A generator may read a plan image to propose the rooms file, which
then passes the same overlay check.

**Ask the index.** How do I trace a plan image into walls and openings? Which skill builds rooms from a rooms file?
