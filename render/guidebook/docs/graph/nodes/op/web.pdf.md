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

Prints an HTML page (with its CSS, images and vendor/ libraries as inputs) to out/page.pdf with the image's Chrome, with the report print settings: no header or footer, 15 s of virtual time for scripts and fonts to settle; page size and margins come from the page's own @page CSS. No internet. Noto CJK is installed, so Simplified Chinese, Japanese and Korean text prints without an embedded font. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for printing an HTML page to PDF. Not for Typst documents: use typst.compile.

## Choice

- Best for: printing an HTML page to PDF
- Not for: Typst documents
- Instead: `typst.compile`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['web.pdf'] guidance
- Evidence (costs, estimate): design estimate: web.snapshot's measured page load plus Chrome's print
- Evidence (limits, row): ops.py OPS['web.pdf'] params and guidance
- Evidence (instead, row): ops.py OPS['typst.compile'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [PDF](../format/pdf.md) (`format:pdf`): ops.py row web.pdf: writes out/page.pdf
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row web.pdf: its guidance names Chrome

## Linked from

- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-infographic-and-diagram](../skill/render-box-infographic-and-diagram.md) (`skill:render-box-infographic-and-diagram`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-pages](../skill/render-box-pages.md) (`skill:render-box-pages`) uses this
- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this
- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Liner travel poster](../style/art-deco--liner-travel-poster.md) (`style:art-deco/liner-travel-poster`) uses this
- [Bauhaus poster](../style/bauhaus-geometric--bauhaus-poster.md) (`style:bauhaus-geometric/bauhaus-poster`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Memphis object still](../style/memphis-design--memphis-object-still.md) (`style:memphis-design/memphis-object-still`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century travel poster](../style/mid-century-modern--mid-century-travel-poster.md) (`style:mid-century-modern/mid-century-travel-poster`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Identity manual page](../style/swiss-international-grid--identity-manual.md) (`style:swiss-international-grid/identity-manual`) uses this
- [Swiss poster](../style/swiss-international-grid--swiss-poster.md) (`style:swiss-international-grid/swiss-poster`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Chrome Headless print and virtual time flags](https://developer.chrome.com/docs/automation-and-testing/headless-cli) · Reviewed 2026-12-12 · web.pdf prints the supplied HTML page via a loopback server. The worker suppresses Chrome headers and footers and sets a 15000 ms virtual time budget.
  **Limit** · Only page is exposed. Virtual time gives no wall-clock completion guarantee for asynchronous page code.
