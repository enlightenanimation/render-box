# Pair bilingual subtitles under a grapheme limit

Method · `method:pair-bilingual-subtitles-under-a-grapheme-limit`

Ask a model to split each source sentence into aligned source/target subtitle pairs that each fit a per-side grapheme limit, covering the source exactly once in order without rewriting it, and keeping names, numbers, negation and uncertainty.

- Source: https://github.com/krillinai/OpenCreator/blob/27776a28fe33deec428a5a87625039eced2ddd05/runtime/krillinai/internal/service/paired_translation_prompt.txt
- First published 2024-12-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/krillinai/OpenCreator)
- Also called: bilingual subtitles, line length limit, paired srt, subtitle translation

## When to use

Video subtitles must be shown in two languages with tight per-line length limits.

## Decide

Keep a whole sentence as one pair when both sides fit; split only at segment boundaries, never paraphrase or clean the source.

## Inputs

Sentence-id-keyed source sentences with timing; max characters per side.

## Method

Prompt per sentence id: every side within the grapheme limit (counting spaces and punctuation, CJK as one each), one line, nonempty, no tags; source covered exactly once in order with original spelling and false starts; meaning kept. Validate the output programmatically: concatenated source equals input, lengths within limit, no placeholder pairs; retry failures.

## Expected artifact

A bilingual SRT whose pairs are aligned and within limits.

## Check

Programmatic checks above; spot-check meaning of numbers and negations.

## Failure clue

Model silently drops or rewrites source words, or emits punctuation-only pairs to satisfy the format.

## Provenance

https://github.com/krillinai/OpenCreator/blob/27776a28fe33deec428a5a87625039eced2ddd05/runtime/krillinai/internal/service/paired_translation_prompt.txt

## Links

- part of [OpenCreator](../repo/krillinai--opencreator.md) (`repo:krillinai/opencreator`): method:pair-bilingual-subtitles-under-a-grapheme-limit provenance names 'krillinai opencreator'
- uses [SubRip subtitles (.srt)](../format/srt.md) (`format:srt`): method:pair-bilingual-subtitles-under-a-grapheme-limit expected_artifact names 'srt'
