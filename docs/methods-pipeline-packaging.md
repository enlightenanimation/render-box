# Verified Methods: Pipeline, Caching & Packaging

Nine meaning-checked, permissively licensed methods for lossless caches, audio muxing, LUT boundaries, export grids, and provenance manifests.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Check directional color before reusing a viewer splat export

An export can contain a valid set of splats whose color is constant through a camera move. Flash3D’s checked viewer exporter rotates the geometry and writes only the constant color band. That representation suits a preview even when the edit depends on directional appearance.

### Choose

Inspect the exported color fields and verify how a held surface responds to two physical viewing directions. Preserve the full source coefficients and basis if the shot needs directional appearance after placement. Use the viewer copy when constant appearance meets the shot's needs.

### Test

Use one synthetic splat with base color `0.5` and signed directional strength `0.25`. Rotate the setup so the directional axis points along world +Y. Compare opposite Y cameras while holding center, covariance, opacity and exposure. For the comparison copy, keep the constant band and omit the directional coefficient. This local check exercises the representation without running the model.

### Verify

The fixture reads `0.75` and `0.25` from the full state and `0.5` from both directions after dropping the directional coefficient. If the directionality survives with its peak on the wrong axis, [check the basis change](./rebase-splat-centres-and-covariances-together.md). If only the constant fields were exported, use the source state for a directional shot.

[Flash3D pinned geometry and color export](https://github.com/eldar/flash3d/blob/bc1a3fa0b02f765141939a94a22349d0d5f6faf0/misc/visualise_3d.py#L102-L159) · [MIT source terms](https://github.com/eldar/flash3d/blob/bc1a3fa0b02f765141939a94a22349d0d5f6faf0/LICENSE)

### Distinguishing check

Measure: Read the saved color fields and measure the signed color change between two held viewing directions.
Control: Hold geometry, opacity, exposure and base color and exercise only retention of the directional coefficient.
Inputs: Source appearance, exported file, receiver's color basis and paired camera directions.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `directional-color-survives` | The exported fields preserve the coefficient and the contrast agrees with the source under both directions. | Use the checked export for the directional edit. |
| `constant-color-only` | The exported fields carry the constant band and the two directions give the same color. | Use the file for constant-color previews and retrieve the source coefficients when the next edit needs directionality. |

## Keep invisible RGB in a lossless edit cache

A lossless RGBA cache may hold useful color under a zero-alpha region even when current composites look identical.

### Choose

Decide whether the cache stores editable straight samples or a flattened visual witness. For editable samples assert all RGBA bytes, including zero-alpha pixels.

### Test

Encode a transparent cyan and a transparent magenta pixel. Composite both over gray, then bring alpha to one in the decoded cache.

### Verify

The flattened previews match and the recovered colors are still distinct. When premultiplied zeros are required, mark that representation explicitly.

[Pinned upstream reference](https://github.com/phoboslab/qoi/blob/ffb2d2cb74a1de60819b21b939f7209aa53e91c1/qoi.h#L84) · [Upstream terms](https://github.com/phoboslab/qoi/blob/ffb2d2cb74a1de60819b21b939f7209aa53e91c1/LICENSE) (MIT).

## Mux the measured mix instead of the placeholder track

A picture renderer can write a silent audio stream that an automatic mux selects ahead of the intended mix.

### Choose

Name the picture stream and the intended mix stream separately in the mux configuration. Keep their source edits and the delivered mix independent so changes to one can be measured without obscuring the other.

### Test

Make a short picture with an existing silent track and an independent mix containing one offset tone. Mux both by explicit stream choice and with automatic selection. Reopen both deliveries at the same sample rate and decode the first audio track.

### Verify

Check the selected stream's waveform onset and a preceding silent sample range. Compare the decoded picture frames and total picture duration across the deliveries. A stream count by itself cannot distinguish the two mixes.

[Animation and audio delivery workflow](https://github.com/mromidev/claude-animated-shorts/blob/e3b817b6afc6cd413466d43f11ba31209e034bbf/SKILL.md) · [MIT notice](https://github.com/mromidev/claude-animated-shorts/blob/e3b817b6afc6cd413466d43f11ba31209e034bbf/LICENSE).

### Execution options

| Requires | Approach | Saved artifact | Check |
| --- | --- | --- | --- |
| `ffmpeg.run` | Map the exact picture stream and checked mix. Copy picture packets when the container permits it. | Mux recipe, clean continuous picture and checked PCM evidence. | Decode final audio and verify the known onset, preceding silence and unchanged picture frames. |
| `local:ffmpeg`, `local:ffprobe`, `local:python3` | Mux with explicit picture and mix maps and run an independent audio decode on the result. | Encoded deliverable, picture hashes and decoded PCM. | Compare picture duration and frame bytes, PCM equality and the first chime sample. |
| Hold | Retain the aligned measured mix and original picture as independent versioned files. | Source picture, mix and known cue position. | Reopen both sources and preserve channel, frame and sample clocks. |

## Parse screenplay title metadata separately from screenplay action

A printed cover and the opening action can both be plain text but serve different purposes in a render workflow.

### Choose

Parse title-page metadata before building playable dialogue or staging cues. Keep role names and first scene headings explicit.

### Test

Add a production note to the title page of a two-scene script and compare scene extraction before and after the cover edit.

### Verify

The cover changes and the first scene and audible text remain identical. The notes keep their metadata purpose.

[Pinned upstream reference](https://github.com/nyousefi/Fountain/blob/c09b65e9d4bf6cb1c672501f793b9b3f2becd452/README.markdown#L41) · [Upstream terms](https://github.com/nyousefi/Fountain/blob/c09b65e9d4bf6cb1c672501f793b9b3f2becd452/LICENSE#L3) (MIT).

## Recheck repeated geometry after snapping its spacing to an export grid

A repeated layout can drift from its intended endpoint when its pitch is rounded before positions are generated.

### Choose

Generate exact instance positions from the editable pitch, then choose the quantization rule for export and validate each feature's shift. Quantize a pitch early only when the design requires that grid-aligned pitch.

### Test

Lay out centers from x = 0 at pitch 2.4 with a 1-unit export grid. Compare snapping the coordinates and snapping the pitch before multiplication.

### Verify

With round-to-nearest, the fourth center is x = 7 under coordinate snapping and x = 6 under pitch snapping. Save the source positions and both quantized arrays.

[gdsfactory/gdsfactory pinned source](https://github.com/gdsfactory/gdsfactory/blob/7407836dd5d872c704fc06f38562a2ffc88049dc/gdsfactory/snap.py) · [Rights](https://github.com/gdsfactory/gdsfactory/blob/7407836dd5d872c704fc06f38562a2ffc88049dc/LICENSE) (MIT)

## Reopen required records after a partial canvas import

A canvas can reopen its healthy layers while an annotation no longer has its parent image or binding.

### Choose

Read the import report and reopen the target shape, parent, asset and bindings. Follow those references until each points to a saved record. An unchanged sibling or visible page is a useful control for the healthy branch. Keep the original saved records if a needed input is missing.

### Test

Import a page with a held shape, an image, a caption parented to it, and a binding from the caption to the held shape. Remove the image asset and reopen. Then restore the same asset and compare the reopened IDs and binding endpoints.

### Verify

The page and held shape survive the missing asset. The image, caption and binding disappear. Restoring the asset brings all six records back. A failed schema migration yields no snapshot. Read the actual reopened record IDs and the artifact hashes before placing a revised overlay.

[Cowart record dependencies and closure](https://github.com/zhongerxin/Cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/src/canvasSnapshot.js#L24-L63) · [Cowart migration and per-record validation](https://github.com/zhongerxin/Cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/src/canvasSnapshot.js#L80-L128) · [MIT terms](https://github.com/zhongerxin/Cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/LICENSE)

### Distinguishing check

Measure: Reopen the imported page, target and complete set of required records. Read skipped record IDs and the first missing dependency on each skipped route.
Control: Hold one unrelated shape and its original page while removing or restoring the image asset.
Inputs: Exact source snapshot, importer and migration version, target shape ID, expected asset and parent references, and each binding's endpoints.
Hold: Preserve the source snapshot and the verified independent layer while the requested edit lacks a required record.

| Outcome | Pattern | Next step |
| --- | --- | --- |
| `required-branch-reopened` | The target shape opens and its declared parent, asset and binding endpoints resolve. The held shape remains available. | [Resolve the authored asset by representation](./resolve-an-authored-asset-by-representation.md) before a downstream edit. |
| `dependency-missing` | The page opens and the target branch loses records after a missing or rejected dependency. | Restore the specific required input, reopen the target records and verify the exact binding before editing. |

## Replay a story checkpoint with its recorded interaction result

An already recorded choice has a visible effect on the restored story, including a false or zero value.

### Choose

Save the result and rechoice policy with the checkpoint. Apply a new default to missing values. Create a separate receipt when the player deliberately chooses again.

### Test

Reopen three copies after adding a nonzero default. One has no saved choice, one records zero, and one deliberately selects another answer after reopening the zero-valued checkpoint.

### Verify

The missing value takes the default, the recorded zero replays without another prompt, and the intentional rechoice starts its own route. Reopen the original checkpoint and verify its result stays recorded.

[Pinned replay reference](https://github.com/renpy/renpy/blob/7088990571ef6fc2a51b15084bf729528ca025b3/sphinx/source/save_load_rollback.rst#L387) · [Replay terms](https://github.com/renpy/renpy/blob/7088990571ef6fc2a51b15084bf729528ca025b3/sphinx/source/license.rst#L7) (MIT) · [Pinned default reference](https://github.com/klembot/chapbook/blob/5cfd522ae88529b14ad4ec903fd3c4f4ed2a9b9e/src/runtime/state/state.ts#L202) · [Default terms](https://github.com/klembot/chapbook/blob/5cfd522ae88529b14ad4ec903fd3c4f4ed2a9b9e/LICENSE) (MIT).

## Verify LUT boundary behavior before using it on extended values

A grade needs an explicit plan for samples outside a lookup table’s domain.

### Choose

Declare a lookup table’s input domain and outside-domain behavior. Keep extended-range linear probes separate from the displayed results.

### Test

Use a toy identity mapping declared on [0,1] and samples 0.8 and 1.2. Compare a holding endpoint, an extended linear treatment, and an accidental clamp imposed before the grade.

### Verify

Record 0.8 at the interior, then distinguish the chosen 1.0 or 1.2 outcome for the highlight. Verify the result through the named viewer and preserve the original sample.

[AcademySoftwareFoundation/OpenColorIO at pinned source](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/src/OpenColorIO/ops/lut1d/Lut1DOpData.cpp) · [Terms](https://github.com/AcademySoftwareFoundation/OpenColorIO/blob/22dd9c4faa0d1b7cfb3d64d1a6e9cb454acc6cfd/LICENSE) (BSD-3-Clause).

## Verify that an edit provenance manifest binds to the delivered asset

Check that a valid provenance record describes the bytes being shown.

### Choose

Check asset binding independently of signer trust when reviewing an editorial provenance claim. Keep the delivered asset, manifest, and validation result identifiable.

### Test

Bind a local provenance record or a synthetic hash witness to one original image. Offer a slightly changed image with the same manifest as the control.

### Verify

The original passes binding and the modified asset fails binding even if the manifest itself is intact. Report the evidence scope and preserve both identifiers for review.

[contentauth/c2pa-rs at pinned source](https://github.com/contentauth/c2pa-rs/blob/8743dc1b4ea39bfec67271691886e22ff6a3d680/sdk/src/manifest.rs) · [Terms](https://github.com/contentauth/c2pa-rs/blob/8743dc1b4ea39bfec67271691886e22ff6a3d680/LICENSE-APACHE) (Apache-2.0 or MIT at the source file’s election).
