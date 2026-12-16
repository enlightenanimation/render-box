# Measured sound pass for a motion-graphics video

Method · `method:measured-sound-pass-for-a-motion-graphics-video`

Because the agent cannot hear, build a cue list from visual events, check the music's beat grid against its kick drums, land cuts on beats, place one real CC0 effect per cue from a fixed kit, mix to about -16 LUFS with true peak under -4 dBFS measured on the export, and hand the person five timestamps to check by ear.

- Source: https://github.com/barty-bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/skills/sound-effects/SKILL.md
- First published 2026-09-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Barty-Bart/motion-graphics)
- Also called: beat grid check, loudness lufs, sfx pass, sound design motion graphics

## When to use

A code-rendered motion video needs music and sound effects.

## Decide

Never claim it sounds good; measure every step; one sound per cue from the default kit unless asked.

## Inputs

Rendered video, event timeline, music track, SFX kit.

## Method

List cues from visual events; detect beats and verify against kick onsets; snap cuts to beats; place kit sounds per cue category; mix and measure integrated loudness and true peak on the exported MP4; produce frames and waveforms at cues; give five timestamps for a human check.

## Expected artifact

Final MP4 with a measured loudness report and a cue sheet.

## Check

Loudness and peak within target on the export; cue onsets align with events within a frame.

## Failure clue

Synth beeps, cues drifting off beat, loudness measured before encoding only.

## Provenance

barty-bart/motion-graphics skills/sound-effects/SKILL.md

## Links

- alternative to [Score a demo edit with offline SFX that keep one signature per device](score-a-picture-edit-with-device-consistent-sfx.md) (`method:score-a-picture-edit-with-device-consistent-sfx`): adds measured beat-grid validation and loudness targets on the exported file
- part of [motion-graphics](../repo/barty-bart--motion-graphics.md) (`repo:barty-bart/motion-graphics`): method:measured-sound-pass-for-a-motion-graphics-video provenance names 'barty bart motion graphics'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:measured-sound-pass-for-a-motion-graphics-video method names 'mp4'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in barty-bart/motion-graphics at 3d83d987d658: skills/sound-effects/SKILL.md names 'ffmpeg'
