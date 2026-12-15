# Data desk stage 5: fact check

The kind owns this stage.

**For.** A second reader who checks the graphic, not the intention. **Takes.** The final SVGs, the story text, the
clean table and the source note.

**Makes.** The check record: one row per number, label and claim on the graphic, with the table row it comes from,
pass or the fix needed, and the version checked.

**Operations.** `sandbox.run` to pull every number and label out of the final SVG text and match each to the table;
`measure.chart_truth` on every bar chart; `measure.layout` once more for overlaps after edits.

**Check that ends it.** Every row passed on the same version that ships; the fact checker signs that version.

**World holds.** The check script and the record's template; the record of each version is kept with the review notes.

**Usual failures.** A title whose claim the chart does not show. A rounded label that disagrees with the table's
rounding. A late edit after the check, shipped unchecked.

**Hosted.** Code first.

**Ask the index.** How do I read numbers back out of an SVG chart? How do I prove a bar chart's lengths?
