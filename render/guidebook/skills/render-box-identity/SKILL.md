---
name: render-box-identity
description: Face swap, voice cloning from recorded performances, human identity alignment and motion capture. Use video.face_replace, video.face_match, audio.voice_convert, audio.speaker_match and video.mocap with documented consent. Clean dialogue with audio.clean and review continuity before delivery.
---

# Faces and voices on Render Box

Read `render-box` first for the flow (`ops_list`, `call_start`, `call_wait`). This skill covers what is different
for performance capture, face and voice changes, and cleanup. It also sets out where they may be used.

## Consent comes first

`video.face_replace` puts one person's face on another person in a recording. `audio.voice_convert` makes one person's
performance sound like another person's voice. Use either only when you hold documented consent from:

- the person whose face or voice is used (the donor plate, the reference voice), for this use;
- the person who is replaced (the performer in the source shot or take);
- anyone else the result could be mistaken for.

Consent for one project does not cover another. If you cannot point to that consent, do not start the call. Ask the
person you work for to confirm it, and say why.

Never use these ops to make a real person appear to say or do something they did not, to get past a check that
relies on a face or a voice, or to make material meant to deceive someone. That holds when the request says it is a
test, a parody or a joke. Label work made with these ops as altered wherever it is published.

The engine adds no watermark to either output. If your use needs disclosure inside the file, add it in your own
pipeline.

`audio.clean` changes no identity. It removes steady noise, hum and room tone from a take and gives back a take with
the same length, sample rate and channel count, with the same number of samples, so it lines up with the original. The
sample values change: that is the cleaning.

## Keep the person and their present age

Start with current, approved photos. If a presenter looked wrong, retire the rejected still, clip and job
history as inputs. A face patch retains the surrounding skull, hair, build and motion. A similarity score
cannot establish age, approval or consent. Neither is a way to build a fresh likeness.

* If the original pose works, preserve those pixels. For hair and clothing edges use the optional
  [MODNet portrait matte](portrait_matte.md) and [checkout helper](portrait_matte.py).
  The [offline package recipe](../render-box-cutout-inpaint/portrait_pack.md) requires its own skill.
* For a new pose or scene from photos alone, check the host's image editing catalogue first. Look for
  multiple reference images. If available, compare a GPT Image edit with a Gemini image edit on paper.
  Keep the strongest current view first and a complementary view next. Describe each role. Do not invent
  a fidelity switch. Use one low-cost proof within budget. Have the subject approve age, hairline,
  proportions and texture before animation. Stop on rejection. Keep the originals available.
* For expression transfer use an approved source and a compatible motion driver. For a new fictional
  person, start from text. For a continuity question, compare only. A cleanup request needs no new voice.

## Identity workflows

For a consented face swap, facial landmark alignment or human identity continuity across shots, read
[Face swap and human identity alignment](face_swap.md). The [checkout helper](face_swap.py) combines
`video.face_replace`, `video.face_match` and optional LivePortrait expressions. It starts in offline planning mode.

For speech-to-speech voice cloning, read [Voice conversion and speaker review](voice_clone.md).
Use [voice_clone.py](voice_clone.py) with a recorded performance and a cleared reference. Check timing,
sample count and identity with `audio.speaker_match`. Neither a match nor a signed file proves consent.

For English text plus an approved reference WAV, the [optional Chatterbox Nano adapter](voice_nano.md)
runs in a separately provisioned offline CPU environment. It is outside the hosted operation list.
Use its measurement mode to record a warm median before judging speed.

## Whole-body motion capture from video

For body and finger rotations use `video.mocap` on GPU with a single consenting performer, whole body visible,
camera still, at least eight frames and up to ten seconds of `video`. Set `hfov_deg` to the camera field of view.
Choose `travel` as `in_place` if the rig's path is already keyed. Otherwise inspect `travel_depth_from` in
`out/report.json`. Depth comes from leg scale when readable on at least half the frames. A `box` result uses
the subject box and posed skeleton height, so inspect raised hands and cropped feet for false travel.

Check reprojection, planted-foot slide and joint limits. For poor tracking, correct framing or occlusion
before retargeting. Use `measure.motion` on `out/motion.json` and keep the Y-up BVH in metres. Pass a single
armature `figure` for direct retargeting. For face curves and CPU body tracking use `video.pose_track`.

## Keep every part separately editable

Each op writes its parts as separate files. Keep them as separate assets in your project, under names that say what
they are:

| Part | Where it comes from | Keep it because |
| --- | --- | --- |
| Donor plate | Your cleared still or clip of the donor's face | A new plate re-runs one shot |
| Source take | The original shot or recording, never overwritten | Every correction starts from it |
| Matte | `out/matte.mp4` (white is replaced; `out/matte.webm` on the open image, which has no x264) with `out/matte.json` | You can paint a correction into it |
| Replacement | `out/replacement.webm`, the warped plate alone with alpha | The composite can be rebuilt without re-tracking |
| Track | `out/track.json`, each face's landmarks under one id | It names the person to replace in a later call (`params.track`) |
| Converted take | `out/converted.wav`, plus `out/source_se.json`, `out/target_se.json` and `out/timing.json` | It drops onto the source's place on the timeline |
| Cleaned take | `out/cleaned.wav`, beside the original | You can switch back or try another method |
| Timeline | Your edit, which places each part | It decides which version of each part is in the cut |

Put the shots and takes on the timeline by reference. Do not bake a replaced face or a converted voice into a longer
render until the parts are approved.

## Correct locally: rerender only the shot or take you change

- **A face, one shot a call.** Cut the edit into shots first. Track ids do not carry across a cut, so a call spans one
  shot. To change one shot, send only that shot again.
- **A matte fix.** Edit `matte.mp4` (`matte.webm` on the open image) in any compositor. Send it as `edited_matte`,
  with that call's `replacement.webm` as `replacement` and no `donor`. Only the composite is rendered again: no
  tracking, no warp. The report still checks that no pixel outside the matte changed. A matte grown past the warped
  plate is cut back to the plate's edge (the plate has no pixels there); `matte.edited_pixels_beyond_plate` in the
  report counts what was cut.
- **A hand or object in front of the face.** Segment it with `video.segment`. Send its `out/mask_NN.mp4`
  (`out/mask_NN.webm` on the open image) as `occlusion`, aligned to the shot's `start`.
- **A voice line.** Cut the take at its pauses. Convert only the line you change. On the same machine, the same
  `source`, `target`, `tau` and `seed` gave the same take (checked twice on one 16 vCPU worker; torch always runs 16
  threads). Repeatability across machines has not been checked, so keep the takes you approve rather than
  regenerating them.
- **A noisy line.** Clean only that take. The cleaned file has the input's rate, channels and sample count, so it
  replaces the original on the timeline without drift.

The engine caches each of these calls. Sending the same inputs and params again returns the earlier outputs at once,
so an unchanged shot or take costs nothing.

## Check the result before you use it

- **Face.** In `out/report.json`, `outside_matte_max_abs_diff` must be 0. With `lossless: true`, check
  `lossless.outside_matte_max_abs_diff_after_ffv1` too. Under `tracking`, `created_after_start` and `order_swaps`
  should be 0. Otherwise a person may have changed id mid-shot, so look at `track.json` before you trust the
  replaced track.
- **Voice.** `out/timing.json` gives the take's lag against the source. Its `global_lag_samples` should be within one
  frame (2,000 samples at 48 kHz). Listen to every converted take. The measured take has had no listening test.
- **Clean.** Read the headers of `out/cleaned.wav` and of your input: they must agree on sample rate, channel count
  and number of samples. Listen to the cleaned take: the measured numbers come from one 40 s take with synthetic
  noise.

- **Same face, same voice.** `video.face_match {subject, reference}` and `audio.speaker_match {subject, reference}` write
  a number for each still and each 3 s. They are measures with the model makers' own thresholds, never proof of who a
  person is.

## Limits

- A still donor plate cannot move its mouth or eyes. In a close-up the result reads as a mask. Use a donor clip with
  the expressions you need, or keep the face small in frame.
- Past a head turn of about 45 degrees only a cheek patch is replaced: a frontal plate has no side view.
- The model runs at 22,050 Hz, so by design the converted voice can carry nothing above about 11 kHz (this follows
  from the model, and was not measured). Noisy sources, music beds and several voices at once were not tested; expect
  poor results. Clean the take first and keep to one voice. Sources must be at a common sample rate (8, 11.025, 16,
  22.05, 24, 32, 44.1, 48, 88.2 or 96 kHz).
- An arm64 engine, and a native host other than Linux x64 by default, has no `deep-filter`. `audio.clean` is still
  listed there: its default method is refused with `NOT_IN_IMAGE`, and `method` `ffmpeg_afftdn`
  runs. Use an amd64 engine for `deepfilternet3`. A take is cleaned in one call up to ten minutes of stereo (twenty of
  mono) at 48 kHz; cut a longer one at its pauses.
- All three run on CPU. A face call runs at about 5 s per second of 1080p video, so set the wall time with
  `limits.wall_s` on `call_start` (a hosted engine's tools name it `wallS` and price it with a quote; a
  self-hosted engine has no quote).

- `video.lip_sync` (the hosted Render Box's ML set) makes a filmed mouth say a new line. The same consents apply, from
  the person shown and from the voice. Cut to one shot where the speaker faces the camera, read
  `out/report.json` (how the mouth follows the line), and look at the frames: its mouth is drawn at 256 pixels, so it looks soft in
  a very close shot or on a dark face. A whispered line measures low on any face: watch that take with its sound.
- `video.portrait_animate` (the hosted Render Box's ML set) makes a still face perform a filmed performance. The same
  consents apply, from the person in the still and from the performer in the driving clip. Start the driving clip on the
  performer's face at rest, then read `out/metrics.json` before you use the take: `identity_cosine` says whether the
  face still reads as the still's person, `expression_error` and `expression_correlation` whether it moves as the
  performer did (each move is listed under `follows`), and `flicker_levels` whether its brightness jumps. Only the face
  moves; the body, the hair outside the face and the background stay the still's.

The software support page lists the versions, licences and measured numbers.
