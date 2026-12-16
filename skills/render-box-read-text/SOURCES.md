# Sources: render-box-read-text

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- `images/open/wave2/python_media.sh`: the image's own build checks for rapidocr and docTR (model paths, parameters, the cache variables, the test fixtures) and the installed versions, which the scripts follow.
- `docs/ml-models.md`, wave two: the RapidOCR and docTR rows and their measured CPU seconds, on amd64 and arm64 CI runners.
- RapidOCR, https://github.com/RapidAI/RapidOCR, Apache-2.0: the engine call and its `txts` result; PP-OCRv5 mobile models, Apache-2.0.
- docTR, https://github.com/mindee/doctr, Apache-2.0: `ocr_predictor`, the detection and recognition architectures, the page, block, line and word result.
- pypdfium2, https://pypdfium2.readthedocs.io/, Apache-2.0 OR BSD-3-Clause: opening a PDF, a page's text layer, rendering a page to a picture. These calls were taken from its documentation; the image's build check does not run them.
- Tesseract, https://github.com/tesseract-ocr/tesseract, Apache-2.0: the command line `tesseract <image> <outputbase>`.
- This engine's `ops.py` `sandbox.run` guidance: which interpreters and tools each runtime and image reach.
