# Correct ASR transcripts before captioning

Method · `method:correct-asr-transcripts-before-captioning`

Fix misheard words, names, capitals and punctuation in a speech-recognizer transcript while keeping words, order and timing intact.

- Source: https://github.com/erhanmeydan/kilnframe/blob/73678b69a24b003370a42dbbd9953d5814d20064/packages/core/prompts/captions-correct.md
- First published 2026-10-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/erhanmeydan/kilnframe)
- Also called: ASR cleanup, caption correction, subtitle text fix

## When to use

Captions come from automatic speech recognition.

## Decide

Correct only what context makes obvious; use a supplied name list verbatim; never reword, add or drop words.

## Inputs

Word-timed transcript, language, optional list of names.

## Method

Pass the transcript with the rules; apply corrections word for word so timings stay attached.

## Expected artifact

A corrected transcript with the same word count and timings.

## Check

Word count and timings unchanged; supplied names spelled exactly.

## Failure clue

Model paraphrases or merges words, breaking timing alignment.

## Provenance

erhanmeydan/kilnframe packages/core/prompts/captions-correct.md

## Links

- part of [Kilnframe](../repo/erhanmeydan--kilnframe.md) (`repo:erhanmeydan/kilnframe`): method:correct-asr-transcripts-before-captioning provenance names 'erhanmeydan kilnframe'
