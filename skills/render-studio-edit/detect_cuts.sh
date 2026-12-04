#!/usr/bin/env bash
# sandbox.run {runtime: bash, entry: detect_cuts.sh, argv: [<round render>]}: the cuts the render actually has.
# With the light set: PySceneDetect from the tool venv, run twice (content detector, then adaptive detector), and the two
# lists merged into one: a cut either detector finds counts, and two finds within 2 frames are one cut. Dark match
# cuts are often missed by one detector and caught by the other. Without the light set: ffmpeg's scene score.
# Either way writes out/scene_cuts.json, a JSON list of cut frames, for edit_check.py's `detected`.
set -euo pipefail
video="$1"; fps="${FPS:-24}"; mkdir -p out
py=/opt/tools/venv/bin/python
if "$py" -c "import scenedetect" 2>/dev/null; then
  "$py" -m scenedetect -i "$video" -o out detect-content list-scenes -f content.csv
  "$py" -m scenedetect -i "$video" -o out detect-adaptive list-scenes -f adaptive.csv
  "$py" - out/content.csv out/adaptive.csv "$fps" <<'PY'
import csv, json, sys
fps, found = float(sys.argv[3]), []
for path in sys.argv[1:3]:
    rows = open(path).read().splitlines()
    if rows and rows[0].startswith("Timecode List"):
        rows = rows[1:]
    starts = [float(r["Start Time (seconds)"]) for r in csv.DictReader(rows)]
    found += [round(s * fps) for s in starts[1:]]
merged = []
for f in sorted(found):
    if not merged or f - merged[-1] > 2:
        merged.append(f)
json.dump(merged, open("out/scene_cuts.json", "w"))
print(len(merged), "cuts")
PY
else
  ffmpeg -hide_banner -nostats -i "$video" -an -vf "select='gt(scene,0.30)',showinfo" -f null - 2>&1 \
    | sed -n 's/.*pts_time:\([0-9.]*\).*/\1/p' \
    | awk -v fps="$fps" 'BEGIN{printf "["} {printf "%s%d", (NR>1?",":""), int($1*fps+0.5)} END{print "]"}' \
    > out/scene_cuts.json
fi
ls out
