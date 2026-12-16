# Print stage 6: prepress and export

The kind owns this stage.

**For.** A file the printer's preflight accepts the first time. **Takes.** The signed proof pages and their sources.

**Makes.** The print PDF (one per piece, all pages), print images at 16 bits with the printer's colour profile, and a
short note of the spec the files meet.

**Operations.** `typst.compile` to PDF; `image.print_export` for each placed photograph, with the printer's output
profile and dpi; `sandbox.run` to read page sizes and image resolutions back from the files.

**Settings.** Art runs into the bleed and key content stays inside the safe area; black text and barcodes in 100
percent K, not mixed black; lines at least 0.25 pt; images at 300 ppi at placed size; fonts embedded by the compiler.

**Check that ends it.** Every page measures trim plus bleed; every image at 300 ppi or more at its placed size; colour
as the spec; the files open and the page count equals the flatplan.

**World holds.** The sources only; the PDF and print images are delivered outside the world.

**Usual failures.** RGB or low-resolution images. Hairlines that vanish in print. Barcodes in mixed black. Art made for
the wrong trim.

**Hosted.** Code first.

**Ask the index.** How do I export a print still with a colour profile? How do I check a PDF's page size?
