---
name: render-box-character-sheet-from-references
description: Make a character sheet from multimodal references on the hosted service - an omni model generates a 360 degree turnaround video of the character speaking varied lines with varied expressions, then views, expressions and a voice card are pulled from it and kept as world files that condition every later shot. Use it for "character sheet from these photos", "turnaround of my mascot", "make my character consistent across shots", "model sheet with expressions and voice". Not for a still portrait made to talk, a game-ready 3D model or a real person's likeness.
---

# Character sheet from references (hosted, frontier first)

A character sheet is the one source every later generation reads: storyboard frames, shots and talking footage.
On the hosted service make it from a generated performance, not from stills. A still with animated lips gives an
image that talks, not a character: no head turn, no body, no second angle to condition a later shot. This chain
follows [Hosted: frontier first](../render-box-generators/SKILL.md#hosted-frontier-first). For an invented
character only; no real person's face or voice without their recorded consent.

## The chain

1. **Gather the references.** One to six approved images of the character (front first, then three-quarter, side,
   back, full body), a palette, a few lines of what the character says and how. Count the image views as
   `referenceImageCount`. A sketch, a 3D render and a photo of a figure all count as views.
2. **Turnaround performance (rung 1, one shot).** Ask `gen_models` with modality video generate, mode r2v, the
   reference count and the duration, in plain words: "new shot of an invented character turning a full circle on
   the spot while speaking these lines with changing expressions; the reference images are identity guides".
   Name the mode and the modality: a brief without them was routed to a mode that takes no reference images.
   Take the listed model with the most reference views and the longest duration for r2v, with generated audio on.
   The prompt: neutral even light, plain mid-grey ground, locked camera at chest height, one slow 360 degree turn
   at constant speed taking at least 9 seconds (a faster turn makes the model roll the camera), the lines spoken in
   order, one expression change a line (calm, glad, doubtful, surprised, serious), mouth visible, no written words
   anywhere. Try this combined take once, at the lowest resolution: no published workflow read yet shows one take
   holding the turn, the speech and the expressions together (one proof on an invented robot held all three in one
H s take at 360p: a full turn, three lines heard word for word, an expression a line).
   **When the combined take fails, split it** (still rung 1): a turn take (locked camera, one constant turn of at
   least 9 s, speech optional), or locked views joined by hard cuts (front, three-quarter, side, back) when an orbit
   will not hold; and a speaking take to camera with the lines and named expressions, which carries the voice.
3. **Pull the sheet from the takes.** `video.frames` at the sharpest frame near each 45 degree view (or one a cut),
   not at evenly spaced times, which land on blurred mid-swing frames, and at the peak of each expression; `image.sheet` lays them out. Cut the speech out of the take
   (`audio.separate` when the generated audio carries a bed) for the voice sample.
4. **Voice card.** Transcribe the sample (`audio.transcribe`) and place the known lines on it (`audio.align`);
   keep the sample, its words and timings. When the generated voice is not the voice wanted, design one on a
   hosted voice model (voice design) or pick a stock voice, and record which; never clone a voice without consent.
5. **Assemble the sheet as world files.** In `assets/sheet/`: the eight turn views, the expression set, a palette
   swatch file, a proportions note (head heights, eye line), the voice card (sample, transcript, timings, the
   voice id or design prompt) and `src/sheet.md` listing every file, its time in the take and the take's job id.
   Renders and contact sheets stay outside the world; the chosen views are originals and go in `assets/`.
6. **Condition everything after.** Every storyboard frame, shot and talking-head take sends the sheet's views as
   reference images (strongest view for the shot first) and the voice card's voice, as images only: the turnaround take sent as a reference video beside the sheet
   made the omni model return no video, twice. The sheet alone kept the voice (speaker match 0.35 or more). See
   `render-box-storyboard-from-character-sheet` and `render-box-natural-talking-head`.

## Checks (measured first, then seen)

- **Identity on the front views:** `video.face_match` of the take against the front reference; the front-facing
  stills at 0.363 or more (the SFace figure for the same face). Back views carry no face; judge them by eye. A character with no human face (a robot, an animal, a
  mascot): `measure.visual` of each pulled view against its reference view instead.
- **It really turns:** `video.pose_track` with face tracking: the face is found at the start, lost through the back
  half and found again at the end. A face found on every frame means the head never turned.
- **It really moves while it speaks:** the head and shoulders move during each line, not only the mouth; compare
  the face landmarks between lines. Treat a take whose head is still while the mouth moves as failed.
- **Voice:** `audio.speaker_match` of each later line against the voice card's sample, 0.25 or more on every
  window; `audio.voice_consistency` across the sheet's lines.
- **Sides:** a detail on one side (a badge, a scar, a parting) is on that side at the front and at the back view.
- **Seen:** design held across the turn (silhouette, colours, accessories on the right side), the camera level, no extra fingers, no
  melting at the back, no words.

## Edit rung

When a take nearly passes: a hosted video edit (multi turn on the accepted job, or edit) to fix one thing, such as a
wrong colour or a lost accessory; an image edit (r2i) on the pulled still for a view that drifted, sent with the
other views; `audio.clean` on the sample. Change one cause a branch and keep the parent if the edit loses.

## Replace rung

Two failed edits on the same check: build the sheet by the code route of
`render-box-character-showcase-and-turnaround` (a Blender turntable of a built figure or a 2D puppet turnaround),
and voice the card with a hosted speech model. On the open engine alone, that code route is the first rung.

## How it fails

- A brief with no modality and mode was routed to a mode that refuses reference images: name video generate r2v.
- Asking for "a character sheet image" (image generate, character sheet mode) gives one still of several poses
  with no voice and drifting details; useful as an early look, not as the sheet that conditions shots.
- Animating one still (`video.portrait_speak`, the lip-sync family) gives a face that talks without turning: the
  fake look an earlier trial produced. Those operations repair words on moving footage only.
- Too many lines for one turn: the turn rushes or stops. Two or three short lines a take, two takes if needed.
- Spend: quote first (`gen_quote`), show the credits, start only on the person's yes.
