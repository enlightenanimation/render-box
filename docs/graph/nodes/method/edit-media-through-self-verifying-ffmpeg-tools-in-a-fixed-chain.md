# Edit media through self-verifying FFmpeg tools in a fixed chain

Method · `method:edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain`

Let an agent edit video and audio through task tools that probe their own input, refuse what they cannot do, verify what they wrote and print a JSON result; chain colour, cut, join, silence, fit, caption, sync, audio, loudness, export, then check against the platform.

- Source: https://github.com/kajisho5/ffmpeg-skill/blob/f282621d55f25e8ded02afb369e7b996918b6854/docs/roadmap.md
- First published 2026-09-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/kajisho5/ffmpeg-skill)
- Also called: agent video editing, ffmpeg skill, loudness normalise, platform check, reel export
- 'ffmpeg skill' also names, in rank order: `repo:kajisho5/ffmpeg-skill`

## When to use

A user asks an agent to cut, reframe, caption, sync, normalise or export a video or audio file.

## Decide

One ordinary edit is one tool call with no extra probing; a delivery or three-plus steps becomes one render project; lossless remux or cut when it suffices.

## Inputs

Source media, destination platform, any caption text or transcript.

## Method

1) For simple edits run the one tool with a brief JSON result and report its wrote/verified fields. 2) For deliveries: probe, plan with dry run, run the chain in order (colour, cut, join, silence, fit, caption/overlay, sync, audio, loudness, export). 3) Check the output against the platform table and the writer's identity. 4) Verify from the writer's own probe. 5) Never overwrite sources. 6) After any picture change render a tile sheet of stills and look at it, or say pixels were not inspected. Ask only questions a probe cannot answer; never invent caption words.

## Expected artifact

Output file plus a JSON result with status, verified, measurements and the exact commands run.

## Check

Platform check passes; requested duration, aspect and LUFS match the probe; look sheet viewed.

## Failure clue

Summary line trusted over JSON numbers; a re-encode when a copy sufficed; captions rewritten to fit.

## Provenance

https://github.com/kajisho5/ffmpeg-skill/tree/f282621d55f25e8ded02afb369e7b996918b6854/SKILL.md

## Links

- part of [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`): method:edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain provenance names 'kajisho5 ffmpeg skill'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): method:edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain provenance names 'ffmpeg'
- verifies [MP4](../format/mp4.md) (`format:mp4`): read in kajisho5/ffmpeg-skill at f282621d55f2: docs/contract.md names 'mp4'

## Linked from

- [Measure first-try tool use with a blind agent](measure-first-try-tool-use-with-a-blind-agent.md) (`method:measure-first-try-tool-use-with-a-blind-agent`) verifies this
- [Probe every numeric option with zero, negative and huge values](probe-every-numeric-option-with-zero-negative-and-huge-values.md) (`method:probe-every-numeric-option-with-zero-negative-and-huge-values`) verifies this
- [Result-document claims traced to measurements](../verifier/result-document-claims-traced-to-measurements.md) (`verifier:result-document-claims-traced-to-measurements`) verifies this
