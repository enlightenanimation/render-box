# Reopen required records after a partial canvas import

Method · `method:reopen-required-records-after-a-partial-canvas-import`

A canvas can reopen its healthy layers while an annotation no longer has its parent image or binding.

- Source: docs/methods-pipeline-packaging.md#reopen-required-records-after-a-partial-canvas-import
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#reopen-required-records-after-a-partial-canvas-import)

## Decide

Read the import report and reopen the target shape, parent, asset and bindings. Follow those references until each points to a saved record. An unchanged sibling or visible page is a useful control for the healthy branch. Keep the original saved records if a needed input is missing.

## Expected artifact

The page and held shape survive the missing asset. The image, caption and binding disappear. Restoring the asset brings all six records back. A failed schema migration yields no snapshot. Read the actual reopened record IDs and the artifact hashes before placing a revised overlay.

## Check

Import a page with a held shape, an image, a caption parented to it, and a binding from the caption to the held shape. Remove the image asset and reopen. Then restore the same asset and compare the reopened IDs and binding endpoints. Measure: Reopen the imported page, target and complete set of required records. Read skipped record IDs and the first missing dependency on each skipped route. Control: Hold one unrelated shape and its original page while removing or restoring the image asset. Inputs: Exact source snapshot, importer and migration version, target shape ID, expected asset and parent references, and each binding's endpoints. Hold: Preserve the source snapshot and the verified independent layer while the requested edit lacks a required record. | Outcome | Pattern | Next step | | --- | --- | --- | | `required-branch-reopened` | The target shape opens and its declared parent, asset and binding endpoints resolve. The held shape remains available. | Resolve the authored asset by representation before a downstream edit. | | `dependency-missing` | The page opens and the target branch loses records after a missing or rejected dependency. | Restore the specific required input, reopen the target records and verify the exact binding before editing. |

## Failure clue

The page and held shape survive the missing asset. A failed schema migration yields no snapshot.

## Provenance

[Cowart record dependencies and closure](https://github.com/zhongerxin/Cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/src/canvasSnapshot.js#L24-L63) · [Cowart migration and per-record validation](https://github.com/zhongerxin/Cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/src/canvasSnapshot.js#L80-L128) · [MIT terms](https://github.com/zhongerxin/Cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/LICENSE)
