---
name: 2d-cut-out-and-rigged-puppet
title: 2D cut-out and rigged puppet
description: A character built from flat drawn parts pinned at joints and moved, turned or swapped instead of redrawn, from paper cut-out to rigged 2D and voice-driven avatars.
aliases: 2d puppet, cut-out animation, cutout animation, rigged 2d character, bone rig 2d, puppet animation, rubber hose, png tuber, pngtuber, layered avatar, paper puppet, skeletal 2d, 二维骨骼动画, 纸片人动画
not: Frame-by-frame drawn animation belongs to Anime or Hand-drawn sketch and doodle; real paper on a tabletop belongs to Paper, collage, clay and stop-motion.
---

# 2D cut-out and rigged puppet

A character built from flat drawn parts that are pinned at joints and moved, turned or swapped, instead of being redrawn. It covers classic paper cut-out, studio rigged 2D, and the layered illustration avatar whose face follows a voice.

## Sub-looks

Each sub-look keeps the defaults of this page except where it says otherwise.

- **Bone-rigged vector mascot.** the clean explainer mascot: vector parts on bones, eased motion, flat colour. Differs by: Vector parts (SVG) rendered to PNG at 2x; Motion on ones with ease in and out; overshoot 5 to 10 percent on gestures; Corrective sprite at elbow and knee bends past 60 degrees; Palette of at most 6 colours; no outlines or one weight. Cycles (works today): `svg.render` parts > rig file > `puppet.render`; or `lottie.render` for web delivery. Tell it apart by: At most 6 colours; Curves are eased: no constant-speed rotations; No joint gap at limits.
- **Game skeletal character.** a 2D game character on a skeleton: short looping clips, ready as sheets or bone data. Differs by: Clips of 0.5 to 1 s at 30 frames per second: idle, walk, run, attack, hit; Limbs mesh-weighted to bend without gaps (today: overlapping rigid parts); Fixed cell and pivot across clips; Export: parts atlas plus rig data, and baked sheets. Cycles (works today): rig file > `puppet.render` per clip > `image.sheet`. Tell it apart by: Every clip loops (first frame equals last plus one); Cell size and pivot constant; Planted foot speed under the skate limit.
- **Layered mesh-deformed avatar.** a drawn character that turns its head and breathes by warping many art layers, with no visible joints. Differs by: 30 to 100 art layers; each warped by a mesh, not rotated at a pivot; Parameters: head angle X and Y plus or minus 30 degrees, eye open, mouth open and form, brow, breath; Physics on hair and accessories; Idle never still: breath 3 to 4 s, blink every 3 to 5 s. Cycles (works today): today only by sprite swaps and small rotations in `puppet.render`; the true look needs LivLiv Player in a page under `web.capture`, or mesh deform in `puppet.render`. Tell it apart by: No rigid joint seam is visible when the head turns; Head yaw reaches 20 degrees without layer gaps; Idle shows motion in every 2 s window.
- **Paper cut-out.** characters that look cut from coloured paper and moved by hand under a camera. Differs by: Paper grain on every part at 5 to 10 percent contrast; edges slightly uneven; Hard drop shadow 4 to 8 px per layer; Rigid parts; animation on twos at 12 poses per second; Whole-figure jitter of plus or minus 0.5 degrees per pose; Mouths as replacement shapes. Cycles (works today): `puppet.render` at 12 frames per second with stepped curves > `ffmpeg.run` grain and shadow. Tell it apart by: Pose changes at most every second frame at 24 frames per second; Each part casts an offset shadow; No eased in-betweens.
- **Performance-driven broadcast puppet.** a cartoon host driven by a performer's voice or video, made for long talking takes. Differs by: Mouth from named cues (6 to 9 shapes), held 2 frames or more; Head tilt and nod follow voice stress; constant small motion; A set of triggered gestures (point, shrug, wave) on cue words; Eyes: blink every 3 to 5 s, glance on pauses. Cycles (works today): `audio.speak` or a recording > `rhubarb` cues in `sandbox.run` or `face.from_audio` > `puppet.render`; or `video.pose_track` of a performer > curves. Tell it apart by: Mouth closed on M, B, P frames; A gesture starts within 6 frames of its cue word; Head never still for more than 2 s.
- **Rubber hose.** 1930s cartoon motion: limbs like hoses, everything bouncing on the beat. Differs by: Limbs are curved tubes without elbows or knees; bend by curve, not joint; Whole body bounces every beat (8 to 12 frames); Pie-cut eyes, white gloves, black body shapes; Black and white or a two-colour palette; grain and weave; 24 frames per second on ones for bounce, holds on accents. Cycles (works today): today: limbs as 3 to 4 short overlapping segments in `puppet.render` > `ffmpeg.run` grain; true curves need mesh deform. Tell it apart by: Limb outline has no corner sharper than 150 degrees; Vertical bounce period matches the beat; Palette at most two colours plus black and white.
- **Swap-image avatar.** the simplest talking avatar: two to four whole drawings swapped by voice level, with a little bounce. Differs by: Images: idle, talking, and optionally blink and shout; Swap threshold on voice loudness; hold each state at least 3 frames; Bounce 2 to 4 percent scale or 6 to 10 px hop on each talk onset; No rig, no parts. Cycles (works today): `audio.measure` or `face.from_audio` (jawOpen) > `puppet.render` with one part and a `sprite` curve. Tell it apart by: Exactly 2 to 4 distinct images appear; Talking image shows on at least 85 percent of voiced frames; No state shorter than 3 frames.

## What makes it read

1. Parts do not change their drawing while they move. Only position, angle, scale and which drawing is shown change.
2. Every part turns about a fixed pivot placed at the joint, and the joint is covered: a round overlap of at least 10 percent of limb width, or a patch part on top.
3. Draw order is fixed per view and written down (far arm, far leg, body, head, near leg, near arm). A part changes order only at a pose swap.
4. Mouths are replacements from a set of 6 to 9 drawings; each stays at least 2 frames. Eyes swap between open, half and closed.
5. Line weight and texture stay constant when a part rotates or scales; scale stays within 0.9 to 1.1 except for deliberate squash.
6. A turn is a swap to another drawn view (front, three-quarter, side), not a rotation. Avatars instead slide layers 1 to 3 percent of head width.
7. Feet stay planted while they carry weight: the contact point does not slide more than 2 px over the contact.
8. Motion is pose to pose with eased rotations and clear holds; no motion blur.

## Define the look first

- Sub-look: one of the five above. Default: studio rigged 2D.
- Parts list: default 14 for a body (head, neck, torso, hips, upper arm, forearm, hand, thigh, shin, foot, per side) plus mouth, eyes, brows.
- Views: front only, or front and side. Default: front for presenters, side for walk cycles.
- Mouth set: 6 shapes (rest, closed for M B P, open small, open wide, round O, teeth for F V) or 9. Default: 6.
- Joints: hidden (same fill, round ends) or shown (paper fasteners). Default: hidden.
- Line and fill: outline width in px and flat or textured fill. Default: 4 px outline at 1080p, flat fill.
- Stepping: ones with easing, or twos. Default: twos for paper, ones for studio and avatars.
- Secondary motion: none, delayed chain, or springs. Default: delayed chain on hair and tails.
- Canvas: frame size, pixels per metre, ground line. Default: 1920 by 1080, 300 px per metre, ground at 85 percent height.

## Build it

### Cycles route

- Grease Pencil cut-out: one layer per part, an armature with a non-deforming root, each layer's strokes fully weighted to one bone, mouths as frames of a layer picked by a Time Offset modifier in fixed-frame mode driven by a control property. Rendering Grease Pencil under Cycles is not verified here; the safer route is textured planes.
- Planes: one image plane per part with emission material and alpha, parented to bones, spaced 1 mm apart in depth for draw order, orthographic camera. Drawn face on a 3D head: an image-sequence texture whose frame offset is driven by a control bone.

### As a puppet

`puppet.render` draws a cut-out puppet on CPU from a rig file and driver files, about 0.03 s per frame.
1. Make the parts. Draw each part as its own PNG with alpha, extended past the joint so the overlap hides the seam. From one finished drawing: `image.segment` or `image.remove_background` for masks, `image.cutout` per part, `image.inpaint` to fill what a part hid. Code-drawn characters: write each part as SVG and rasterise with `svg.render`.
2. Write the rig (`render.puppet_rig.v1`): `size`, `fps`, `background`, `px_per_m`, `ground_y`, and `parts`, each with `id`, `image`, `pivot` (pixel in its own picture), `at` (pixel in its parent's picture), `parent`, `z` for draw order, and optional `sprites` (named replacement pictures), `joint`, `toward` and `aim` (so the part lies along a motion bone), `contact` and `limits`.
3. Mouth: `mouth {part, channel, sprites [[sprite, from_value]]}` maps a channel (default `jawOpen`) to drawings by threshold. Blink: `blink {part, sprite, channels}`.
4. Drive it with any of: `curves` (a `.curves.jsonl` of rows `{part, ch: rot|x|y|scale|sprite, f, v}`, linear between keys), `motion` (a `motion.json` from `motion.match`, `motion.retarget` or `video.pose_track`, or a `.bvh`, seen from `view` front or side), and `face` (the `face.json` from `face.from_audio`, so a voice moves the mouth). `audio` is muxed in.
5. Stepped holds: write curve keys in pairs (the same value at frame f and at the frame before the next key) so linear interpolation reads as a hold; or key every second frame only.
6. Read `out/report.json` (which driver moved each part, the mouth sprite per frame) and send `out/motion.json` to `measure.motion` for foot slide and joint limits.

### In a page

- SVG or canvas puppet in a HyperFrames page: one group per part, `transform-origin` at the pivot, nested groups for the hierarchy, rotation from a timeline keyed on the frame number. Replacement mouths are sibling images with one visible. Use stepped easing (`steps(1)`) for twos.
- Bendy puppet: triangulate each part, give each vertex weights to two or three pins, move pins by keyed curves. Overlap comes from two numbers per pin: delay (about 0.1 s per step up the chain) and gain (hips least, head most).
- Avatar from layers: stack the layers by depth; for a head turn of value t in -1 to 1, move each layer sideways by t times its depth weight (face features 3 percent of head width, front hair 4, back hair -2). Blink by swapping the eye layer for 2 frames. Swing hair with a damped spring evaluated in closed form from the frame time.

### On footage

`video.pose_track` reads a filmed performer; its `motion.json` drives the puppet through `motion` with `view` front or side. Use it for body acting; mouths still come from the voice.

### Notes that hold on every route

- Art rules for rig-friendly parts: draw the character in a relaxed neutral pose; one layer per bending part, overlapping at the joint; keep patterns and outlines off the joints; darken the far arm and leg one step.
- Paper sub-look: wobble outlines 1 to 3 px with noise re-seeded every 2 to 4 frames, paper grain at 5 to 10 percent contrast, a hard shadow offset 4 to 8 px per layer.
- For games the deliverable is a parts atlas plus bone data or a baked sheet: see the `render-box-2d-sprite-tileset-and-ui-kit` skill.
- `puppet.render` parameters checked against the operation row: `rig` (required), `curves`, `motion`, `face`, `face_start`, `audio`, `frames`, `name`, `view` (front or side).
- `puppet.render`, `measure.motion` and `sandbox.run` parameters read from their operation rows. `rhubarb` is on PATH in `sandbox.run` (amd64).

### Grade and finish

- **View transform:** None: display colours from the artwork.
- **Contrast:** Flat. Separate character from background by value: background 10 to 20 % less saturated and lower contrast than characters.
- **Palette and saturation:** A fixed character palette; every puppet part matches across the rig (Delta E under 2). Saturation 0.5 to 0.7.
- **Texture and order:** Soft drop shadow or contact shadow under parts (offset 4 to 8 px, blur 6 px, 25 % black), a light overall gradient for time of day, optional paper texture for craft looks. No lens effects.
- **Measure:** Part colours equal across poses and shots; character-to-background luma difference at least 0.15.
- **Apply with:** `puppet.render`, `web.capture`, `lottie.render`, `image.edit`.

### Sound

- **Palette:** Voice first: these films are carried by talk. Under it, a light band (ukulele or guitar, bass, shaker, bongos, melodica) and simple, clear effects for each action: a whoosh for a slide-in, a pop for an appearance, a thud for a drop.
- **Tempo and rhythm:** 100 to 130 bpm. Limbs move in few poses, so one sound per pose change is enough.
- **Mix and effects:** Voice clean and level (see the voice chain: high-pass, de-ess, compress 3:1), music ducked 10 to 14 dB under speech, effects short and centred. Flat, dry space. -16 LUFS, or -14 for social.
- **Made with:** `audio.speak` or `audio.direct` then `audio.clean`, `music.midi` + `music.render` (hand percussion, plucked VCSL), `sound.design`, `mix.build` (the `duck` entry of its mix spec). `face.readback` checks the mouth against the line.

### Operations and skills used today

`puppet.render`, `face.from_audio`, `face.readback`, `motion.match`, `motion.retarget`, `video.pose_track`, `measure.motion`, `image.segment`, `image.cutout`, `image.inpaint`, `svg.render`, `web.capture`, `lottie.render`; skills `render-studio-animation`, `render-box-cutout-inpaint`.

### Worked source

A first-test source for this style is in `examples/common/grid/2d-cut-out-and-rigged-puppet/` (written from reading, not run).

### First render

The smallest source-only world that shows this look. Its parameters were checked against the operation's row; it has not been run.

```json
{
  "goal": "A five-part cut-out figure waves one arm in a loop of 48 frames.",
  "style": "2D cut-out and rigged puppet",
  "checks": [
    "48 frames at 512 by 512 and 24 fps",
    "no magenta shows inside a joint overlap",
    "frame 48 equals frame 0"
  ],
  "op": "puppet.render",
  "params": {
    "rig": "src/rig.json",
    "curves": "src/wave.curves.jsonl",
    "frames": 48,
    "view": "front",
    "name": "wave"
  },
  "sources": [
    "src/look.md",
    "src/rig.json",
    "src/wave.curves.jsonl",
    "assets/parts/body.png"
  ]
}
```

- `src/look.md`: the look brief.
- `src/rig.json`: the rig: size 512 by 512, fps 24, a magenta background, and five parts (body, head, upper arm, lower arm, hand) each with image, pivot, at and parent.
- `src/wave.curves.jsonl`: rotation curves for the two arm joints over 48 frames, the last value equal to the first.
- `assets/parts/body.png`: the drawn parts, one PNG each with alpha (also head, arm_upper, arm_lower, hand: list each in `sources`).

**Pull.** `puppet.render` with the recipe's parameters writes `out/wave.mp4`, `out/motion.json`, `out/report.json`.
**Judge first.** `media.verify` for size and frame count; `measure.motion` on `out/motion.json` finds motion with no curve outside its limits; `measure.visual` of the first frame against the last closes the loop.
**Worked source.** `examples/common/grid/2d-cut-out-and-rigged-puppet/` holds a written, unrun version of these files; copy them into the world at the paths above.

## Motion

12 or 24 frames per second. Paper: twos or threes, rotations snap with one in-between. Studio: ones with ease in and out of every pose, 2 to 4 frames of overshoot on stops. Walks: 8 poses per cycle (contact, down, pass, up, twice), 16 to 24 frames per cycle. Talk: mouth changes on cue times, held 2 frames or more, shown 1 to 2 frames before the sound; add a small head nod on stressed words and a blink every 2 to 6 seconds. Camera: locked or slow pans across a wide background; no perspective moves.

## Production

This style follows the `cut-out-2d` production pipeline (lead skill `render-box-rigged-character-and-motion-cycle`). The stages below change in this style; the rest run as that pipeline says: `brief`, `script`, `storyboard`, `review`.
Each line's source is in `docs/index/pipeline-style-variants.jsonl`.

| Stage | What this style makes there | Operations | Check |
|---|---|---|---|
| `design` | Sub-look: one of the five above. Default: studio rigged 2D. | `puppet.render`, `measure.layout` | `measure.layout`: **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the ... |
| `animatic` | Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the ... | `measure.layout` | `measure.layout`: Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least ... |
| `rig` | Draw the character in a resting pose and split it into pieces that are moved rather than redrawn. | `puppet.from_layers`, `rig.build`, `puppet.render`, `puppet.export` | `blender.check`: closed meshes, applied scale and no missing textures |
| `animation` | 12 or 24 frames per second. | `measure.visual`, `measure.motion`, `face.readback` | `measure.visual`: first and last frames of a loop match (`measure.visual`) |
| `compositing` | First and last frames from the First render world on `puppet.render`, judged before the whole piece is made. | `puppet.render`, `video.pose_track` | `measure.grade`: readings inside the page's ranges (Grade and finish) |
| `edit` | Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an outline around every part (`lines.density` 1 to 20); flat paper ... | `measure.grade` | `measure.grade`: Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an ... |
| `sound` | Tempo and rhythm: 100 to 130 bpm. Limbs move in few poses, so one sound per pose change is enough. | `audio.speak`, `audio.direct`, `audio.clean`, `music.midi` | `music.beats`: tempo_bpm_median inside the range under Sound |
| `grade-deliver` | View transform: None: display colours from the artwork. | `puppet.render`, `web.capture`, `lottie.render`, `image.edit` | `measure.grade`: Part colours equal across poses and shots; character-to-background luma difference at least 0.15. |

## Loop

**Look brief.** 2D cut-out and rigged puppet adds these lines to `src/look.md`, each with a value: sub-look, parts list, views, mouth set, joints, line and fill, stepping, secondary motion, canvas. The defaults are under Define the look first; keep a default only when the request does not contradict it, and name the sub-look.
**Lookups.** `docs_list` then `docs_get` for this file when the look is chosen, and again when the look or the route changes or the receipt is an hour old; then the skill of each operation in the route taken under Build it. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what makes 2d cut-out and rigged puppet look right"}`; `docs_list {q: "what goes wrong with 2d cut-out and rigged puppet"}`; `docs_list {q: "how do I check 2d cut-out and rigged puppet is right"}`.
**Judge.** At the times the project skill fixes (frame 1, the middle and the last frame at least): Joint gap: on stress poses (each joint at both limits) no background pixel shows inside the joint overlap; test by rendering on a magenta background and counting magenta inside the character's hull; Foot slide from `measure.motion` on `out/motion.json`: the file is in metres (`px_per_m` in the rig) and skate is a speed, so set `max_skate` to 2 px per frame converted (2 / px_per_m x fps, in m/s) and ...; Mouth timing: the sprite list in `report.json` against the audio; `face.readback` if the face is human-like. Where a change was meant to touch one thing, `measure.visual` against the parent's frame at the same times shows that only that thing changed.
**Ladder.** 1 one still with the look's fixed choices and no detail, check: joint gap: on stress poses (each joint at both limits) no background pixel shows inside the joint overlap; test by rendering on a magenta background and counting magenta inside the character's hull · 2 the full palette, line and light on that still, check: foot slide from `measure.motion` on `out/motion.json`: the file is in metres (`px_per_m` in the rig) and skate is a speed, so set `max_skate` to 2 px per frame converted (2 / px_per_m x fps, in m/s) and ... · 3 motion at the look's own cadence (lookup), check: mouth timing: the sprite list in `report.json` against the audio; `face.readback` if the face is human-like · 4 texture, grade and finish (lookup), check: determinism: the report's first, middle and last frame hashes repeat on a second run; every earlier check still passes. Use the lowest rung that meets the request; go up one at a time. Hosted: frontier first (`skills/render-box-generators/SKILL.md#hosted-frontier-first`): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Checks

- **Legible text.** Every word the take promises must read for a person at 540 px: `measure.layout` with the finished still as `layout` and the words as `expect` passes `P01_read`, `P02_letter_px` (letters at least 1.4 % of the frame height; a headline wants 3 %) and `P03_contrast` (3:1 between the letters and the ground just past their edge). Type is set after any finishing step that eats strokes, with clear space of one letter height from a busy ground. Here: set type in the palette colour with the most contrast against its ground.
- Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an outline around every part (`lines.density` 1 to 20); flat paper fills with a light tooth (`texture.grain` 0.2 to 1.5); flat fills, no litho or dry-brush grain (`tone.flat_share` at least 85). A take that fails it does not read as this style, however its colours look.
- Legible text: type sits on a flat field or panel with at least 4.5:1 contrast to it, its cap height at least 3 % of the frame's short side (32 px at 1080), facing the camera within 20 degrees and never crossed by line work, grain or a finish; `measure.layout` reads it back (`P01_read`).
- Joint gap: on stress poses (each joint at both limits) no background pixel shows inside the joint overlap; test by rendering on a magenta background and counting magenta inside the character's hull.
- Foot slide from `measure.motion` on `out/motion.json`: the file is in metres (`px_per_m` in the rig) and skate is a speed, so set `max_skate` to 2 px per frame converted (2 / px_per_m x fps, in m/s) and `contact_height` to the foot part's contact height.
- Mouth timing: the sprite list in `report.json` against the audio; `face.readback` if the face is human-like.
- Determinism: the report's first, middle and last frame hashes repeat on a second run.
- Failure 1, joints open at extreme angles: extend the part past the pivot or add a round patch part.
- Failure 2, mouth flutters: cues closer than 2 frames; merge short cues and hold.
- Failure 3, floating walk: no contact pins; set `contact` on feet and let the root follow the motion joint.

## Not available yet

- A mouth-cue operation (face visemes, Rhubarb Lip Sync): six to nine timed mouth shapes from a voice take. The `rhubarb` program is already on PATH in `sandbox.run` (amd64), so cues can be made today in a bash script.
- LivLiv Player (Apache-2.0): a layered PSD becomes a blinking, turning, talking avatar in a page with no rigging.
- puppet rig (Rigby2D, Apache-2.0): a layered PSD becomes the rig file in one step.
- Animated Drawings (MIT): a child-style drawing to a moving puppet from a motion clip.
- Mesh deform and springs in `puppet.render`: bendy limbs and swinging hair; KomaRig's and live2d-forge's rig files are the references.
- live2d-forge verify gates (MIT): a list of pixel checks for a split and rigged avatar.
- A reader for the Spine 4.3 JSON data format, written by us, so rigs from the new open editors load.
- For the Bone-rigged vector mascot sub-look: puppet rig (Rigby2D).
- For the Game skeletal character sub-look: puppet rig (Rigby2D).
- For the Layered mesh-deformed avatar sub-look: LivLiv Player; puppet rig (Rigby2D).
- For the Paper cut-out sub-look: puppet rig (Rigby2D).
- For the Performance-driven broadcast puppet sub-look: Rhubarb Lip Sync; puppet rig (Rigby2D).
- For the Rubber hose sub-look: puppet rig (Rigby2D).
- For the Swap-image avatar sub-look: Rhubarb Lip Sync (optional).
- For the grade: lutgen-rs; colour-science.

Not verified for this page:

- Nothing was rendered. `puppet.render` fields are from its live description, not from a run.
- The Grease Pencil rig comes from a Blender tutorial; Grease Pencil under Cycles in the hosted image is untested.
- The pin delay and gain method comes from an After Effects tutorial and is restated for code.
- Splitting one drawing into layers inside the box: the open layer-splitting model is over the size limit, so the avatar route needs layered art from the user or part-by-part cut-out and inpainting.
- LivLiv Player's frame-driven time and file-based lip sync were read in its README only.
- Sub-look settings are starting values from the pages linked for each; none was rendered.
- Still open (needs a render): Grease Pencil under Cycles; LivLiv Player's frame-driven clock.
- Grade: Source is an anime compositing tutorial; the character and background separation rule is general practice. Nothing was rendered.
- Sound: round-one record (articles); no tutorial read. Nothing here was rendered or measured.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From ThaddeusHackz/THE-AI-VIDEO-EDITOR/skills/character-ik-lip-sync/SKILL.md (Apache-2.0).**
- A puppet with no art: limbs posed by closed-form two-bone IK (hand or foot target in, two joint angles out; choose the bend side explicitly), gestures as named cycles (idle, wave, point, present), and a mouth drawn as an ellipse from 8 shapes. Their mouth sizes in pixels (width by height): M 26 by 3, A 28 by 18, O 18 by 20, U 14 by 14, F 24 by 6. It is deterministic per frame, so it suits `web.capture` and the motion file of `puppet.render`. We lack IK targets in the puppet motion file: add a two-bone solve so the agent writes hand paths, not angles.

**From 960nata/frugal-ai-skills/skills/audio-lipsync-frames/SKILL.md (MIT).**
- Fallback when no phonemes exist (music, non-speech, unknown language): loudness per frame from `ffmpeg.run`, normalized 0 to 1; sample at about 10 Hz and hold (a mouth changing every frame flickers); smooth with (prev + 2*cur + next)/4; close when the frame and both neighbours are at or under 0.08; map under 0.10 closed, under 0.55 small, else wide. Drive the mouth only. This matches the threshold mouths of `puppet.render` and gives them tested values.

## Sources

- Grease Pencil cut-out rig: https://www.youtube.com/watch?v=hcTb07V2Zgk
- Puppet pins, delay and amplitude: https://www.youtube.com/watch?v=L-jF6YUtHM0
- Drawn face on a 3D head: https://www.youtube.com/watch?v=ju5xlC6XsAY
- Layered avatar tools: https://github.com/pengx17/live2d-forge , https://github.com/livliv-dev/player , https://github.com/haskaomni/koma-rig
- Auto-rigged drawings on Reddit: https://www.reddit.com/r/godot/comments/ttti78/ , https://www.reddit.com/r/StableDiffusion/comments/1sjj7ta/
- Bone-rigged vector mascot: https://www.youtube.com/watch?v=_ZD3a6h3cXg
- Bone-rigged vector mascot: https://www.youtube.com/watch?v=HVIBoRhrqvQ
- Game skeletal character: https://www.youtube.com/watch?v=_3REunBvteU
- Game skeletal character: https://www.youtube.com/watch?v=EINSFrcznYs
- Layered mesh-deformed avatar: https://www.youtube.com/watch?v=04VrZ1xrLjw
- Layered mesh-deformed avatar: https://www.youtube.com/watch?v=lEKzLs1ExpY
- Paper cut-out: https://www.youtube.com/watch?v=ePwOqvJm1ec
- Paper cut-out: https://www.youtube.com/watch?v=Xo2ioUYugMA
- Performance-driven broadcast puppet: https://www.youtube.com/watch?v=_smLXODTd6U
- Performance-driven broadcast puppet: https://www.youtube.com/watch?v=iMuG6okkm58
- Rubber hose: https://www.youtube.com/watch?v=lFHYxLEUTwE
- Rubber hose: https://www.youtube.com/watch?v=l_bVhyG9rq0
- Swap-image avatar: https://www.youtube.com/watch?v=o2zFl65sE7I
- Swap-image avatar: https://www.youtube.com/watch?v=mSu3HM0cZ34
- Grade: https://www.youtube.com/watch?v=MN518F3vOvE
- Sound: https://en.wikipedia.org/wiki/Cutout_animation
- **Practice restated from** https://github.com/ThaddeusHackz/THE-AI-VIDEO-EDITOR (Apache-2.0) , https://github.com/960nata/frugal-ai-skills (MIT)

## Procedure in the world tree

Search the index by keywords at any step with `docs_list {q}` and read a hit with `docs_get {path}`; nothing here locks it. How the tree works: `skills/render-box-world-tree/SKILL.md` (its Pattern 2: pieces built on separate branches, merged into one).

1. **Create the world** · ops `puppet.render` · world `world_create` · check: `world_files` lists `world.render.json` and every path in its `sources` (`src/look.md`, `src/rig.json`, `src/wave.curves.jsonl`, `assets/parts/body.png`) once · search: "2D cut-out and rigged puppet", "2d puppet", "world.render.json"
2. **Fix the look** (write sub-look, parts list, views, mouth set, joints, line and fill, stepping to `src/look.md`, then render that version with the recipe's op and params by `call_start` and `call_wait`) · ops `image.cutout`, `image.segment` · world `world_change` · check: Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an outline around every part (`lines.density` 1 to 20); paper fill texture (`texture.grain` 0.2 to 6) · search: "cut-out animation", "define the look first"
3. **Compare two takes** (Branch to compare below) · ops `puppet.render` · world `world_branch`, `world_render_diff`, `world_promote` · check: the promoted take passes the check of the step before · search: "Bone-rigged vector mascot", "Swap-image avatar"
4. **Lay out the assembly** (the parts are already separate sources; write `owners.json` giving each its branch, with `if_version`) · ops `puppet.render` · world `world_change` · check: the trunk renders as before · search: "assemble by merge", "owners.json"
5. **Build parts-art** on its own branch (`assets/parts/body.png`: the cut-out body, the PNG the rig pivots on; rendered alone with the trunk's op and params) · ops `puppet.render`, `motion.retarget`, `face.from_audio` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an outline around every part (`lines.density` 1 to 20); flat paper fills with a light tooth (`texture.grain` 0.2 to 1.5); flat fills, no litho or dry-brush grain (`tone.flat_share` at least 85) · search: "2d cut-out parts art"
6. **Build rig** on its own branch (`src/rig.json`: bones, pivots and draw order; rendered alone with the trunk's op and params) · ops `puppet.render`, `motion.retarget`, `face.from_audio` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an outline around every part (`lines.density` 1 to 20); flat paper fills with a light tooth (`texture.grain` 0.2 to 1.5); flat fills, no litho or dry-brush grain (`tone.flat_share` at least 85) · search: "2d cut-out rig"
7. **Build motion** on its own branch (`src/wave.curves.jsonl`: the curves of the wave; rendered alone with the trunk's op and params) · ops `puppet.render`, `motion.retarget`, `face.from_audio` · world `world_branch`, `world_change` · check: Signature: run `measure.grade` with `style: "2d-cut-out-and-rigged-puppet"` on each still; it checks an outline around every part (`lines.density` 1 to 20); flat paper fills with a light tooth (`texture.grain` 0.2 to 1.5); flat fills, no litho or dry-brush grain (`tone.flat_share` at least 85) · search: "2d cut-out motion"
8. **Assemble** (Assemble by merge below) · ops `puppet.render` · world `world_merge` · check: the head holds all three parts and the check of the build steps passes after every merge · search: "merge conflict", "render-box-merge"
9. **Finish** (Grade and finish, then Sound, one version each) · ops `measure.motion`, `face.readback` · world `world_change` · check: every item under Checks, legible text included · search: "2D cut-out and rigged puppet grade", "2D cut-out and rigged puppet sound"
10. **Deliver** · world `world_tag` · check: the tag names the version and the checks that passed · search: "world_tag checks"

### Assemble by merge

`parts-art` builds `assets/parts/body.png`; `rig` builds `src/rig.json`; `motion` builds `src/wave.curves.jsonl` · merge order: art first (the rig pivots sit on its pixels), then the rig, then the motion curves; one `world_merge {world_id, theirs, if_head}` a part, with theirs `{world: <the part branch's world id>}`, the new head rendered and checked before the next · clash rule: a pivot both the art and the rig moved belongs to the rig; a PNG never merges, so a part both changed is `take_ours` or `take_theirs` by the silhouette check. The agent's session decides and merges; nothing merges by itself. Each part writes only its own path or fenced block, so each merge should answer `merged`, a version with two parents; `already` means nothing to do; `conflicted` (the trunk head unchanged) means a part wrote outside its own or a shared file moved: read each `conflicts/<n>.json` (its `rule` and `choices`), settle the merge branch by the clash rule above with `skills/render-box-merge/SKILL.md`, the files deleted, then `world_promote`.

### Branch to compare

Branch `take-a` and `take-b` from the look version with `world_branch {world_id, name}`: take-a writes the Bone-rigged vector mascot sub-look's values into `src/look.md`, take-b the Swap-image avatar values (Sub-looks above). Render both with one op and one set of params; `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` shows where they differ, and `world_compare {world_id, candidates, verifiers}` ranks them when each holds its measure reports. Pick the take the brief asks for that passes the look check, then `world_promote {world_id, branch, if_head}` with that take's world id.
