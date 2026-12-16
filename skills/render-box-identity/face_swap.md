# Face swap and human identity alignment

Use [the identity skill](SKILL.md) first. This recipe is for cleared performances. Keep the donor and the performer informed about the exact edit. Document consent for this project from both people and any other affected person. Keep the rights record private, label altered footage and review every output. Do not impersonate, mislead, identify strangers or use this to make authentication decisions.

## Choose a route

| Mode | Inputs and calls | Review |
| --- | --- | --- |
| `swap` | A single shot and a cleared donor still or matching clip. `video.face_replace` uses a MediaPipe face mesh, Delaunay triangle warping, feathering and Lab colour matching. `video.face_match` compares the composite with the donor. | Look for eye or mouth mismatch. A donor clip advances one frame per frame and loops. Use the same frame rate and duration. |
| `animate` | A still donor and a driver that starts at rest. `video.portrait_animate` transfers expression with LivePortrait. After checking its metrics, use its moving plate for the swap, then compare with the original still. | Requires a GPU engine offering this operation. The recipe stops before replacement if a required portrait metric fails. |
| `align` | An existing still or clip as `--video` and the approved face reference as `--donor`. Only `video.face_match` runs. | Use for cast continuity between shots. YuNet detects the largest face and SFace aligns the crop and scores it. Supply a single-face crop. This mode returns scores only. The editable transforms come from swap or animate mode. |

A shot should show one person. For a hand or prop in front, use `--occlusion` with an aligned white-foreground mask from `video.segment`. The helper requires `--track 1`, the first and only face from the opening frame. Isolate one performer before using it. Ambiguous tracking stops assessment because the face matcher scores the largest face and cannot select a track. Stay near frontal. Strong profiles need another donor angle.

## Run from a self-hosted checkout

[face_swap.py](face_swap.py) and [identity_common.py](identity_common.py) use the checkout's `examples/common/client.py`. Use Python 3.11 or later from the repository root. This first command hashes local files and writes a blank consent form. It makes no network request.

```sh
python3 -B skills/render-box-identity/face_swap.py --project film07 --mode swap \
  --video shot.mp4 --donor plate.png --max-frames 120 > rights.json
```

Set `document` to the reference of the actual permission record. Set `donor`, `performer`, `others` and `disclosure` to true only after confirming rights and the plan to label the edit. The form records an attestation, and cannot verify legal permission. Changes to the files, project, mode, track or frame limit require a matching record. The engine receives the media under generic names. The form stays local.

With `RENDER_KEY` set for a trusted self-hosted engine and a new private review directory, enable calls explicitly.

```sh
python3 -B skills/render-box-identity/face_swap.py --project film07 --mode swap \
  --video shot.mp4 --donor plate.png --max-frames 120 \
  --consent rights.json --execute --url http://127.0.0.1:8080 --out review-shot
```

The default is 120 frames, with a maximum of 300 per swap. Each individual call has a 300-second wall limit. Multiple calls, queue time and transfers can take longer. No automatic fallback silently switches models. An engine missing a requested operation stops before upload. With a hosted agent, follow its normal skill-read, quote and approval flow for each operation. Do not pass a hosted agent credential to this script.

## Inspect the edit

- Keep `swap/matte.*`, `swap/replacement.webm`, `swap/composite.*`, `swap/report.json` and `swap/track.json` together. A zero outside-matte difference applies to the working RGB frames. Lossy delivery codecs change pixels. Treat tracks and reference faces as private.
- `swap/alignment.json` records the selected face's two eye centres, nose and mouth anchors as fitted transforms. Apply `to_512` to a working-frame column vector `[x,y,1]` for a registered 512-square view. Apply `from_512` to map an edit back. Inspect high `rmse_px` values, large turns and missing frames. Registration never substitutes another track.
- `review.json` reports the lowest cosine, its timestamp, median, missing detections and cast conflicts. Results cover one sample every 0.2 seconds, up to 240 samples. Add `--alternate other.png` to both commands for a second approved reference. A closer or equally close alternate flags that moment for review.
- Any score below 0.363, unresolved cast conflict, failed portrait blocker, empty matte, outside change or unreliable track puts the result on hold. Missing samples or a median below 0.5 prompt review. These are production heuristics. The model's [published LFW threshold](https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html) is dataset-specific. Even a high score cannot establish identity or consent. Exit 0 means consistent samples, 2 means inspect or hold, and 1 means the job stopped on an error.

## A generated face on the whole shot

When there is no filmed donor plate, use `video.face_swap` on the whole shot, never on one still: it
follows the face through the clip, puts the person's own face (`face`, one clear picture) on every frame, steadies the
result over time and keeps the sound. It is for a person's own face, with the documented consent of that person and of
the person in the clip. Read `out/report.json` before using the take: `identity.median_cosine_after` at or above 0.363
with `frames_under_it` 0, and `flicker.steady` true. If `steady` is false, raise `steady_frames` or change `seed` and
run the shot again; do not patch single frames. Its weights are pulled the first time (16.35 GB); a service that has
not mirrored them answers `WEIGHTS_NOT_MIRRORED`. No real edit has run yet: treat the first takes as a trial and look
at every one in motion.
