# Lessons

These rules come from published practice and from reading the tools, and from one judged take of this skill
(14 Dec 2026). When a run fails for a reason this skill did not warn about, add one line below: the rule, its reason and
the check that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Place the legal copy first. Otherwise: artwork that leaves no room for the ingredients.
- Design the front at shelf distance. Otherwise: a pack nobody notices.
- Mock up from the approved flat. Otherwise: a mockup that is not what gets printed.
- Keep text live in the PDF. Otherwise: a printer who cannot correct a typo.
- Place all text at least 5 percent in from every edge before the first render. Otherwise: the first take fails `measure.layout` on the safe area (judged take, 14 Dec 2026: the first take of each of the six new project types failed it).
- Read the drawn barcode back before print: the image proves a JsBarcode EAN-13 decodes to its digits and GS1 check digit with an independent decoder. Otherwise: a typo in the supplied number prints as a valid-looking code for another product. Source: GS1 EAN-13 tables; JsBarcode README.
- boxes.py adds 0.1 mm of kerf to every edge by default: give --burn 0 for a flat drawn to size, and read the panel sizes back from the SVG before a mockup. (Source: boxes.py's own option text, 14 Dec 2026; not yet run here.)
