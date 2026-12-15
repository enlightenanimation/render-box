# sandbox.run, runtime bash is not needed: runtime python, entry plan.py, argv: in/cuts.json in/beats.json
# Turns the scene changes media.evidence found in a gameplay capture, and the beats found in the
# music, into an edit: a clip list for media.concat and the planned cut times for measure.cuts.
# in/cuts.json  is media.evidence's out/cuts.json for the capture (scene-change times in seconds).
# in/beats.json is {"beats": [seconds, ...]} written by a first sandbox.run that calls Beat This!.
import json, sys, os

ev = json.load(open(sys.argv[1]))
scene_times = sorted(ev.get("scene_changes", []))       # unverified: the key name inside cuts.json was not read
beats = json.load(open(sys.argv[2]))["beats"]
TRAILER_S, CARD_S, MIN_CLIP_S = 30.0, 1.2, 1.5

# Candidate moments: the stretch after each scene change, at least MIN_CLIP_S long.
moments = [(a, b) for a, b in zip(scene_times, scene_times[1:]) if b - a >= MIN_CLIP_S]
assert len(moments) >= 6, "need at least six usable moments in the capture; found %d" % len(moments)

# Cut points: every fourth beat (one bar in 4/4) inside the trailer length. Gameplay starts at 0, so it is on screen within 3 s.
cut_beats = [b for i, b in enumerate(beats) if i % 4 == 0 and b < TRAILER_S]
slots = list(zip(cut_beats, cut_beats[1:] + [TRAILER_S]))
clips, cuts, k = [], [], 0
for n, (start, end) in enumerate(slots):
    dur = end - start
    if n in (2, 5, 8) and dur >= CARD_S:                 # three title cards, each on a bar line
        clips.append({"input": "cards/card%d.mp4" % (1 + (2, 5, 8).index(n)), "in_s": 0, "out_s": round(dur, 3)})
    else:
        a, b = moments[k % len(moments)]; k += 1        # next unused moment; reused only if the capture is short
        clips.append({"input": "capture.mp4", "in_s": round(a, 3), "out_s": round(min(b, a + dur), 3)})
    if n: cuts.append(round(start, 3))
clips.append({"input": "cards/logo.mp4", "in_s": 0, "out_s": 3.0})          # logo and date close the trailer
cuts.append(round(TRAILER_S, 3))

os.makedirs("out", exist_ok=True)
json.dump({"clips": clips, "width": 1920, "height": 1080, "fps": 60}, open("out/concat_params.json", "w"), indent=1)
json.dump({"cuts": cuts, "tolerance_frames": 2}, open("out/cuts_plan.json", "w"))
print(len(clips), "clips;", len(cuts), "planned cuts; first card at", clips[2]["input"] if len(clips) > 2 else None)
# A clip shorter than its slot leaves the next cut early: the plan assumes each moment is at least one bar long.
