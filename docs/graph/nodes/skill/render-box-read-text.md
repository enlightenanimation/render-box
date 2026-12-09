# render-box-read-text

Render Box skill · `skill:render-box-read-text`

Read text out of images and PDFs on Render Box with rapidocr, python-doctr and pypdfium2 in sandbox.run (tesseract on both images), and prove the reading against a known sentence. Load it before you claim what a screenshot, scan, slide or PDF says, or that a picture holds no text.

- Source: skills/render-box-read-text/SKILL.md

## Links

- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-read-text/SKILL.md:3 names sandbox.run
- uses [typst.compile](../op/typst.compile.md) (`op:typst.compile`): skills/render-box-read-text/SKILL.md:48 names typst.compile
- uses [video.frames](../op/video.frames.md) (`op:video.frames`): skills/render-box-read-text/SKILL.md:69 names video.frames
- uses [pypdfium2](../tool/pypdfium2.md) (`tool:pypdfium2`): skills/render-box-read-text/SKILL.md:3 names pypdfium2
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-read-text/SKILL.md:23 names python
- uses [python-doctr](../tool/python-doctr.md) (`tool:python-doctr`): skills/render-box-read-text/SKILL.md:3 names python-doctr
- uses [rapidocr](../tool/rapidocr.md) (`tool:rapidocr`): skills/render-box-read-text/SKILL.md:3 names rapidocr

## Linked from

- [OCR scanned pages with preprocessing, page acceptance and backend-aware confidence](../method/ocr-scanned-pages-with-calibrated-preprocessing-and-page-acceptance.md) (`method:ocr-scanned-pages-with-calibrated-preprocessing-and-page-acceptance`) alternative to this
- [OvisOCR3](../model/ath-maas--ovisocr3.md) (`model:ath-maas/ovisocr3`) alternative to this
- [Unlimited OCR 2](../model/baidu--unlimited-ocr-2.md) (`model:baidu/unlimited-ocr-2`) alternative to this
