# Author office documents through a routed skill and render pages to check

Method · `method:author-office-documents-through-a-routed-skill-and-render-pages-to-check`

Treat DOCX, PDF, PPTX and XLSX as code outputs: a skill routes the request (create, edit, fill, extract, convert) to a guide, builds with a library (python-docx or .NET, pptxgenjs/python-pptx, LaTeX/HTML to PDF, openpyxl), then renders pages to images to inspect before delivery.

- Source: https://github.com/minimax-ai/minimax-code/blob/8928e540d8533886f13cb78687616591cc50fe4c/packages/local-runtime/assets/skills/docx/SKILL.md
- First published 2026-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/minimax-code)
- Also called: LibreOffice render check, docx skill, office document generation, pdf skill, pptx skill, xlsx skill

## When to use

A request has an office file as its main input or output.

## Decide

Route by intent first (match against known canonical queries and pitfalls); preserve formatting when editing; never rebuild an existing document from scratch.

## Inputs

Request, source document or data, template if any.

## Method

1) Match the request to a route and read that route's guide and pitfall list. 2) Preflight the converter (LibreOffice) once. 3) Generate or edit with the format library; keep styles, tracked changes and comments when editing. 4) Convert to PDF/PNG and look at every page or slide. 5) Fix overflow, broken fonts or layout and re-render. 6) Deliver the file and say what was checked.

## Expected artifact

The office file plus page images used for the check.

## Check

Rendered pages show no overflow, missing glyphs or empty slides; formulas recalculate in spreadsheets.

## Failure clue

Delivering without rendering; CJK fonts missing; edited document loses its styles.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/presentations-plugin/skills/pptx/SKILL.md ; minimax-code packages/local-runtime/assets/skills/{docx,pdf,pptx,xlsx}

## Links

- alternative to [Hand-write SVG slides, then convert to native PPTX](hand-write-svg-slides-then-convert-to-native-pptx.md) (`method:hand-write-svg-slides-then-convert-to-native-pptx`): direct library authoring per format with page renders, not SVG-first
- part of [MiniMax Code CLI](../repo/minimax-ai--minimax-code.md) (`repo:minimax-ai/minimax-code`): method:author-office-documents-through-a-routed-skill-and-render-pages-to-check provenance names 'minimax code'
- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:author-office-documents-through-a-routed-skill-and-render-pages-to-check provenance names 'zai org zcode'
- verifies [Word document](../format/docx.md) (`format:docx`): method:author-office-documents-through-a-routed-skill-and-render-pages-to-check summary names 'docx'
- verifies [PDF](../format/pdf.md) (`format:pdf`): method:author-office-documents-through-a-routed-skill-and-render-pages-to-check summary names 'pdf'
- verifies [PowerPoint deck](../format/pptx.md) (`format:pptx`): method:author-office-documents-through-a-routed-skill-and-render-pages-to-check summary names 'pptx'
- verifies [Excel workbook](../format/xlsx.md) (`format:xlsx`): method:author-office-documents-through-a-routed-skill-and-render-pages-to-check summary names 'xlsx'
