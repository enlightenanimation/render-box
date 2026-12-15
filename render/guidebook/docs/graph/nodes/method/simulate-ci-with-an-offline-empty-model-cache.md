# Simulate CI with an offline, empty model cache

Method · `method:simulate-ci-with-an-offline-empty-model-cache`

Run tests with the model hub set offline and an empty cache directory so a developer's downloaded weights cannot hide failures that a clean machine or worker image would hit.

- Source: https://github.com/debpalash/voicestudio/blob/99d8bd7ec8aa5ffefddad6a49c0649232b18641a/AGENTS.md
- First published 2026-04-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/debpalash/VoiceStudio)
- Also called: HF_HUB_OFFLINE, empty cache CI, honest CI simulation

## When to use

Tests pass locally but fail on CI or on a fresh worker because a model or file was already cached on the developer machine.

## Decide

Make missing-model behaviour a tested path rather than an accident of the local cache.

## Inputs

Test suite; model hub environment variables; a temporary empty cache folder.

## Method

Set the hub to offline mode and point its cache at a new empty folder for the test run. Run targeted tests while iterating and the full suite before landing. Keep mechanical rules (version lockstep, locale parity, changelog style) in deterministic tests instead of agent effort.

## Expected artifact

A test run whose result does not depend on local downloads.

## Check

The same suite gives the same result locally and on CI.

## Failure clue

A test that downloads a model silently; tests that pass only on one machine.

## Provenance

debpalash/VoiceStudio AGENTS.md @99d8bd7e

## Links

- part of [VoiceStudio](../repo/debpalash--voicestudio.md) (`repo:debpalash/voicestudio`): method:simulate-ci-with-an-offline-empty-model-cache provenance names 'debpalash voicestudio'
