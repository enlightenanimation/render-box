# Hard surface in Blender: bevels, booleans, panel lines, decals, emissive accents

For the sci-fi and hard-surface look (ships, robots, props, corridors). All of it is your script's work in
`blender.preview` and `blender.render`. Modifier, node and socket names were checked against the Blender 5.3.0 source;
nothing here has been rendered (not yet verified). Both engines unless a line says otherwise.

## The modifier stack, in this order

1. **Boolean** cuts (`modifiers.new("cut", "BOOLEAN")`): `operation = "DIFFERENCE"`, `object` = the cutter,
   `solver = "EXACT"` (`"MANIFOLD"` is faster and needs closed meshes on both sides). Hide the cutter from the render
   (`hide_render = True`) and keep it: the cutter list is the model's source. Cutters must be closed, with applied
   scale; a cutter exactly flush with a face leaves a sliver, so push it 1 mm through.
2. **Bevel** (`"BEVEL"`): `width` 2 to 5 mm on a 1 m prop, `segments` 2 or 3, `limit_method = "ANGLE"` with
   `angle_limit` about 30 degrees (0.52 radians), `harden_normals = True`, `use_clamp_overlap = True`. A sharp CG
   edge is what makes hard surface read as fake: every visible edge carries a highlight.
3. **Weighted Normal** (`"WEIGHTED_NORMAL"`): `keep_sharp = True`. It flattens the shading on the large faces so the
   bevels alone catch light.

Booleans before Bevel, so cuts get bevelled too. Check the result file for face count: an exact boolean on a dense
mesh is slow, so block out at low density and subdivide last.

## Cheaper bevels in Cycles

The Bevel shader node (`ShaderNodeBevel`, input `Radius`, output `Normal` into the BSDF's `Normal`) rounds edges at
render time with no geometry. Cycles only: in EEVEE, on a GPU machine, use the modifier. Good for small props and
for boolean seams that a modifier bevel would break.

## Panel lines

- Geometry: select a loop of edges, bevel it to two edges 1 to 2 mm apart, and move the strip between them inward
  by its own width. Do it on the base mesh, before the stack above.
- Texture: a tiling line mask into a Bump node (`Height`), strength 0.2 to 0.4, with the same mask darkening the
  base colour by 10 to 20 percent. No geometry cost; breaks at grazing angles and in close-ups.
- Keep lines on a grid and stop them at larger shapes. Three densities: few large panels, some medium, small
  detail clustered in one or two areas, with calm surface between.

## Decals

A decal is a small plane 0.5 mm above the surface with an image that has alpha: a Shrinkwrap modifier
(`"SHRINKWRAP"`, `wrap_method = "PROJECT"`, a small `offset`) holds it there, and its material mixes the image's
alpha into the Principled `Alpha`. Disable its shadow. Warning stripes, numbers and logos stay as separate image
files in the world, so a change is one file.

## Emissive accents

Principled `Emission Color` and `Emission Strength`: 2 to 5 reads as a lit strip, 20 or more lights the scene around
it in Cycles. Keep accents under about 5 percent of the frame and to one or two hues. Glow is a Glare node set to
Bloom in the compositor on both engines. In Cycles a thin emissive strip is noisy: use `denoise`, or add a dim area
light of the same colour beside it.

## Checks before the final

Bevel highlights visible on every silhouette edge at the shot's distance; no shading smears around boolean cuts
(look at a clay frame with one low sun); decals not flickering against the surface across the range; emissive
values not clipped to white, which loses their colour.
