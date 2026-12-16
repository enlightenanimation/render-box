# OCR scanned pages with preprocessing, page acceptance and backend-aware confidence

Method · `method:ocr-scanned-pages-with-calibrated-preprocessing-and-page-acceptance`

Run OCR only where native text is missing, preprocess at a fixed DPI, accept or reject whole pages, and never compare confidences or font sizes across backends as if they were one scale.

- Source: https://github.com/xberg-io/xberg/blob/dfaf4e8e2fdbdc543046138d08cf65bd01a9013e/CHANGELOG.md
- First published 2025-01-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/xberg-io/xberg)
- Also called: ocr, ocr quality, paddleocr, scanned pdf, tesseract
- 'ocr' also names, in rank order: `model:ath-maas/ovisocr3`

## When to use

A PDF or image has no usable text layer, or OCR output quality must be compared between configurations.

## Decide

Force OCR for whole document only when the text layer is wrong; otherwise let pages without native text fall through. Treat backend confidence as uncalibrated unless the backend declares a scale.

## Inputs

Scanned pages; language packs; OCR backend (Tesseract, PaddleOCR or a VLM).

## Method

Check language data is installed; render at 300 DPI, deskew and binarise; run the backend off the async loop; accept or reject each page by quality signals; for A/B runs disable or version the OCR cache; compare accepted-page counts before word counts.

## Expected artifact

Per-page text with word boxes and confidence, plus a record of which pages were accepted.

## Check

Same corpus, config, cache state and metric in control and experiment; independent ground truth.

## Failure clue

Cache hits hide an OCR change; a rejected page silently removes its words; thresholds borrowed from another backend's confidence scale.

## Provenance

xberg-io/xberg .ai-rulez/skills/ocr-pipeline-and-quality; plugin skill xberg-extracting-with-ocr; plugin/.pi/prompts/xberg-ocr.md

## Links

- alternative to [render-box-read-text](../skill/render-box-read-text.md) (`skill:render-box-read-text`): Render Box skill reads text with rapidocr/doctr; this adds page acceptance and A/B cache discipline
- part of [Xberg](../repo/xberg-io--xberg.md) (`repo:xberg-io/xberg`): method:ocr-scanned-pages-with-calibrated-preprocessing-and-page-acceptance provenance names 'xberg io xberg'
- uses [Xberg](../tool/xberg.md) (`tool:xberg`): method:ocr-scanned-pages-with-calibrated-preprocessing-and-page-acceptance provenance names 'xberg'

## Linked from

- [OCR word-multiset regression against a pinned baseline](../verifier/ocr-word-multiset-regression-against-pinned-baseline.md) (`verifier:ocr-word-multiset-regression-against-pinned-baseline`) verifies this
