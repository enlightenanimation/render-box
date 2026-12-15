# Build Office files by CLI and check rendered pages

Method · `method:build-office-files-by-cli-and-check-rendered-pages`

Create and edit docx, xlsx and pptx through a dependency-free CLI addressing elements by path, then render pages to images and inspect them, rather than writing OOXML by hand or trusting the file opened.

- Source: https://github.com/iofficeai/officecli/blob/95b66e3392a33ec6150cbb2a18b2efaa99cabf76/README.md
- First published 2026-03-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/iOfficeAI/OfficeCLI)
- Also called: docx generation, officecli, pptx from agent, xlsx dashboard
- 'docx generation' also names, in rank order: `method:build-docx-xlsx-and-pdf-from-one-structured-source`
- 'officecli' also names, in rank order: `repo:iofficeai/officecli`

## When to use

An agent must produce or modify Office documents (reports, dashboards, decks, forms) headless.

## Decide

Use document-type skills for their rules (formula-driven KPIs, real content controls, citation styles); verify by rendering, not by opening without error.

## Inputs

Content and data, target document type.

## Method

Create the file, add elements by path (paragraphs, tables, charts, formulas, shapes), set styles, then view or render pages to images and check layout, overflow and formulas; fix and re-render.

## Expected artifact

The Office file and page renders.

## Check

Page renders reviewed; formulas compute; no overflow.

## Failure clue

Charts with hard-coded numbers instead of formulas; text overflowing slide boxes unseen.

## Provenance

iofficeai/officecli SKILL.md and skills/officecli-pptx, officecli-xlsx, officecli-docx

## Links

- part of [OfficeCLI](../repo/iofficeai--officecli.md) (`repo:iofficeai/officecli`): method:build-office-files-by-cli-and-check-rendered-pages provenance names 'iofficeai officecli'
- uses [Word document](../format/docx.md) (`format:docx`): method:build-office-files-by-cli-and-check-rendered-pages summary names 'docx'
- uses [PowerPoint deck](../format/pptx.md) (`format:pptx`): method:build-office-files-by-cli-and-check-rendered-pages summary names 'pptx'
- uses [Excel workbook](../format/xlsx.md) (`format:xlsx`): method:build-office-files-by-cli-and-check-rendered-pages summary names 'xlsx'
