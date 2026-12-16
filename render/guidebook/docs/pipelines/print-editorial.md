# Print and editorial design pipeline

Posters, magazines and print: brief, grid and layout, type, images, proofs, and prepress export.

Ask for it by: magazine layout, poster series for print, editorial design, print production. Lead skill: `skills/render-box-key-art-poster-and-cover-still/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: poster; a poster; print ready; print-ready; for print; printed; booklet; brochure; magazine; zine; layout; spread; invitation; book cover; flyer; leaflet; cartel; affiche; plakat; 海报; 印刷; ポスター; 포스터; плакат; print shop; for the printer; print run; packaging design; wine label; menu card; for printing; to print; sent to print; letterpress; fanzine; print in cmyk; program booklet.

Words and deliverables that point to it: poster, posters, print, printed, printing, booklet, magazine, zine, layout, pages, invitation, cover, typeset, cmyk, bleed, brochure, leaflet, flyer, printer, label, fanzine, a1, a2, a3, a4, menu, photocopied.

When a brief could also be another kind, ask: Will it be printed or laid out as pages, rather than moving?

Kind skill, every stage in full: `skills/render-pipeline-print-editorial/SKILL.md`.

Project types that follow it: `brand-identity-and-style-guide` (whole), `card-game-deck` (whole), `comic-page-and-webtoon-strip` (whole), `key-art-poster-and-cover-still` (whole), `packaging-and-label-design` (whole), `slide-deck-and-presentation` (whole), `ui-screen-and-design-system` (stages layout, type).

Styles whose craft follows it: `art-deco`, `art-nouveau-and-deco-poster`, `bauhaus-geometric`, `brutalist-web`, `comic-book-and-ben-day`, `constructivist-poster`, `illuminated-manuscript-and-gold-leaf`, `mid-century-modern`, `swiss-international-grid`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `key-art-poster-and-cover-still`: generator first. Best for the hero image, made from references in one shot. Not for the title, credits block or logo: set them in code over the image.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief and content (`brief`) | Fix format, page count, content and print specification. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | flatplan approved | content to layout |
| 2 | Grid and layout (`layout`) | Set the grid and lay out each page or poster. | `skills/render-pipeline-print-editorial/layout.md` | `typst.compile`, `measure.layout` | code route | layouts approved | layouts to type and image |
| 3 | Typography (`type`) | Set and style the type. | `skills/render-box-pages/SKILL.md` | `typst.compile`, `sandbox.run` | code route | copy matches the approved text in a text diff (sandbox.run) | type to proof |
| 4 | Illustration and images (`images`) | Make or place the illustrations and photographs. | `skills/render-box-key-art-poster-and-cover-still/SKILL.md` | `image.edit`, `svg.render` | image | art director approves each image | images to proof |
| 5 | Proofs (`proof`) | Proof pages and correct. | `skills/render-studio-review/SKILL.md` | `typst.compile`, `sandbox.run` | code route | signed proof | pages to prepress |
| 6 | Prepress and export (`prepress`) | Export print-ready PDFs with bleed, marks and colour. | `skills/render-pipeline-print-editorial/prepress.md` | `image.print_export`, `typst.compile` | code route | bleed, resolution and colour space checked | files to the printer |

## Each round: what it needs, what it adds, and the world at its end

1. **Brief and content.** Needs from the stage before: the request. In: client brief, copy. Out: brief, flatplan. Owner: editor, art director. Check that ends it: flatplan approved. World at end: brief, flatplan, added to the world.
2. **Grid and layout.** Needs from the stage before: content to layout. In: flatplan, copy. Out: layouts. Owner: designer. Check that ends it: layouts approved. World at end: layouts, added to the world beside the outputs of stage 1.
3. **Typography.** Needs from the stage before: layouts to type and image. In: layouts, copy. Out: set type. Owner: designer, typesetter. Check that ends it: copy matches the approved text in a text diff (sandbox.run). World at end: set type, added to the world beside the outputs of stages 1 to 2.
4. **Illustration and images.** Needs from the stage before: type to proof. In: layouts. Out: images at print resolution. Owner: illustrator. Check that ends it: art director approves each image. World at end: images at print resolution, added to the world beside the outputs of stages 1 to 3.
5. **Proofs.** Needs from the stage before: images to proof. In: pages. Out: proofs, corrections. Owner: editor, proofreader. Check that ends it: signed proof. World at end: proofs, corrections, added to the world beside the outputs of stages 1 to 4.
6. **Prepress and export.** Needs from the stage before: pages to prepress. In: signed pages. Out: print PDF. Owner: production artist. Check that ends it: bleed, resolution and colour space checked. World at end: print PDF, added to the world beside the outputs of stages 1 to 5.

## Studio practice, from published sources

- **Pitch meeting.** purpose: Choose which ideas fit the publication and its season.
- **Substantive and stylistic edit.** purpose: Fix structure first, then word choice, and flag facts to check. handoff: Passes to the fact-checker.
- **Fact check.** purpose: Check names, dates, quotes and libel risk and record sources.
- **Copy edit and approval.** purpose: Correct spelling, style and consistency before production. gate: Fact-checker rereads copy edit changes, then copy is approved.
- **Art direction and display copy.** purpose: Order stories, choose images and write headlines and pull quotes.
- **Layout.** purpose: Set text and images at print resolution into columns.
- **Proofreading.** purpose: Read page proofs for errors from typesetting and conversion. gate: All proofs approved before files go to the printer.
- **Preflight and export.** purpose: Scan files against the printer profile and set bleed, marks and colour.
- **Printer proofs and press check.** purpose: Review the printer proofs, send markups and check on press. gate: Signatures are read and approved, then a press check.

Sources:

- Pitch to Proof: Editorial Workflow at NUVO Magazine (Kristin Ramsey, Master of Publishing report, Simon Fraser University, 2012): https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/12917/etd7731_KRamsey.pdf
- Working with Printer's Proofs (Boston University Creative Services, ): https://sites.bu.edu/marcom-team/departments/marketing-design/print-production/working-with-printers-proofs
- Prepress (Wikipedia, ): https://en.wikipedia.org/wiki/Prepress
- Magazine Production (Wikibooks, ): https://en.wikibooks.org/wiki/Magazine_Production
