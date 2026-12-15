---
name: render-box-natural-talking-head
description: Make natural talking-head footage of an invented character on the hosted service - generate the whole performance (head turns, eyes, shoulders and hands moving with the words) from the character sheet, then fit the voice and repair only drifting words. Use it for "make this portrait talk", "a presenter saying this script", "talking head of my mascot", "spokesperson video". Not for animating the lips of a still, a real person's face, or a filmed presenter who only needs cleaning up.
---

# Natural talking head (hosted, frontier first)

People read a talking head by the whole body: the head turns and nods on stressed words, the eyes move, the
shoulders breathe, the hands come up. A still portrait whose lips move reads as fake. On the hosted service generate
the performance, following [Hosted: frontier first](../render-box-generators/SKILL.md#hosted-frontier-first).
Lip-sync operations only repair words on footage that already moves.

## Before

The character sheet from `render-box-character-sheet-from-references` (views, expressions, voice card). Given only
one portrait, make the sheet first: the turnaround is what lets later shots turn the head. The script, split into
lines of one breath that fit the clip: about 3.5 words a second plus pauses. For a filmed presenter use `render-box-talking-presenter` instead.

## The chain

1. **Performance (rung 1).** `gen_models` with modality video generate, mode r2v, the sheet's views as reference
   images (the view closest to the shot's angle first). Prompt: framing (medium close-up, mouth and hands in frame),
   light from the sheet, the line in quotes, how it is said, and the body: "turns toward the camera on the first
   word, nods on the stress, hands open on the last phrase, blinks naturally". Generated audio on, so the lips
   follow the model's own speech. One line a clip, within the model's duration limit. Keep it restrained: about one gesture a beat
   and one head move a line. Makers disagree on how much body to write, so the two low-resolution takes are one
   with many cues and one with few; judge them side by side. Ask for "no subtitles or captions" as well as no written
   words: in the proof, the take with many cues burned the quoted line in as a subtitle and failed.
2. **Voice.** Keep the generated speech when `audio.speaker_match` against the voice card is 0.25 or more on every
   window. Otherwise speak the line on a hosted speech model with the card's voice, then repair the mouth (step 4).
   Across a cut, one voice for the character: give the recorded line as the audio reference before the take where
   the listed model takes one, or pass every clip through the same voice afterwards and test both.
3. **Align.** `audio.align` places the script's words on the take; `face.readback` with the transcript gives the
   mouth timing against them: within 1 frame passes.
4. **Repair words only.** Where readback drifts on a few words, `video.lip_sync` on that span of the moving take, or
   a hosted video edit that names the words. Never run lip sync over a still or a whole frozen take.
5. **Cut and finish in Render Box:** cut on breaths (`measure.cuts`), captions and type in code, grade, mix.

## Checks

- **Moves while it speaks:** `video.pose_track` face landmarks move during every line, head and not only the mouth;
  a still head with a moving mouth fails, whatever the sync number.
- **Identity:** `video.face_match` against the sheet's front view, 0.363 or more on the worst still. A non-human face:
  `measure.visual` against the sheet view.
- **Voice:** `audio.speaker_match` 0.25 or more against the voice card; `audio.voice_consistency` across lines.
- **Sync:** `face.readback` within 1 frame; closures on p, b and m.
- **Seen:** eyes alive, no frozen shoulders, hands whole, no words in the frame.

## Edit and replace

Edit: a hosted video edit (multi turn) on the accepted take for one fault; `video.face_restore` only on a soft face
of a moving take. Replace after two failed edits: the code route of `render-box-talking-presenter` (a built host in
Blender with face curves), voiced by the card's voice.

## How it fails

- `video.portrait_speak` and `video.portrait_animate` on a single portrait: a talking image, not a person. Use them
  only when the person asks for exactly that, and say what it will look like.
- A long line in one clip rushes the speech; split at the breath.
- Generated speech replaced by another voice without repairing the mouth: visible drift.
