# Cut a long video into a 60-second vertical short with a twin

Method · `method:long-video-to-short`

Script the useful part in the creator's own voice, voice it, time captions and sections from that audio, put the creator on camera as their avatar twin, export under platform limits, check, judge and cut two versions.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/long-video-to-short/SKILL.md
- Also called: long to short, vertical short

## When to use

A finished long video needs a 60-second 9:16 short for Reels, Shorts and TikTok.

## Decide

One audio file times everything so cuts cannot drift; never a general video model's draft of the face.

## Inputs

Long video, cloned voice, trained twin.

## Method

Pick the best teaching moment; script; voice; derive section lengths in frames from the audio; render twin lines; compose; join under the voice at -14 LUFS; two-pass encode under 30 MB; run file checks; blind judges; produce two cuts; save posts paused for approval.

## Expected artifact

Two 1080x1920 60 fps shorts under 30 MB.

## Check

File checks plus blind judges, then the creator's yes.

## Failure clue

Captions drifting after re-voicing without redoing timings.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/long-video-to-short/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [audio.measure](../op/audio.measure.md) (`op:audio.measure`)

## Linked from

- [Vertical short export spec check](../verifier/vertical-short-export-spec.md) (`verifier:vertical-short-export-spec`) verifies this
