---
name: render-pipeline-print-editorial
description: The whole production pipeline of print and editorial design, in order - brief and flatplan, grid and layout, typography, illustration and images, proofs, prepress and export - each stage a round on one world with its operations, settings, the measured check that ends it and what the world then holds. Load it first for a poster, a magazine or report spread, a book or zine, a flyer or a one-page sheet meant to be printed; it names the skill that does each stage's build.
---

# Print and editorial: the pipeline

A printed piece is judged twice: by a reader, and by a printer's preflight. The approved copy and the print
specification are the truths, and every stage answers to them. Layout and type are code (a Typst document), so the
text that prints is the text that was approved. Work as rounds on one world (`render-box-worlds`): each stage writes
source only, renders once, ends on its measured check and is kept or branched. The stage ids are pipeline-build's for
the kind `print-editorial`.

Neighbours: one picture with a title (poster art, cover, capsule) is `render-box-key-art-poster-and-cover-still`; a
comic page is `render-box-comic-page-and-webtoon-strip`; a box or label flat is `render-box-packaging-and-label-design`;
a report from measured numbers is `render-box-engineering-report-with-plots`. Typst calls and proofs in detail:
`render-box-documents-diagrams`. Styles: what a chosen style changes per stage is read from
`docs/styles/<style-slug>.md`, section Production, before layout.

## Stage order

| # | Stage | Makes | Build skill | Check that ends it |
|---|---|---|---|---|
| 1 | brief | print spec, flatplan, approved copy | `render-studio-brief` (method) | every spec number set; copy signed |
| 2 | layout | grid and page frames | this folder, `layout.md` | nothing outside the safe area; no overlap |
| 3 | type | set type in the frames | this folder, `layout.md` | copy equals the approved text |
| 4 | images | illustrations and photos at print size | `render-box-key-art-poster-and-cover-still` | effective resolution 300 ppi |
| 5 | proof | proof pages, corrections | this skill, stage 5 below | every correction closed |
| 6 | prepress | print PDF, print images | this folder, `prepress.md` | trim, bleed, resolution, colour checked |

## 1. Brief and content (`brief`)
For: the numbers and words every later check reads. Takes: the client brief, copy, the printer's specification.
Makes: the print spec (trim size, bleed, safe margin, page count, colour mode, paper), the flatplan (what goes on
which page), the approved copy as a text file. Ops: none; the spec is data. Check: trim, bleed and safe margin set in
mm; page count a multiple the binding allows; the copy signed. Hosted: code first. Ask: what bleed does a printer
usually ask for? Sources: SOURCES.md, stage 1.

## 2. Grid and layout (`layout`)
For: a grid that holds every page. Takes: spec, flatplan, copy. Makes: the Typst document with page size equal to
trim plus bleed, margins, columns and baseline, one frame per element. Ops: `typst.compile` to 300 ppi PNG pages;
`sandbox.run` with `tesseract ... tsv` word boxes against the safe margin (Typst SVG has no text elements for
`measure.layout`). Check: no text frame inside the safe margin's edge zone; no
overlap; every page in the flatplan exists. Detail: `layout.md`. Hosted: code first. Ask: how do I set a
12-column grid in Typst? Sources: stage 2.

## 3. Typography (`type`)
For: legible, correct text. Takes: layouts, approved copy. Makes: set type with styles for headline, deck, body,
caption. Ops: `typst.compile`; `sandbox.run` with `tesseract` on the 300 ppi pages to diff the words read back against
the approved copy. Settings: body text at 9 pt or more; no text under 6 pt; small light text on dark
avoided. Check: the diff is empty; no widow or orphan line the editor rejects. Hosted: code first: a generator never
sets the words. Ask: how do I compare the words on a page with the approved copy? Sources: stage 3.

## 4. Illustration and images (`images`)
For: pictures that print sharp. Takes: layouts with image frames and their sizes. Makes: illustrations and photos at
the frame's print size. Ops: `svg.render` for vector art; `image.edit` for crops; `image.print_export` for 16-bit
print stills with an output profile. Settings: 300 ppi at the placed size; vector where the art allows. Check:
effective resolution of every placed image 300 ppi or more; the art director's yes per image. Hosted: generator first
for illustration, judged at placed size; never for text inside the picture. Point: the key-art skill for a hero
image. Ask: how large must a photo be for a full-bleed A4 page? Sources: stage 4.

## 5. Proofs (`proof`)
For: corrections against versions. Takes: compiled pages. Makes: proof pages and a correction list, each correction
naming page, frame and version. Ops: `typst.compile` to PNG pages at proof resolution; `sandbox.run` for the copy
diff again; `measure.visual` of each page against the previous proof to see what moved. Check: every correction closed
on a later version; the copy diff empty; the signed proof. Hosted: code first.

## 6. Prepress and export (`prepress`)
For: a file the printer accepts. Takes: the signed pages. Makes: the print PDF and print images. Ops: `typst.compile`
to PDF; `image.print_export` with the printer's output profile. Settings: art runs into the bleed, key content inside
the safe area; black text and barcodes in 100 percent K; lines at least 0.25 pt. Check: page size equals trim plus
bleed on every page; images at 300 ppi; colour as the spec. Detail: `prepress.md`. Hosted: code first.

## Order of rounds when unsure

Spec and grid on empty frames, then the copy in body styles, then headlines and captions, then image frames with
placeholders, then the images, then proofs, then prepress.

## Where to read more

Typst calls and page images: `render-box-documents-diagrams`. Bleed and safe margin for one picture: the key-art
skill. SOURCES.md marks each stage that has no practitioner source yet.
