# Stage 7, `animation`: poses, keys, lip sync and follow-through

**For.** Act every shot with the puppets: key poses on the voice, breakdowns and holds, mouths on the words, blinks
and glances for everyone in frame, follow-through on what hangs, and the walk's feet planted.

**Takes.** From `rig`: each character's `rig.json` and swaps. From `animatic`: the shot's length, its board, and the
line takes on one clock (`audio.dialogue_time`'s `scene.wav` and `timing.json`). From `script`: each line's words.

**Makes.** Per shot, in the world under `shots/<shot>/`:
- `<name>.curves.jsonl`: keys `{part, ch, f, v}` for rotation, x, y, scale and sprite (hands, eyes, head view).
- `alignment.json` from `audio.align` (the script's words placed on the take), then `cues.json`, `frames.json` and
  `frames.json` from `face.visemes` and `mouth.curves.jsonl` from it.
- `spring.json` from `motion.spring` for hair, ears, scarves and tails.
- `<name>.mp4`, `motion.json` and `report.json` from `puppet.render` (derived).

**Operations.** `audio.align {audio, text}` places the script's own words on the take (it fails when a tenth of the
words score under 0.2: the take does not say the script). `face.visemes {transcript, fps, min_hold}` turns timed
words into mouth shapes with no audio model; feed it the alignment's words, written as a transcript by `cut_check.py transcript`. For a drawn mouth sheet, key the mouth part's
`sprite` from its frame table (`frames.json`, one shape a frame) with `cut_check.py mouth-keys`: every shape shows,
closed ones (A for M B P, B for teeth) included, while a `face` file read through `jawOpen` thresholds folds those
into the rest mouth. Keep the rig's `mouth` entry listing the sprites, so `report.json` records the mouth each
frame. `motion.step` holds curves on twos for limited animation, but only a curve with a key on every frame:
bake sparse keys first (`cut_check.py bake`), since `puppet.render` draws between sparse keys on ones. `motion.spring {chains}` lags and settles hanging parts;
its `parts` field binds one link to one puppet part. `puppet.render {rig, curves, audio, frames}` draws it (`face` and `face_start`
only for a mouth driven by `jawOpen`, as from `face.from_audio`). `video.interpolate` is never used on a puppet:
in-betweens come from the keys.

**Settings that matter.** Key the storytelling poses first on the voice's stresses, play them as holds, then add
breakdowns. Twos (`motion.step` hold 2) for a hand-made cartoon look, ones for smooth camera-matched moves; mouths
always change on the word, never later. `min_hold` 2 at 24 fps so no mouth shape flashes for one frame. A blink is
two closed frames; listeners blink at their own times, never together, and their eyes turn to the speaker. A turn
is a head-view swap on the frame after an anticipation (a small dip), or on a cut. Turn about the contact that stays put (a
foot on the ground, a hand on a table), and offset joints by a frame or two so they never all move in step. A walk
keeps the planted foot still: the root travels with the step length (`follow` a motion joint, or x keyed from the stride), never a separate
tween. Spring `stiffness` 0.1 and `damping` 0.6 to start; warmup 1 s so a chain starts settled.

**Check that ends the round.** Measured first: `cut_check.py lipsync --report report.json --alignment alignment.json
--rig rig.json --fps 24`: during words the mouth is off rest at least 80% of the frames, in pauses over 0.3 s it rests at least
80%, and no more than 12 mouth changes a second. `cut_check.py limits --motion motion.json`: every
joint stays inside the rig's `limits`, the range the rig round proved opens no hole (a hole check here would also
count a loop, such as an arm raised beside the head, which is not a tear). `puppet.render`'s contact points: feet planted in contact frames (`measure.motion`
`max_skate` on its `motion.json`). Then dailies: the director watches the shot at full speed with sound.

**World holds after.** Curves, alignment, face and spring files per shot, each a version; renders derived.

**Usual failures.** Mouths late by a frame or two (align the script, not a recogniser's guess, and key the first mouth on
the take's first frame); mouths that chatter (raise `min_hold`, or `shapes` 6); a mouth that rests on M, B and P (keyed through `jawOpen`, not
sprites); keys that move on ones after `motion.step` (sparse keys, not baked); a frozen listener; a spring that
starts swinging at frame 0 (warmup); feet that slide (root driven by its own tween).

**Hosted.** Open route: keys and mouths come from the rig and the words. A frontier model may suggest head and eye
direction per word span from the script (practice: a model returns spans, alignment times them), written as keys
and judged by the same checks.

**Ask the index.** "How do I make mouth shapes from timed words without an audio model?" "How do I hold a puppet's
curves on twos?" "Which operation lags a tail behind the body?"

**Sources.** `SOURCES.md`: one row a frame as the editable animation record, mouth shapes from the words' timing,
head and eye direction per word span (synctoon); twelve frames a second on twos, blinks as two closed frames,
listeners that never freeze, planted feet (Papermorph puppets).
