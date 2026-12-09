# Build DOCX, XLSX and PDF from one structured source

Method · `method:build-docx-xlsx-and-pdf-from-one-structured-source`

Keep report content and numbers in one JSON source, generate an editable DOCX, a formula-driven XLSX and a fresh PDF preview, inspect every page and reconcile numbers to source.

- Also called: docx generation, libreoffice pdf, xlsx formulas

## When to use

A report must exist both as a document and as a live spreadsheet.

## Decide

Use formulas in the workbook rather than pasted values; regenerate the PDF every time.

## Inputs

doc.json with units, periods, provenance.

## Method

Edit doc.json; export; open the PDF pages; change a spreadsheet input and confirm totals move; reconcile figures with sources.

## Expected artifact

report.docx, workbook.xlsx, preview.pdf.

## Check

Changing an input recomputes dependent cells; every number traced to source.

## Failure clue

Hard-coded totals, stale PDF, layout overflow unseen.

## Provenance

github.com/autonomous-ai/openharness store/agents/sheet-docs

## Links

- implements [Word document](../format/docx.md) (`format:docx`)
- implements [Excel workbook](../format/xlsx.md) (`format:xlsx`)
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [LibreOffice](../tool/libreoffice.md) (`tool:libreoffice`)
