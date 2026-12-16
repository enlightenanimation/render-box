# Sharp lip sync

`video.lip_sync.sharp` makes a filmed face say a new line with the mouth drawn at 512 pixels. It is the second of two
routes. Use it only on a person's own face and voice, with the documented consent of the person shown and of the
voice, as for every people operation ([Models that run on your machine](ml-models.md#faces-and-voices)).

## Which route

| | Light: `video.lip_sync` | Sharp: `video.lip_sync.sharp` |
| --- | --- | --- |
| Model | MuseTalk 1.5 (MIT), in the image | LatentSync 1.6 (code Apache-2.0, weights OpenRAIL++), pulled on demand |
| Mouth drawn at | 256 pixels | 512 pixels |
| Use it when | the face is under about 500 pixels wide, or you are trying lines | a close-up, where teeth and lips must hold |
| Weights | 1 GB or less, in the image | 4.7 GiB, not in any image |
| Speed | measured: 81 frames of 720p in 66 s on an L4 | not measured on any machine yet |

Try a line on the light route first. Move to the sharp one when the shot is a close-up and the light take's
`out/report.json` is clean but the mouth looks soft.

## The call

```json
{"op": "video.lip_sync.sharp", "opVersion": 1,
 "params": {"video": "in/face.mp4", "audio": "in/line.wav", "transcript": "in/transcript.json"}}
```

`video` is one shot where the speaker faces the camera; cut at shot changes first. `audio` is the person's own line.
`transcript` is optional: `audio.transcribe`'s `transcript.json` for the line. `overlap` (default 4, 0 to 8) is how
many frames two neighbouring windows share. `steps` (20), `guidance` (1.5) and `seed` (1247) are the model's own.
At most `max_frames` frames (default 300, up to 900). `trim` false keeps the rest of the shot after the line.

## What it does

1. Follows the largest face with MediaPipe's landmarker, as the light route does. The publisher's own pipeline finds
   faces with InsightFace, whose models are for non-commercial research only; that part is never loaded.
2. Turns and scales each frame's face onto the model's 512 pixel square from three points (both brows and the nose),
   steadied over five frames.
3. Draws sixteen frames at a time. A long clip goes in windows that share `overlap` frames. A shared frame is the
   weighted mean of both drawings and every window starts from the same noise, so a join is a short ramp, not a step.
4. Puts back only the part the model drew, feathered, at the face's own size and angle. Every other pixel is the
   source's. The line becomes the clip's sound.
5. Reads the result back.

## What it writes

- `out/lip_sync.mp4`: the shot with the new mouth and the line as its sound.
- `out/matte.mp4`: white where the frame was replaced.
- `out/report.json`:
  - `frames_drawn`, `model_calls`, `joins`, `face_square_px` (how many source pixels the model's square covers).
  - `join_flicker`: how much more the mouth changes at the joins between windows than between them. About 1 is
    steady. Above 1.5 the report warns: raise `overlap` or watch the joins.
  - `mouth_follows_line`: the lag and correlation of the mouth's opening against the line's loudness, before and after.
  - `closure`, with a transcript: at each p, b and m of the line, whether the lips closed within two frames, before
    and after. This is the same measure `face.readback` reports.
  - `warnings`, in words: a small face (the light route would do), a frame rate far from the 25 the model learned,
    weak following, lips that stayed open.

## The weights

The 4.7 GiB U-Net is named in `images/weights/latentsync-1.6.json` with the publisher's own size and SHA-256. It is
not in any image. An engine mirrors the set once into its own store; the first call on a fresh machine pulls it,
checks the hash and keeps it on that machine's disk. An engine that has not mirrored it refuses the call with
`WEIGHTS_NOT_MIRRORED:latentsync-1.6` before any decode. See [weights on demand](weights-on-demand.md).

The model's code (Apache-2.0) is a folder in the hosted GPU image; an image without it refuses `NOT_IN_IMAGE`. The
image's own sd-vae-ft-mse and Whisper tiny are reused.

Licence: the weights are published under OpenRAIL++, which allows commercial use and bans a list of uses. Read it
before you ship a take: <https://huggingface.co/ByteDance/LatentSync-1.6>.

## What is not proven yet

No real model has run. The tests use a fake model and prove the windows, the joins, the square and the way back, the
matte, the refusal and the measures. Only a GPU machine with the weights can show how the mouth looks, whether the
three-point placement matches what the model learned, how much memory it takes (the publisher says about 18 GB) and
how long a call takes. The rule that a warm call takes under 30 seconds on a G4 is not yet measured for this route.

## After the mouth

A mouth drawn at 512 pixels can still be softer than the filmed face round it, or step in detail at its edge. Pass the
call's `out/matte.mp4` as `matte` to `video.face_restore` (the person's same consent record): RestoreFormer++ then
reaches only the drawn mouth, grown and feathered, and every other pixel stays the source's. Its report's
`after_mouth` gives the mouth's flicker against the source's (steady at a ratio of 1.25 or less) and the mouth's
sharpness over that of the ring of face round it, before and after (under 1, the mouth is the softer). Tested with a
stand-in model only.
