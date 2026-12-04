# Cut-out and inpaint recipes

Shape checked against the ops' parameter tables and the build check of the model, not rendered. Read each op's
`op_version` from `ops_list`. Each input also carries `url`, `sha256` and `bytes` (see `render-box`).

## 1. Cut out with a softened edge

```json
{"schema": "render.call.v2", "op": "image.cutout", "op_version": 1,
 "params": {"image": "photo.png", "mask": "mask.png", "feather": 2},
 "inputs": [{"name": "photo.png"}, {"name": "mask.png"}],
 "idempotency_key": "cutout-0001"}
```

## 2. Fill a hole with LaMa in a script of your own (`image.inpaint` does it in one call)

`sandbox.run {runtime: "bash", entry: "run.sh"}` with inputs `run.sh`, `fill.py`, `photo.png` and `mask.png` (white on
the thing to remove). `run.sh`:

```bash
#!/bin/bash
set -euo pipefail
. /opt/tools/env.sh 2>/dev/null || true
mkdir -p out
/opt/tools/ml/bin/python fill.py photo.png mask.png out/filled.png
```

`fill.py`, which reads the model's own input shapes, never a size from this page:

```python
import sys
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter

src, mask_path, target = sys.argv[1:4]
sess = ort.InferenceSession("/opt/tools/models/lama/lama_fp32.onnx", providers=["CPUExecutionProvider"])
by_name = {i.name: i for i in sess.get_inputs()}
print({n: i.shape for n, i in by_name.items()})            # read this in the log before you trust the next lines
mask_name = next(n for n in by_name if "mask" in n.lower())
image_name = next(n for n in by_name if n != mask_name)
size = by_name[image_name].shape[-1]                        # a fixed side, 512 in the image's own build check
size = size if isinstance(size, int) else 512               # a named (dynamic) side: use the build check's size
photo = Image.open(src).convert("RGB")
hole = Image.open(mask_path).convert("L").resize(photo.size).filter(ImageFilter.MaxFilter(9))   # grow by 4 px
small = photo.resize((size, size), Image.Resampling.LANCZOS)
x = np.asarray(small, np.float32).transpose(2, 0, 1)[None] / 255.0
m = (np.asarray(hole.resize((size, size)), np.float32)[None, None] > 127).astype(np.float32)
y = sess.run(None, {image_name: x, mask_name: m})[0][0].transpose(1, 2, 0)
print("model output range", float(y.min()), float(y.max()))   # the build check asserts only shape and finite values
y = y * 255.0 if y.max() <= 1.5 else y
fill = Image.fromarray(np.clip(y, 0, 255).astype(np.uint8)).resize(photo.size, Image.Resampling.LANCZOS)
Image.composite(fill, photo, hole).save(target)           # the fill only where the mask is white
```
