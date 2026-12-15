# Worked source: Templated batch video, smallest useful version

Written, not run. One vertical 8-second card filled per record with name, headline, price and photo.

World files: `validate.py`, `index.html`, `timeline.js` (a copy of `../timeline.js`), `records.csv` and the photos (supplied), `fonts/Inter.woff2`. For each record the caller writes a one-line `record.js` (`const RECORD = {...};`) as that item's input.

Calls in order:
1. `sandbox.run` with `runtime: python`, `entry: validate.py`, `argv: ["in/records.csv"]`. Read `out/report.json`; refused records go back to the person.
2. `web.snapshot` at `{at: 4}` for each index in `out/extremes.json` (items of one call, one `record.js` each). Then `image.sheet` over those stills with the record name as label.
3. Only when the extremes look right: `web.capture` for all records, sent as items of one call or as calls started together.
4. `media.verify` on every output; `image.sheet` of one frame from every twentieth output.

The three checks: `report.json` shows no refused record left unexplained; every extreme's text sits inside its slot (looked at on the sheet; a layout file per extreme for `measure.layout` is the next step); every output decodes at 8 seconds (`media.verify`).

Unverified:
- Whether items of one `web.capture` call may each carry a different input file (`record.js`); if not, each record is its own call, started together.
- The character limits in `validate.py` are estimates for the slot sizes; they need one run with the widest glyphs (W, M) to confirm.
