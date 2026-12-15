# Worked source: Anamorphic widescreen cinema, two takes

Written and run (14 Dec 2026, `sandbox.run`, Python with numpy and Pillow).

## What runs it
One `sandbox.run` call: `runtime: "python"`, `entry: src/take.py`, `outputs: "declared"`, inputs `src/take.py` (from `../screen-and-photo-takes/take.py`), `src/look.json` (this folder's) and `src/brief.json` (`kind` `packshot` for one still, `sting` for 24 frames).

## What the judge reads
`measure.grade` on the still or the middle frame; `../screen-and-photo-takes/readings.py` adds held frames, fringe share and disparity. The page's values:

- `clip_black` between 22 and 30
- `hi_rg` between 6 and 60
- `sh_rg` between -60 and -4
- `grain` between 1.0 and 4.0
- `holds` between 0 and 0.05

Both takes passed; the readings are in the style page under Two takes through the judge.
