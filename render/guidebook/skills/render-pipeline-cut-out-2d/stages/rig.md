# Stage 6, `rig`: puppet build and rig

**For.** Turn each character's design into a puppet that every board's pose can be put in: the parts cut on layers,
a pivot for every joint, the parent each part hangs from, the swap libraries (mouths, hands, eyes, head views), and
the limits past which a joint would open a gap.

**Takes.** From `design`: the model sheet and turnaround, the mouth sheet, the hand sheet, the colour model. From
`storyboard`: the list of poses and views the boards use (the stress list).

**Makes.** Per character, in the world under `cast/<name>/`:
- `<name>.ora`: one layered drawing (OpenRaster, which Krita, GIMP and MyPaint export), one layer a part, at most 64
  visible layers. The layer name is the part id; `id@parent` hangs it from that part; a layer `id.pivot` (not drawn)
  marks where `id` turns. Parts draw in the layer order, back to front.
- `sprites/<part>/<name>.png`: each swap drawn on the same canvas size and anchor as the part it replaces (mouths
  A to H and X, hands, eyes open, half and shut, head front, three-quarter and side).
- `rig.json`: `render.puppet_rig.v1`, written by `puppet.from_layers` and then edited: `sprites` per part, `mouth`
  {part, channel jawOpen, sprites [[sprite, from_value]]}, `blink` {part, sprite}, `limits` per joint, `bend` for a
  limb or tail that must curve, `ground_y` and `px_per_m`, `contact` on the feet.
- `stress.mp4` and `stress/` frames: every pose on the stress list, keyed in `stress.curves.jsonl`.

**Operations.** `puppet.from_layers {drawing}` turns the `.ora` into the rig and part pictures and fails when the
parts put back do not equal the drawing pixel for pixel (`rest_matches_drawing` in `layers.json`). `puppet.render
{rig, curves}` draws the stress poses. `face.shapes_from_template` only to carry shape keys onto a 3D head; a 2D
mouth is sprites. `puppet.export` when the same puppet must also play in a game engine or a page (DragonBones or
Lottie); it is a delivery, not the film's render. There is no checked rig-building operation for 3D bones; that
belongs to `render-box-rigged-character-and-motion-cycle`.

**Settings that matter.** Cut each part with an overlap at its joint (a round end that stays under the next part
through the joint's whole range). Put the pivot at the centre of that round end, not at the box middle. Split into more parts rather than fewer, the face most of all, and paint each part a
little past where its neighbour covers it. One part a moving piece: if two things must move apart, they are two layers. List the parts on paper before drawing them apart; name
layers without spaces; keep a highlight on its own layer so it can stay put while its part turns. Draw swaps on the part's own canvas so the anchor
never jumps. Set `limits` from the stress poses: the widest angle at which the hole check still passes, written as
the part's screen angle (its own turn plus every parent's), which is what `puppet.render`'s `motion.json` reports;
a forearm keyed -40 under an upper arm at -140 sits at -180. Front,
three-quarter and side head views as sprites of one head part, never three head parts. A character that bends
(tail, sleeve, hose) uses `bend` with 8 to 12 cells. Key a
knee's direction yourself: a solver left to pick can cross the knees over the body.

**Check that ends the round.** Two parts, both measured. (1) `puppet.from_layers` passes: the rest pose equals the
drawing. (2) Render the stress list on a key-colour background (set `background` in the rig to `#ff00ff`) and run
`cut_check.py holes stress/ --rest stress/0001.png --bg ff00ff`: no pose opens an enclosed background area larger
than the rest pose's (default slack 40 px). Then the director's vote against the model sheet, recorded with the round.

**World holds after.** The `.ora`, the part and sprite pictures, `rig.json` with limits, the stress curves; the
stress renders are derived.

**Usual failures.** A part trimmed so tight its joint shows a notch when turned (redraw with more overlap); pivots at
box middles (limbs swing from their centres); a mouth sprite drawn on a different canvas so the mouth jumps; a head
view made as a separate part, so the hair and the ears detach; layers merged in export (one layer per moving piece).

**Hosted.** Frontier first for the character sheet and its views (a turnaround, then the views picked from it), and
for splitting one finished illustration into inpainted part layers when no layered art exists; judged by the same
two checks. The rig itself is the open route.

**Ask the index.** "How do I set a pivot from a layer?" "Which operation makes a 2D limb bend instead of hinge?"
"What does `puppet.from_layers` compare at rest?"

**Sources.** `SOURCES.md`: the rest pose rendered at its defaults and compared with the drawing as a pixel diff, and
each motion parameter checked for tears and holes (catchlight, rig from an illustration); one layer for everything
that moves on its own; swaps, not morphing, for mouths and turns (Papermorph puppets).
