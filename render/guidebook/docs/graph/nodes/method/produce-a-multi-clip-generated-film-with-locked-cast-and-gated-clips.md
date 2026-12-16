# Produce a multi-clip generated film with a locked cast and gated clips

Method · `method:produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips`

Turn a script into a coherent generated video: intake decides the plan, lock cast, plates and props as references before spending, trial one beat, batch in pairs, accept no clip without measured gates and an in-order temporal review.

- Source: https://github.com/ffroliva/gflow-cli/blob/4e1821b303ce87f7408ff015fcd91421fb1e6816/plugins/gflow/skills/video-production/SKILL.md
- First published 2026-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/ffroliva/gflow-cli)
- Also called: clip continuity, consistent actors, i2v production, talking head generation, veo multi-shot film

## When to use

A request for a finished multi-shot generated video with recurring people, places or props, or clips came back drifting, rushed or out of sync.

## Decide

Answer intake first (deliverable, on-camera speech, audio fate, captions, locations, cast, props, aspect, budget); one face-bearing reference per generation; image-to-video from an approved still for staged objects; strip unwanted generated audio at assembly.

## Inputs

Script, approved stills and character references, per-beat prompts with dialogue budgeted to clip length.

## Method

Confirm the host lane; create the project; build cast and plate sheets; generate one beat and run gates; fix the template; continue two beats per call; assemble with ffmpeg (fps mode, subtitles); run gates on each clip and the cut.

## Expected artifact

Per-beat clips, an assembled MP4 and a gate report per clip.

## Check

Gate thresholds on stream lengths, speech onset, face motion, lip-sync lag, transcript word hits and loudness, then a 1 fps strip read in order for temporal defects.

## Failure clue

Prop or background grows across seconds, identity or wardrobe swaps, speech cut off, accepted from one frame.

## Provenance

https://github.com/ffroliva/gflow-cli plugins/gflow/skills/video-production/SKILL.md; examples/avatar-video/

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`): method:produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips provenance names 'ffroliva gflow cli'
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips method names 'ffmpeg'
- uses [Google Flow](../project/google-flow.md) (`project:google-flow`): read in ffroliva/gflow-cli at 4e1821b303ce: examples/avatar-video/make_video.sh names 'flow'

## Linked from

- [Generated clip QA: A/V drift, lip sync and temporal strip](../verifier/generated-clip-qa-av-drift-lipsync-and-temporal-strip.md) (`verifier:generated-clip-qa-av-drift-lipsync-and-temporal-strip`) verifies this
