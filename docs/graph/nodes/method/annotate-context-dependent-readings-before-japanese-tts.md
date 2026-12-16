# Annotate context-dependent readings before Japanese TTS

Method · `method:annotate-context-dependent-readings-before-japanese-tts`

Before synthesising generated Japanese dialogue, have a model mark words whose reading depends on context so the speech engine does not pick the wrong one, since dictionary front ends read them the same way everywhere.

- Source: https://github.com/maai-kyoto/maai-synth/blob/7e36d2b2472ab63c6b61376047735fc9e6fb5a23/prompts/yomi_common.yaml
- First published 2026-11-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/MaAI-Kyoto/MaAI-Synth)
- Also called: Japanese TTS misreading, reading annotation, yomi annotation

## When to use

Japanese text-to-speech of generated dialogue.

## Decide

Annotate only ambiguous words; leave the rest to the front end.

## Inputs

Dialogue text.

## Method

Run a shared annotation prompt over each line; replace ambiguous words with their intended kana reading in the synthesis copy; keep the display text unchanged.

## Expected artifact

Synthesis text with readings fixed.

## Check

Listening checks find no misread ambiguous words.

## Failure clue

Context-free reading chosen by the front end.

## Provenance

maai-kyoto/maai-synth prompts/yomi_common.yaml

## Links

- part of [MaAI-Synth](../repo/maai-kyoto--maai-synth.md) (`repo:maai-kyoto/maai-synth`): method:annotate-context-dependent-readings-before-japanese-tts provenance names 'maai kyoto maai synth'
