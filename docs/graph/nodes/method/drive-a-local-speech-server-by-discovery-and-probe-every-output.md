# Drive a local speech server by discovery and probe every output

Method · `method:drive-a-local-speech-server-by-discovery-and-probe-every-output`

Before generating speech or transcripts through a local voice backend, check health, read its OpenAPI and voice list, use discovered ids, and decode each saved file before reporting it as audio.

- Source: https://github.com/debpalash/voicestudio/blob/99d8bd7ec8aa5ffefddad6a49c0649232b18641a/skills/voicestudio/SKILL.md
- First published 2026-04-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/debpalash/VoiceStudio)
- Also called: OpenAI-compatible speech endpoint, local TTS API, voice studio skill

## When to use

An agent must produce narration, dubbing or transcripts through a locally running TTS/ASR service.

## Decide

Trust only what the running server reports (voices, engines, schema); treat compatibility voice names as aliases, not real voices.

## Inputs

Backend address; text or audio input; chosen voice id from discovery.

## Method

GET the health endpoint; fetch the OpenAPI document and the voice list; choose a saved voice id rather than an alias. POST the request with failure on HTTP errors so an error body is not written as audio. Probe the output (decode, read duration and format). For async jobs poll until done and verify the result file. Report path, duration and format; treat 401/403 as an auth failure, never disable auth.

## Expected artifact

Saved audio or transcript files with probed duration and format.

## Check

Probe decodes the full file; duration is plausible for the text; job status is complete.

## Failure clue

A JSON error saved with a .wav name; a promised voice that the server does not have; a timeout reported as success.

## Provenance

debpalash/VoiceStudio skills/voicestudio/SKILL.md @99d8bd7e

## Links

- part of [VoiceStudio](../repo/debpalash--voicestudio.md) (`repo:debpalash/voicestudio`): method:drive-a-local-speech-server-by-discovery-and-probe-every-output provenance names 'debpalash voicestudio'
- uses [WAV audio](../format/wav.md) (`format:wav`): method:drive-a-local-speech-server-by-discovery-and-probe-every-output failure_clue names 'wav'
