# Worked source: Data and documentary story, smallest useful version

Written, not run. One bar chart from a supplied two-column table, in three states (drawn, sorted, one bar highlighted with a note); 15 seconds at 1920x1080, no narration yet.

World files: `clean.py`, `index.html`, `timeline.js` (a copy of `../timeline.js`), `table.csv` (supplied), `fonts/Inter.woff2`.

Calls in order:
1. `sandbox.run` with `runtime: python`, `entry: clean.py`, `argv: ["in/table.csv"]`: validates the table, writes `out/data.js` and `out/layout.json`. Keep both in the world beside the page.
2. `measure.layout` with `layout: layout.json`, `expect` the title and every row name.
3. `web.snapshot`, items `{at: 3}`, `{at: 7}`, `{at: 12}`: one look per state.
4. `web.capture` with `fps: 30`.

The three checks: bar widths in `layout.json` are linear in the table's values (recomputed in a second `sandbox.run`, tolerance 1 px); no label overlaps or leaves the safe area (`measure.layout`); every row name present (`expect`).

Unverified: the page and `clean.py` repeat the same geometry constants by hand; a mismatch would make the layout check lie, so the next step is one shared `geometry.json`. The single-root page form is unverified as in the app demo example.
