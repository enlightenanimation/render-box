# Generate spoken dialogue data with scenario prompt packs

Method · `method:generate-spoken-dialogue-data-with-scenario-prompt-packs`

Generate natural spoken-style two-party dialogues for speech synthesis with one prompt pack per scenario (first meeting, active listening, Q and A), shared post-processing, quality gates and numeric enrichment settings filled from config.

- Source: https://github.com/maai-kyoto/maai-synth
- Also called: dialogue synthesis, prompt pack, spoken corpus

## When to use

Building conversational speech training data.

## Decide

Only the prompt body varies per scenario; quotas and gates are shared code.

## Inputs

Scenario metadata, config with filler and length quotas.

## Method

Pick the pack by config; fill placeholders from config; generate transcripts written as heard speech; run shared quality gates and retries; synthesise.

## Expected artifact

Dialogue transcripts and audio.

## Check

Gates pass; required anchor lines present in the pack or load fails.

## Failure clue

Written-style sentences; improvements made in one pack only.

## Provenance

maai-kyoto/maai-synth prompts/stage2_*.yaml

## Links

- part of [MaAI-Synth](../repo/maai-kyoto--maai-synth.md) (`repo:maai-kyoto/maai-synth`)
