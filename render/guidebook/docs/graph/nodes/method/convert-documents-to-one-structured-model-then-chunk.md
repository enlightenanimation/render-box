# Convert any document into one structured model, then serialise and chunk it

Method · `method:convert-documents-to-one-structured-model-then-chunk`

Parse PDF, office, HTML, audio and images into a single typed document (text, tables, pictures, layout, reading order), then serialise to Markdown or JSON and chunk with structure-aware hybrid chunking sized to the embedding tokenizer.

- Source: https://github.com/docling-project/docling/blob/6967150595bb60d67bbca17c5bce398049c23f1f/docling/.agents/skills/docling/SKILL.md
- First published 2024-07-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/docling-project/docling)
- Also called: docling, document parsing, hybrid chunking, pdf to markdown
- 'docling' also names, in rank order: `repo:docling-project/docling`
- 'document parsing' also names, in rank order: `model:ath-maas/ovisocr3`
- 'pdf to markdown' also names, in rank order: `method:choose-document-extraction-output-by-its-consumer`

## When to use

An agent must read or index documents it cannot read directly.

## Decide

Convert once to the structured model; choose OCR or VLM page pipeline only for scanned or complex pages.

## Inputs

Documents, pipeline options, tokenizer for chunk size.

## Method

Convert; inspect tables and pictures; export Markdown or JSON; chunk by structure then merge or split to the token limit; keep headings as chunk context.

## Expected artifact

Markdown/JSON plus chunks with provenance.

## Check

Tables and reading order match the source on spot checks; chunks respect the token limit.

## Failure clue

Chunks split mid-table; scanned pages converted without OCR.

## Provenance

docling-project/docling docling/.agents/skills/docling/SKILL.md, docs/examples/hybrid_chunking.ipynb

## Links

- part of [docling](../repo/docling-project--docling.md) (`repo:docling-project/docling`): method:convert-documents-to-one-structured-model-then-chunk provenance names 'docling project docling'
- uses [PDF](../format/pdf.md) (`format:pdf`): method:convert-documents-to-one-structured-model-then-chunk summary names 'pdf'
