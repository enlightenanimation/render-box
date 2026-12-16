# Separate a portrait from its background

[portrait_matte.py](portrait_matte.py) makes an editable soft matte and a straight-alpha cutout from one
approved still or an ordered frame sequence. It runs locally on CPU. It treats each frame independently
and cannot select one person in a crowd. Start with a single subject and review every edge in motion.

## Prepare the offline environment

Use Python 3.11 or later with Pillow, NumPy, CPU ONNX Runtime and the sibling `identity_common.py`.
Supply the [Xenova/modnet FP32 graph](https://huggingface.co/Xenova/modnet/blob/fa2fa546052fba4c08921230a26cc69a333fca12/onnx/model.onnx)
as a regular local file. The helper fetches nothing and accepts only the 25,888,640-byte graph with SHA-256
`07c308cf0fc7e6e8b2065a12ed7fc07e1de8febb7dc7839d7b7f15dd66584df9`.
The [publisher](https://huggingface.co/Xenova/modnet) and [MODNet authors](https://github.com/ZHKKKe/MODNet#license)
list Apache 2.0. Retain applicable license and attribution notices when redistributing. The graph is separate
from this helper. Its weight size is below the 2 GB limit. Working memory and dependencies are separate.

Use a JPEG or PNG, or a flat folder containing only 1–120 such frames. Zero-pad filenames for lexical order.
Keep dimensions identical after EXIF orientation, up to 12 megapixels and 32 MB per frame, 250 megapixels
and 512 MB combined. The longest side may be up to three times the shortest. Use single images without
animation or symlinks. Put the rights record, weights and output outside the frame folder.

## Approve and run

Read the [consent rules](SKILL.md). From the Render Box root, print a local template without loading a model.
Replace `portrait.png` with the frame directory for a sequence.

```sh
python3 skills/render-box-identity/portrait_matte.py --project P1 --input portrait.png \
  --measure > matte-rights.json
```

Reference the documented authorization in `document`. Confirm `performer`, `source_rights`, `others`,
`non_deceptive` and `disclosure` only after reviewing the project and use. Keep the ordered input hashes and
settings intact. Keep this record private. Use a new output folder.

```sh
python3 skills/render-box-identity/portrait_matte.py --project P1 --input portrait.png \
  --measure --consent matte-rights.json --model models/modnet/model.onnx --out out/matte-review --execute
```

With `--measure`, `review.json` records setup separately from the first pass and three warm passes on the
same CPU session. Each pass covers the entire input, including hash checks, decoding, inference and both
PNG writes. The last pass is kept. Exit 2 means the warm median exceeded 300 seconds on this workload.
Timing is recorded without enforcing a timeout. Omit `--measure` from both commands for a single pass with
no warm verdict. Runtime and image quality require review on the intended workload.

## Check the output

The [processor settings](https://huggingface.co/Xenova/modnet/blob/fa2fa546052fba4c08921230a26cc69a333fca12/preprocessor_config.json)
use RGB scaled to −1 through 1. The helper resizes bilinearly to a 512-pixel short side and rounds the long
side down to a multiple of 32. It restores alpha to the oriented input dimensions and multiplies it by
any original transparency. `matte/000001.png` is 8-bit grayscale with white foreground. `rgba/000001.png`
keeps straight RGB wherever alpha is positive and clears fully transparent pixels. Treat both files as private.
Inspect hair, hands, motion blur and edge color over dark and light backgrounds. Review every frame listed
under `constant_alpha_frames` and check the sequence for flicker before compositing.

## Keep the person and their present age

Start with current, approved photos. If a presenter looked wrong, retire the rejected still, clip and job
history as inputs. A face patch retains the surrounding skull, hair, build and motion. A similarity score
cannot establish age, approval or consent. Neither is a way to build a fresh likeness.

* If the original pose works, preserve those pixels. For hair and clothing edges use the optional
  MODNet portrait matte and [checkout helper](portrait_matte.py).
  The [offline package recipe](../render-box-cutout-inpaint/portrait_pack.md) requires its own skill.
* For a new pose or scene from photos alone, check the host's image editing catalogue first. Look for
  multiple reference images. If available, compare a GPT Image edit with a Gemini image edit on paper.
  Keep the strongest current view first and a complementary view next. Describe each role. Do not invent
  a fidelity switch. Use one low-cost proof within budget. Have the subject approve age, hairline,
  proportions and texture before animation. Stop on rejection. Keep the originals available.
* Keep originals unchanged. If a phone JPEG contains multiple pictures, export each intended view
  as one upright RGB PNG before submission. Preserve the view order. Recheck mask dimensions,
  alpha and orientation against the first view. Never guess which picture a mask covers.
* For a new shot with an approved likeness, check for reference-to-video and count all subject views.
  Use a motion clip as a video reference only when the model supports that combination. A required
  first frame is a separate role. Stop if a view does not fit. Check identity across the entire shot.
* For expression transfer use an approved source and a compatible motion driver. For a new fictional
  person, start from text. For a continuity question, compare only. A cleanup request needs no new voice.
