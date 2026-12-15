# Compress a corpus into a trained KV cartridge by self-study

Method · `method:compress-a-corpus-into-a-kv-cartridge-by-self-study`

Instead of putting a long corpus in context each time, train a small KV-cache (a cartridge) offline on synthetic conversations about the corpus, then load it at inference for cheap repeated queries.

- Source: https://github.com/hazyresearch/cartridges/blob/ef34ba97a06049c34820506e2c283746284ae5f0/README.md
- First published 2025-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/HazyResearch/cartridges)
- Also called: cartridges, kv cache training, long context memory, self-study
- 'cartridges' also names, in rank order: `repo:hazyresearch/cartridges`

## When to use

Many queries hit the same large corpus (manual, codebase, records) and full-context cost is too high.

## Decide

Pay training once when the corpus is queried often; keep in-context for one-off questions.

## Inputs

Corpus; base model; synthesizer settings.

## Method

1) Chunk the corpus. 2) Synthesize question/answer conversations about chunks with the base model. 3) Train the cartridge KV to reproduce full-context behaviour (distillation). 4) Load it at inference and evaluate against the full-context baseline.

## Expected artifact

A trained cartridge file per corpus.

## Check

Benchmark accuracy close to the full-context baseline at lower memory.

## Failure clue

Cartridge overfits synthetic questions and fails real ones.

## Provenance

hazyresearch/cartridges README.md; examples/arxiv/

## Links

- part of [Cartridges](../repo/hazyresearch--cartridges.md) (`repo:hazyresearch/cartridges`): method:compress-a-corpus-into-a-kv-cartridge-by-self-study provenance names 'hazyresearch cartridges'
