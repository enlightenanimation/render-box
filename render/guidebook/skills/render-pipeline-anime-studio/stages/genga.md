# Stage 6, `genga`: key animation and the timing sheet

**For.** Draw the drawings that carry each cut's acting: the extremes and contacts of every movement, on model,
on the layout, and write the timing sheet that says which drawing shows on which frame. Second key (a cleaner pass
by another animator or the animation director) settles line and model before anything is in-betweened.

**Takes.** From `layout`: the cut's layout (frame, first positions, eye line, camera start and end) and the e-konte
row (action, dialogue, frames). From `design`: the model sheet and the colour model.

**Makes.** Per cut, in the world under `cuts/<cut>/`:
- `keys/<drawing>.svg`: one vector drawing per key (A1, A5, A9 ...), each part a closed path with the same number
  of paths and points in the same order in every key of one movement, so douga can match them; shading lines drawn
  as their own paths in a separate group, which shiage fills with the shadow tone.
- `timesheet.json`: `{"fps": 24, "frames": ["A1", "A1", "A3", ...]}`, one drawing id per frame, plus `"charts"`:
  for each pair of keys, the in-betweens wanted and their spacing (even, slow in, slow out), as the key animator
  marks them.
- `keyframes/0001.png` and on, and `keytest.mp4`: the keys alone exposed on the sheet's frames, with the scratch voice.

**Operations.** `svg.render` rasterises each key at the delivery size (send all keys of a cut as one call with
items). `motion.step` holds a face file on twos and steps mouth weights (`levels` 4) when the mouth comes from
`face.visemes`. `ffmpeg.run` exposes the frames into the key test. `svg.strokes` only when a drawing must draw itself
on screen; it animates the stroke order, not motion.

**Settings that matter.** Timing: twos (12 drawings a second) by default, ones for fast action, impacts and smooth
camera-following motion, threes for slow, small movement. A hold of six or more frames for a pose that must read.
Key spacing: one key at each extreme and each contact; an action shorter than 6 frames may be two keys only. Line:
1.5 to 3 px at 1080p, one ink colour per character. Acting, as practitioners time it: a hold before the action, a
fast middle of one or two drawings, a settle; the eyes lead the head; hair and cloth arrive two frames late. Agree
the drawing count of an action cut before drawing it.

**Check that ends the round.** `cel_check.py cuts/<cut>/keyframes --sheet cuts/<cut>/keysheet.json` on the key test's
frames, where the key sheet is the timing sheet with each in-between id replaced by the key before it: every drawing change on the sheet is a picture change and every hold holds; line width in range.
Then the animation director's vote against the model sheet (front and three-quarter at least), recorded with the
round.

**World holds after.** Keys, the timing sheet with its charts, and the key test, committed as the cut's genga version.

**Usual failures.** Keys off model (fix against the sheet before second key, never after douga); keys whose paths do
not match in count or order, so in-betweens tear; acting in the voice that the keys do not land on; a sheet whose
frame total differs from the e-konte's.

**Hosted.** Code route: keys are drawings that hold timing, so no generator draws them. A frontier image model may
draw a one-off pose reference for the animator from the model sheet (frontier first), never the key itself.

**Ask the index.** "How do I time an anticipation and a hit on twos?" "Which operation steps mouth shapes to a few
drawn ones?"

**Sources.** `SOURCES.md`: the anime production guide (key drawings mark distinct positions and include shading
lines), the anime style lessons (twos by default), OpenToonz's Xsheet (timing of every element in one sheet).
Practice: key and timing instructions on the sheet, shadow boundaries drawn as separate lines, the rough test
shot to time (`SOURCES.md`, practice list).
