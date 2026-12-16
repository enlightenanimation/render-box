# Lessons

These rules come from published practice and from one judged take of this skill. When a run fails for a reason this
skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only rules that
still hold, and prune the list at each release.

## Rules

- Design the template on the longest name and rules text. Otherwise: card 61 overflows after the art is done.
- Keep everything that matters inside the safe line. Otherwise: the cut trims names and icons.
- Shrink text only down to the minimum, then wrap. Otherwise: rules become unreadable.
- Make the art larger than the window by the bleed. Otherwise: white slivers show after the cut.
- Put crop marks outside the grid, starting at least one bleed beyond the trim. Otherwise: marks print on the art and show after the cut (`image.print_sheet` refuses a nearer offset).
- Butt cards (gutter 0) or leave twice the bleed between them, never between. Otherwise: one card's bleed covers its neighbour's edge.
