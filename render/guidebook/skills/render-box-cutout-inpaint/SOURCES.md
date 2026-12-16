# Sources: render-box-cutout-inpaint

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- This engine's own op table (`ops.py`), command builders (`worker/ops_tools.py`) and the `cutout` verb (`worker/tool_run.py`): parameter names and ranges, the mask rule (white keeps, resized to the image, optional invert and feather), output names.
- `docs/ml-models.md`, wave two: the LaMa row and its measured cost (4.21 CPU s per 512x512 inpaint on amd64); `images/open/wave2/python_media.sh`: the model path and the check's input and output shapes.
- rembg, https://github.com/danielgatis/rembg, MIT: the model names `birefnet-general`, `birefnet-general-lite`, `isnet-general-use`, `u2net` and alpha matting.
- SAM 2.1 and Grounding DINO, as the `image.segment` guidance names them: boxes from labels, masks from boxes or points.
- LaMa, https://github.com/advimman/lama, Apache-2.0, and its ONNX export (Carve/LaMa-ONNX, Apache-2.0): a large-mask inpainting model run through onnxruntime.
- Pillow, https://pillow.readthedocs.io/, MIT-CMU: `Image.composite`, `MaxFilter`, `putalpha` semantics.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **https://www.youtube.com/watch?v=RxD6H3ri8RI (YouTube standard licence: cite, copy nothing)**: notes in `lane-vfx.md`.
- **https://www.youtube.com/watch?v=iKAVRgIrUOU (YouTube standard licence: cite, copy nothing)**: notes in `lane-vfx.md`.
- **https://www.youtube.com/watch?v=dUme0MUoqbk (YouTube standard licence: cite, copy nothing)**: notes in `lane-vfx.md`.
- **Tau-J/rtmlib/README.md (Apache-2.0)**, https://github.com/Tau-J/rtmlib: notes in `lane-finger-and-hand-fix.md`.
- **Bing-su/adetailer/README.md (AGPL-3.0: method studied, nothing copied)**, https://github.com/Bing-su/adetailer: notes in `lane-finger-and-hand-fix.md`.
