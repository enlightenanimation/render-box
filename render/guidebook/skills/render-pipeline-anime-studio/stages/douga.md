# Stage 7, `douga`: in-betweens and clean line

**For.** Draw every drawing between the keys, to the key animator's charts, and trace the line clean, so the cut
moves as the sheet says.

**Takes.** From `genga`: `keys/*.svg`, `timesheet.json` with its charts, and the second-key corrections.

**Makes.** `cuts/<cut>/drawings/<drawing>.svg` for every id on the sheet, and `cuts/<cut>/flat/0001.png` and on,
one frame per sheet frame, lines and flat areas on a clear ground (no background yet).

**How, on the open route.** An in-between is made from its two keys, path by path and point by point: each point
goes from its place in the first key to its place in the second by the chart's spacing (even: t = k / (n + 1);
slow in or out: the same t bent toward the key the chart names, so the drawings bunch there). Arcs follow the
key animator's arc line when the chart gives one: interpolate the angle about the joint, not the straight line
between points, or limbs shrink mid-move. Write the drawing, then `svg.render` all drawings of the cut in one call
with items, and expose them onto frames by the sheet (a held id repeats its frame).

**Operations.** `svg.render` at twice the delivery size (see `shiage.md`); `ffmpeg.run` for exposure. Never
`video.interpolate`: a frame interpolator smooths the timing the sheet chose and smears line art. No line boil:
anime holds are still, and a boiled hold fails the sheet check.

**Settings that matter.** Point counts equal across keys; spacing from the chart; line width constant across the
in-betweens (a drawing whose width changes reads as flicker).

**Check that ends the round.** `cel_check.py cuts/<cut>/flat --sheet cuts/<cut>/timesheet.json --line-min 3
--line-max 6`: sheet agreement on every frame, line 1.5 to 3 px at the delivery size (3 to 6 at twice it), flat
colours only. Then a line test (the frames played with the
sheet) watched once against the key test: no line jumps where a key meets an in-between.

**World holds after.** Every drawing of the cut and its flat frames, committed as the cut's douga version.

**Usual failures.** Paths that change order between keys (the drawing tears); in-betweens on the straight line of an
arc; frame count off the sheet.

**Hosted.** Code route only: no generator makes in-betweens.

**Ask the index.** "How is slow-in spacing drawn between two keys?" "Why does my in-between arm get shorter mid-move?"

**Sources.** `SOURCES.md`: the anime production guide (in-betweeners draw to the key animator's instructions and
trace the keys clean; no in-between is simulated by a computer), the anime style lessons (never ask an interpolator
for in-betweens). Practice: follow the chart and sheet exactly; an
in-between is not the average of its keys; keep line weight so traced lines do not boil; flip the drawings as a check.
