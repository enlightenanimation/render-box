# Worked source: Neon night and light trails, two takes

Written and run (14 Dec 2026, `sandbox.run`, Python with numpy and Pillow).

## What runs it
One `sandbox.run` call: `runtime: "python"`, `entry: src/take.py`, `outputs: "declared"`, inputs `src/take.py` (from `../screen-and-photo-takes/take.py`), `src/look.json` (this folder's) and `src/brief.json` (`kind` `packshot` for one still, `sting` for 24 frames).

## What the judge reads
`measure.grade` on the still or the middle frame; `../screen-and-photo-takes/readings.py` adds held frames, fringe share and disparity. The page's values:

- `luma_mean` between 2 and 14
- `black_point` between 0 and 3
- `sat_p95` between 70 and 100
- `contrast` between 0 and 15
- `grain` between 0.8 and 3

Both takes passed; the readings are in the style page under Two takes through the judge.
