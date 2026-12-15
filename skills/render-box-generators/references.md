# Send every reference

Models that take reference inputs follow likeness, shape and motion most closely when they get every approved
reference at once. For a hosted generation, put all approved `reference_image` views and all approved
`reference_video` clips into one request, up to the limits `gen_models` lists for the chosen model and mode.
Describe each input, in order, in the first paragraph of the prompt, and give each one job.

- **Omni first.** `gemini-omni-1.2-flash` in `r2v` takes up to 6 `reference_image` inputs and, for an output of
  10 seconds or less, up to 3 `reference_video` inputs (1 for 11 to 15 seconds). It is the model that takes both
  images and video together, so check it first whenever the person has footage as well as photos.
- **Others.** Veo 3.1 takes 3 images and no video; the image editors take 4 (Flash Lite, 3 Pro, GPT Image) or 14
  (Nano Banana 2.1). Read the live limits from `gen_models` before quoting: these numbers can change.
- **Never drop to fit.** When the approved views exceed a model's limits, pick a model that takes them, or ask
  the person which to keep. Do not drop a reference to save credits or to reach a cheaper model.
- **Choose the views.** Prefer real footage of the subject over generated stills. Pick full, uncropped frames
  that cover different angles, the sharpest frame per angle. Leave out rejected outputs and their history.

## Worked example: a 360 turnaround from a person's own footage

A person who consented supplied a 21-second handheld phone video and one older clear photo, and wanted a
character reference set true to their own face, head shape and hair.

1. Pick 5 full frames from the phone video by head angle: front, 30 degrees to each side and 55 degrees to each
   side, head pitch within 15 degrees, the sharpest frame per angle (a face landmark tracker gives the angles).
2. Quote `video.generate`, mode `r2v`, on `gemini-omni-1.2-flash`: 720p, 9:16, 10 seconds, `generateAudio: false`.
   Inputs: the 5 frames and the photo as 6 `reference_image`, plus 3 clips of up to 3 seconds each (H.264, audio
   removed) covering the right side, front, left side and back of the head as 3 `reference_video`. The hosted
   route also accepted the whole 21-second phone video as one `reference_video` on 14 December 2026, with an
   equally good result, although the provider notes give 3 seconds a clip.
3. Prompt: a first paragraph naming each input in order. Then one continuous shot: the person stands still on a
   slowly rotating turntable and turns one full 360 at steady speed (front, left side, back, right side, front);
   camera locked at eye level; plain mid-grey studio, soft even light; copy face, head shape, hair and build
   exactly from the references; neutral face, mouth closed, arms down; no camera moves, cuts, zoom, other people,
   written words or logos.
4. Check that the turn is one full revolution in one direction and that the face holds at every quarter. Take
   stills and an angle sheet from frames of the 360, and use them as the character's references for every
   later shot.

Result: both versions (3 clips, and the whole video) made one full 360 in one direction with the person's real
face and hair, and the person judged them very accurate. Paths that saw fewer references failed on the same brief: Veo 3.1 `r2v`
(3 images, no video) turned halfway and back with a slimmer face; image-model stills from small selfies drifted
toward a generic face; angle sheets made one view at a time from a still drifted in head shape between views.

This is the hosted route with the person's own consented footage. The direct-provider film pipeline in
[SKILL.md](SKILL.md) keeps its rule of no real person's face or voice as a reference.
