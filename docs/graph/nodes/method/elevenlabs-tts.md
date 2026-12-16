# Text-to-speech generation with config kept out of the skill

Method · `method:elevenlabs-tts`

Generate TTS audio from scripts using request-level settings while reading keys from the environment and voice profiles from local config, never storing personal or account data in the skill or mutating saved voice settings.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/elevenlabs-tts/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: narration, tts, voiceover
- 'tts' also names, in rank order: `op:audio.speak`

## When to use

Narration or voiceover from a hosted TTS provider.

## Decide

Keep the skill generic; account data lives outside it.

## Inputs

Script text, local voice profile config, API key in env.

## Method

Load key from env; load profile by name from local JSON; send text with per-request settings; save audio; report voice used.

## Expected artifact

Audio files per script section.

## Check

Files exist, durations plausible, no secrets in the skill folder.

## Failure clue

API keys or voice ids committed in the skill, account voice settings changed.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/elevenlabs-tts/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:elevenlabs-tts provenance names 'mengto skills'
- uses [audio.speak](../op/audio.speak.md) (`op:audio.speak`): method:elevenlabs-tts summary names 'tts'
