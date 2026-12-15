# Make a lip-synced AI avatar of yourself

Method · `method:create-ai-avatar`

Build an avatar from three separate parts: a HeyGen twin trained on your footage, your own cloned ElevenLabs voice as an audio file, and one lip-sync engine; change one part at a time and judge by stacked mouth crops.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/create-ai-avatar/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: ai avatar, digital twin video, lip sync comparison
- 'ai avatar' also names, in rank order: `skill:render-box-talking-presenter`

## When to use

Someone wants a talking avatar that passes as them for lines they never recorded.

## Decide

Keep face, voice and lip-sync apart; start on the newest engine; choose the engine whose mouth moves most like the person's.

## Inputs

A couple of minutes of consented footage, a voice clone, short scripted lines.

## Method

Pick and join takes; quote price and get a typed yes before training; synthesise the line and check its words by transcription; render on several engines; crop nose-to-chin at six moments per render and real footage and stack them; show the person.

## Expected artifact

Rendered talking clips plus a mouth-comparison sheet.

## Check

Mouth-crop sheet compared against real footage; transcript of the voice line matches the script.

## Failure clue

Judging from whole frames (every engine looks fine); changing voice and engine at once; training on someone without consent.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/create-ai-avatar/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:create-ai-avatar provenance names 'mengto skills'
- uses [ElevenLabs](../project/elevenlabs.md) (`project:elevenlabs`): method:create-ai-avatar summary names 'elevenlabs'
- uses [HeyGen](../project/heygen.md) (`project:heygen`): method:create-ai-avatar summary names 'heygen'

## Linked from

- [Stacked mouth-crop comparison](../verifier/stacked-mouth-crop-comparison.md) (`verifier:stacked-mouth-crop-comparison`) verifies this
