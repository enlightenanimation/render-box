"""Turn a shot list into a cut plan whose every cut sits on a beat frame.
Usage: plan_cuts.py <beats.json> <shots.json> <plan.json>
shots.json: [{"id": "s01", "beats": 4, "src": "shots/s01.mp4"}, ...]  (length of each shot in beats)"""
import json
import sys

beats = json.load(open(sys.argv[1]))
shots = json.load(open(sys.argv[2]))
fps = beats["fps"]
grid = [b["frame"] for b in beats["beats"]]

plan, i = [], 0
for s in shots:
    j = i + int(s["beats"])
    if j >= len(grid):          # the song ran out: the last shot runs to the end
        end = int(round(beats["duration_s"] * fps))
        plan.append({"id": s["id"], "src": s["src"], "start_frame": grid[i], "end_frame": end})
        break
    plan.append({"id": s["id"], "src": s["src"], "start_frame": grid[i], "end_frame": grid[j]})
    i = j

# Cut times in seconds, for measure.cuts (the first shot's start is not a cut).
cuts = [round(p["start_frame"] / fps, 4) for p in plan[1:]]
on_downbeat = sum(1 for p in plan[1:] if any(b["frame"] == p["start_frame"] and b["beat_in_bar"] == 1
                                              for b in beats["beats"]))
json.dump({"fps": fps, "shots": plan, "cuts_s": cuts,
           "share_of_cuts_on_downbeats": round(on_downbeat / max(1, len(cuts)), 3)},
          open(sys.argv[3], "w"), indent=1)
