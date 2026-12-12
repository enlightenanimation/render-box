# web.pdf

Render Box operation · `op:web.pdf`

Prints an HTML page (with its CSS, images and vendor/ libraries as inputs) to out/page.pdf with the image's Chrome, with the report print settings: no header or footer, 15 s of virtual time for scripts and fonts to settle; page size and...

- Source: ops.py (OPS['web.pdf'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: page to PDF, print website, web.pdf, 网页打印文档

## Guidance

Prints an HTML page (with its CSS, images and vendor/ libraries as inputs) to out/page.pdf with the image's Chrome, with the report print settings: no header or footer, 15 s of virtual time for scripts and fonts to settle; page size and margins come from the page's own @page CSS. No internet. Noto CJK is installed, so Simplified Chinese, Japanese and Korean text prints without an embedded font. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [PDF](../format/pdf.md) (`format:pdf`): ops.py row web.pdf: writes out/page.pdf
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row web.pdf: its guidance names Chrome

## Linked from

- [render-box-pages](../skill/render-box-pages.md) (`skill:render-box-pages`) uses this
