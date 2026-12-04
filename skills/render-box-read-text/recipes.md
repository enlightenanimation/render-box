# Reading recipes

One script that reads a PDF's text layer, or one picture, with rapidocr, and writes `out/text.json`. The shape was
copied from the image's own build check for rapidocr and from pypdfium2's documented calls; it has not been run.
Call `sandbox.run {runtime: "bash", entry: "run.sh"}` with inputs `run.sh`, `read_text.py` and the file to read.

`run.sh`:

```bash
#!/bin/bash
set -euo pipefail
. /opt/tools/env.sh 2>/dev/null || true
export HOME=/work/home HF_HUB_OFFLINE=1
mkdir -p out
/opt/tools/ml/bin/python read_text.py "$1" > out/text.json
```

Call it with `argv: ["page.pdf"]` or `["screen.png"]`.

`read_text.py`:

```python
import json
import os
import sys

import numpy as np
from PIL import Image

path = sys.argv[1]
M = "/opt/tools/models/pp-ocrv5"


def pdf_pages(file):
    import pypdfium2 as pdfium
    for k, page in enumerate(pdfium.PdfDocument(file)):
        yield k + 1, page.get_textpage().get_text_range(), page.render(scale=2).to_pil()


def ocr_engine(lang="en"):
    import rapidocr as pkg
    from rapidocr import RapidOCR
    shipped = os.path.join(os.path.dirname(pkg.__file__), "models")
    params = {"Global.log_level": "warning", "Det.model_path": f"{M}/ch_PP-OCRv5_det_mobile.onnx",
              "Cls.model_path": os.path.join(shipped, "ch_ppocr_mobile_v2.0_cls_mobile.onnx"),
              "Rec.model_path": f"{M}/{lang}_PP-OCRv5_rec_mobile.onnx"}
    try:   # as the image's own check does, where this rapidocr exports the names
        from rapidocr import ModelType, OCRVersion
        params.update({"Det.ocr_version": OCRVersion.PPOCRV5, "Rec.ocr_version": OCRVersion.PPOCRV5,
                       "Det.model_type": ModelType.MOBILE, "Rec.model_type": ModelType.MOBILE})
    except ImportError:
        pass
    return RapidOCR(params=params)


def lines_of(engine, picture):
    return [str(t) for t in (engine(np.asarray(picture.convert("RGB"))).txts or [])]


out, engine = [], None
if path.lower().endswith(".pdf"):
    for number, layer, picture in pdf_pages(path):
        if len(layer.strip()) > 20:  # why: a scan with only a stamped page number has a layer too
            out.append({"page": number, "tool": "pypdfium2", "lines": layer.splitlines()})
            continue
        engine = engine or ocr_engine()
        out.append({"page": number, "tool": "rapidocr", "lines": lines_of(engine, picture)})
else:
    out.append({"page": 1, "tool": "rapidocr", "lines": lines_of(ocr_engine(), Image.open(path))})
print(json.dumps(out, indent=1))
```

Check it with a planted sentence: write one in a Typst file, compile it to a PNG, read the PNG, and compare the words.
