# Choose document extraction output by its consumer

Method · `method:choose-document-extraction-output-by-its-consumer`

Pick the envelope (text/json) and the content rendering (plain/markdown/html/djot/doctags) of an extraction by who reads it next, and batch many files under one shared config.

- Source: https://github.com/xberg-io/xberg
- Also called: batch extraction, content format, document extraction, kreuzberg, pdf to markdown, xberg

## When to use

You turn PDFs, Office files, images or mail into text for an LLM, a RAG index, a parser or a person.

## Decide

LLM context: text envelope with markdown content; vector index: json envelope with markdown (structure helps chunking); machine parser: json with plain; web display: json with html; add token reduction only for prompt budgets.

## Inputs

Documents or a glob; the consumer; whether layout, OCR or chunking is needed.

## Method

Decide the consumer first; set the envelope and content format; for many files run one batch with a shared config and a concurrency cap (lower it when OCR or layout models are loaded); read per-input errors rather than pairing results to inputs by position, because one input can yield several documents.

## Expected artifact

A JSON envelope (results, timings, errors) or plain content per document in the chosen rendering.

## Check

Headings and lists survive in markdown output; per-file errors are reported, not dropped; result count reconciled with inputs through ids, not order.

## Failure clue

Structure measured on plain output (list markers normalised away); results zipped to inputs by index; memory blow-up from unbounded concurrent OCR.

## Provenance

xberg-io/xberg plugin/.ai-rulez/skills/xberg-picking-a-format, xberg-batch-extraction, xberg/SKILL.md

## Links

- part of [Xberg](../repo/xberg-io--xberg.md) (`repo:xberg-io/xberg`)
- requires [Xberg](../tool/xberg.md) (`tool:xberg`)
- uses [Word document](../format/docx.md) (`format:docx`)
- uses [PDF](../format/pdf.md) (`format:pdf`)

## Linked from

- [Document extraction benchmark with independent ground truth](../verifier/document-extraction-benchmark-with-independent-ground-truth.md) (`verifier:document-extraction-benchmark-with-independent-ground-truth`) verifies this
