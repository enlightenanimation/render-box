# Stage 9, `shiage`: colour and finishing

**For.** Paint every drawing to the colour model: base fills, then shadow and highlight shapes along the key
animator's shading lines, so every frame of a character uses the same few colours.

**Takes.** From `douga`: the drawings and flat frames. From `design`: the colour model swatches (base, shadow,
highlight per material) and any night or sunset variant the colour script assigns to the cut.

**Makes.** `cuts/<cut>/cels/0001.png` and on: painted cels on a clear ground, and `cuts/<cut>/palette.json`, the
swatches this cut used.

**How.** Fill each closed region with its material's base, then the regions inside the shading lines with the shadow
tone and any highlight shapes with the highlight; lines stay the ink colour. Paint in the SVG (fill per path) and
render the whole drawing with `shape-rendering="crispEdges"` at twice the delivery size, so no pixel blends two
swatches or a swatch and the ink; photography halves the size with an area filter, which smooths every edge. For a 3D or rendered face that needs anime shadow shapes, paint 2 to 16 shadow masks by light angle and build
the map with `image.shadow_threshold`.

**Operations.** `svg.render`; `image.palette_lock` with `frames` the cels, `palette` the swatches and `outline` the ink colour as a one-item list, and
`fix` true only to repair a few stray pixels after the cause is found; `image.shadow_threshold` for face maps.

**Settings that matter.** Up to five tones per material where the design asks: base, highlight, first shadow,
second shadow, black shadow; shadow boundaries come from the key animator's coloured lines. Shadow tone a darker and slightly cooler copy of the base; one light direction per
character held for the cut (set to flatter the pose, not moved by the scene); night and sunset are separate
swatch sets, never a filter over day colours.

**Check that ends the round.** `image.palette_lock` on the cut's cels with the swatches: `locked` true (no stray
pixel in the fills) and `outline` passes (no frame lost its line). Then `cel_check.py` colours on three frames.

**World holds after.** The painted cels and the cut's palette, committed as the cut's shiage version.

**Usual failures.** Anti-aliased edges that never lock (any blend of two swatches is a stray colour); shadow shapes that jump between drawings because the shading
lines were not in-betweened; a day swatch left in a night cut.

**Hosted.** Code route: colours must match the model exactly.

**Ask the index.** "How do I check every frame keeps one palette?" "How do I build an anime face shadow map?"

**Sources.** `SOURCES.md`: the anime production guide (painting staff use the key animators' shading lines),
OpenToonz on colour models and palette-linked painting, the anime style lessons (cels warm, backgrounds cool).
Practice: the usual faults are white gaps, leftover
trace lines and colour flicker between frames; practitioners note the common paint tool cannot compare colours
across a cut, which is the check this round runs.
