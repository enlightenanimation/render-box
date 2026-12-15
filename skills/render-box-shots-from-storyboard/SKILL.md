---
name: render-box-shots-from-storyboard
description: Turn approved storyboard frames into shots on the hosted service - first and last frame or reference-to-video generation with the character sheet, measured against the frames before a final. Use it for "animate my storyboard", "make the shots from these key frames", "generate each shot of the scene". Not for exact blocking or titles (use the in-engine route) or for a still made to talk.
---

# Shots from storyboard frames (hosted, frontier first)

Follows [Hosted: frontier first](../render-box-generators/SKILL.md#hosted-frontier-first). Frames are film, not
slides. The direct provider routes, inputs and gate in [direct-provider.md](../render-box-generators/direct-provider.md)
apply here too.

## The chain

1. **Pick the mode a shot.** Both ends designed: video generate first and last, with the two storyboard frames.
   Only the opening fixed: i2v. Identity and motion matter more than the exact frame: r2v with the sheet views
   and, for camera, a previs clip as reference video where the listed model takes one. Ask `gen_models` with the
   modality, the mode and the inputs; take the newest listed model with that mode and the duration needed.
2. **Draft, then final.** Lowest resolution first, 1 to 2 s of handles; the final repeats the accepted request at
   the final resolution and is measured again. A call that returns no video is refunded: send the same request once
   more before changing anything (in the proof the second try passed).
3. **Hold what must not change.** Send frames in the frame slots when pixels must match (a reference slot only
   shapes the opening); keep the camera locked in both frames, make the last by editing the first, and draw a
   changed state (emptied, shut, put back) and small details in both. Prompt only what changes. Keep the same
   character words in every prompt, at most two characters in frame, and re-anchor from the clean sheet every
   three or four shots instead of chaining last frames.
4. **Speech in a shot** follows `render-box-natural-talking-head`.
5. **Cut test.** Assemble the takes on the board's timings and read the cut, not the take.

## Checks

- `media.probe`: duration within 1 frame of the request. `video.frames` at frame 0 and the last frame against the
  storyboard frames (`measure.visual`).
- `video.face_match` against the sheet, 0.363 or more on the worst still.
- Named items (a prop, its state, a mark and its side) at the start, middle and end; frame 0 against the sent
  frame.
- Seen: the action reads, no melting, no extra limbs, no words; the shot cuts with its neighbours.

## Edit and replace

Edit: hosted video edit (edit, relight, object swap, multi turn) on the accepted job; Render Box `video.relight`,
`video.grade_match`, `video.interpolate`, `video.upscale` on the result. Replace after two failed edits: the
in-engine route (`render-box-blender`) or an engine element over a generated plate.
