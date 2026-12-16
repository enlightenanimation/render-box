# Generate game SFX loops and check the seam

Method · `method:generate-game-sfx-loops-and-check-the-seam`

Prompt a text-to-sound model with source, action and space, one sound per call and a shared style phrase per pack; treat the returned length as the loop length, verify the loop seam with a click check, crossfade only clicks, and deliver by destination format.

- Source: https://github.com/nousresearch/hermes-official-plugins/blob/006253fa6fd766b05461b44b28aa613111be701b/elevenlabs-sound-effects/skills/elevenlabs-sound-design/SKILL.md
- First published 2026-10-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/NousResearch/hermes-official-plugins)
- Also called: game sfx variations, loop click check, seamless audio loop, sound effect prompt

## When to use

A game, UI or video needs generated one-shots, variation sets or seamless ambience loops.

## Decide

WAV for one-shots and editing, OGG for engine loops, MP3 only for chat; mono for positional sounds; never MP3 for gapless loops.

## Inputs

Sound description, destination (engine, editor, chat), duration or tempo, number of takes.

## Method

Write the prompt as source + action + surface/space, add sequence words for ordered events and destination hints such as dry or single hit. Make one call per take, repeating a style phrase across a pack. For loops request loop mode and a bar-length duration, then read the returned length and report the real tempo instead of cutting to the bar. Run a seam check on the delivered file; if it clicks, crossfade end into start and re-check; never fade loop edges. Convert per destination and prefer WAV if the lossy file clicks.

## Expected artifact

A set of sound files with measured lengths and a seam verdict for each loop.

## Check

Loop seam check reports seamless on the delivered file; measured length is what is quoted.

## Failure clue

Fade-in/out applied to a loop (silence dip each repeat) or MP3 padding causing a gap.

## Provenance

nousresearch/hermes-official-plugins elevenlabs-sound-effects/skills/elevenlabs-sound-design/SKILL.md

## Links

- part of [Hermes official plugins](../repo/nousresearch--hermes-official-plugins.md) (`repo:nousresearch/hermes-official-plugins`): method:generate-game-sfx-loops-and-check-the-seam provenance names 'nousresearch hermes official plugins'
- uses [WAV audio](../format/wav.md) (`format:wav`): method:generate-game-sfx-loops-and-check-the-seam decision names 'wav'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in nousresearch/hermes-official-plugins at 49283ed8d9b2: elevenlabs-sound-effects/skills/elevenlabs-sound-design/SKILL.md names 'ffmpeg'
