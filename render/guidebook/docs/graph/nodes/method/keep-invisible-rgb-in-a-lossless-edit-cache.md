# Keep invisible RGB in a lossless edit cache

Method · `method:keep-invisible-rgb-in-a-lossless-edit-cache`

A lossless RGBA cache may hold useful color under a zero-alpha region even when current composites look identical.

- Source: docs/methods-pipeline-packaging.md#keep-invisible-rgb-in-a-lossless-edit-cache
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#keep-invisible-rgb-in-a-lossless-edit-cache)

## Decide

Decide whether the cache stores editable straight samples or a flattened visual witness. For editable samples assert all RGBA bytes, including zero-alpha pixels.

## Expected artifact

The flattened previews match and the recovered colors are still distinct. When premultiplied zeros are required, mark that representation explicitly.

## Check

Encode a transparent cyan and a transparent magenta pixel. Composite both over gray, then bring alpha to one in the decoded cache.

## Provenance

[Pinned upstream reference](https://github.com/phoboslab/qoi/blob/ffb2d2cb74a1de60819b21b939f7209aa53e91c1/qoi.h#L84) · [Upstream terms](https://github.com/phoboslab/qoi/blob/ffb2d2cb74a1de60819b21b939f7209aa53e91c1/LICENSE) (MIT).
