---
name: render-box-read-text
description: Read text out of images and PDFs on Render Box with rapidocr, python-doctr and pypdfium2 in sandbox.run (tesseract on both images), and prove the reading against a known sentence. Load it before you claim what a screenshot, scan, slide or PDF says, or that a picture holds no text.
---

# Reading text on Render Box

Read `render-box` first for the call flow. There is no OCR op. The readers run inside `sandbox.run` with a `bash`
entry, on the open and the hosted image. A reading is evidence, not
truth: every line you report carries the tool that read it, and a number or a name is checked against the picture.
Frames are film, not slides: this skill reads documents, screenshots and scans. It does not decide what a film frame says;
the kit's `not-slide` check (`pixel.ocr`) already looks for readable text on film frames.

## Pick the reader

| Input | Reader | Why |
| --- | --- | --- |
| A PDF with a text layer | `pypdfium2`, text of each page | Exact characters, no recognition at all |
| A screenshot, a frame, a few lines | `rapidocr` (PP-OCRv5 mobile) | Recognisers for `en` and `ch`; 1.49 CPU s per 1080p frame measured on an amd64 CI runner |
| A dense page with blocks and lines | `python-doctr` | Returns blocks, lines and words; 4.06 CPU s per 1080p page, same measurement |
| Any picture, quickly | `tesseract` | On both images; language packs are installed |

Run python for these with `/opt/tools/ml/bin/python`, never the `python` runtime of `sandbox.run`: that one is the
graphics venv and has none of them. First probe: `ls /opt/tools/ml/bin/python /opt/tools/models/pp-ocrv5 /opt/tools/models/doctr`.
The image's build runs one small check of each, but the scripts here have not been run; if the probe fails, use `tesseract in.png out/page` (it writes `out/page.txt`).

## The fastest correct paths

1. **A PDF.** Open it with pypdfium2 and take each page's text. A page with 20 characters or fewer is a scan: render it
   with `page.render(scale=2).to_pil()` and send the picture to a reader below.
2. **A picture.** Run `rapidocr` on the array. It needs the model paths given to it, because there is no network: copy
   the parameter block of [`recipes.md`](recipes.md). `eng(array).txts` is the list of lines (it can be empty).
3. **A page to structure.** `ocr_predictor(det_arch="fast_base", reco_arch="crnn_vgg16_bn", pretrained=True)` with
   `DOCTR_CACHE_DIR=/opt/tools/models/doctr` and `DOCTR_MULTIPROCESSING_DISABLE=TRUE`. A lighter pair is
   `db_mobilenet_v3_large` with `crnn_mobilenet_v3_small`. Set the two variables before `import doctr`; call `predictor([np.asarray(img)])` (a list of arrays). Words are at `result.pages[0].blocks[].lines[].words[].value`.

## Mistakes people make

- **The wrong interpreter.** `runtime: "python"` cannot import these. Use a `bash` entry that calls `/opt/tools/ml/bin/python`.
- **Online weights.** The call has no network. Name the local weights as the recipe does.
- **OCR on a PDF that has text.** Recognition adds errors a text layer does not have. Read the text layer first.
- **Reading a whole result as one string.** Keep each line with its source (file, page, tool), so a doubt can be traced.
- **Proving "no text" by one reader returning nothing.** Run a second reader (or the same one on a larger crop)
  before you write that a picture holds no text.

## How to prove it

- **A planted sentence.** Make a page whose words you know: `typst.compile` (see `render-box-documents-diagrams`)
  with `format: "png"`, then read it with the same script. Compare the words you planted with the words you got. A
  reader that misses your own sentence cannot be trusted on the unknown one.
- **Spot check.** Open the picture next to the output for the lines that carry numbers, names, dates or prices.
  Never pass one on unchecked.
- **Count.** Report the number of lines read and the number you checked by eye, so the reader knows how much is verified.
- **Both readers.** On a page that matters, read with two readers; where they differ, look at the picture and decide.

## What it cannot do

- It reads the scripts its weights cover: PP-OCRv5 `ch` and `en` recognisers, and docTR's listed weights. Another
  script is unread, not read wrongly.
- The image's own checks used printed text drawn on clean synthetic pages. Handwriting, curved or tiny text, low
  contrast and photographed paper are untested here: say so when you read them.
- No layout understanding beyond docTR's blocks and lines: no tables as tables, no reading order across columns.
- It does not understand meaning. It returns characters.

## Do not

- Do not report a recognised price, name, date or legal wording as fact until it has passed the spot check.
- Do not use these readers on a person's private documents you were not sent.
- Do not run them per frame over a whole film; sample frames with `video.frames` and read those.

## Choosing and checking image components

Check detection before recognition. On a missing line inspect the boxes from `ch_PP-OCRv5_det_mobile`, `doctr-fast_base` or `doctr-db_mobilenet_v3_large`. On a correct crop with wrong letters compare `en_PP-OCRv5_rec_mobile` for English and `ch_PP-OCRv5_rec_mobile` for mixed Chinese text. For docTR compare the recognizer pins `doctr-crnn_vgg16_bn` and `doctr-crnn_mobilenet_v3_small_pt`. Keep the crop fixed and score punctuation as well as words.
