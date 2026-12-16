# Extract tables with a layout model, then rebuild cells

Method · `method:extract-tables-with-a-layout-model-then-cell-reconstruction`

Turn on layout detection so tables are found as regions, rebuild their cell grid with a table model, and emit both a structured cells array and inline markdown tables.

- Source: https://github.com/xberg-io/xberg/blob/dfaf4e8e2fdbdc543046138d08cf65bd01a9013e/CHANGELOG.md
- First published 2025-01-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/xberg-io/xberg)
- Also called: layout detection, pdf tables, table extraction, table structure recognition, tatr

## When to use

Financial statements, scientific tables or invoices must come out as rows and columns, not reflowed text.

## Decide

Dense academic or financial tables: a transformer table-structure model; simple ruled tables: a lighter model. Without layout detection, accept that cell boundaries are lost.

## Inputs

PDF or image pages; a layout detector (RT-DETR class); a table-structure model.

## Method

Detect page regions; for each table region reconstruct the cell grid; for OCR text, detect rows first, merge words into cell tokens, then detect columns on the merged tokens; validate the grid before writing markdown; keep word boxes, confidence and reading order.

## Expected artifact

A tables array (cells[rows][cols], markdown, page, bounding box) plus markdown tables inline in content.

## Check

Row/column counts match the source page when rendered side by side; no spurious columns inside multi-word cells.

## Failure clue

Columns detected on raw words split multi-word cells; rotated pages handled without carrying page rotation.

## Provenance

xberg-io/xberg plugin skills xberg-extracting-tables; .ai-rulez/skills/ocr-pipeline-and-quality

## Links

- part of [Xberg](../repo/xberg-io--xberg.md) (`repo:xberg-io/xberg`): method:extract-tables-with-a-layout-model-then-cell-reconstruction provenance names 'xberg io xberg'
- uses [Xberg](../tool/xberg.md) (`tool:xberg`): method:extract-tables-with-a-layout-model-then-cell-reconstruction provenance names 'xberg'
