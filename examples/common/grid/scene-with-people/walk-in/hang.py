"""Everything the figure does, hung on the words of its line. Run in sandbox.run on audio.speak.cpu's words.json and .wav:

    python hang.py words.json line.wav scene.json

Writes film_words.json and film_line.wav (the line where it falls in the film), cues.json (motion.gesture) and keys.json
(face.expression). Change a time here by changing the word it hangs on."""
import json
import os
import sys
import wave

words, voice, scene = sys.argv[1:4]
said, plan = json.load(open(words)), json.load(open(scene))
at, seconds = plan["line_at"], plan["seconds"]
os.makedirs("out", exist_ok=True)

film = {**said, "words": [{**w, "start": w["start"] + at, "end": w["end"] + at} for w in said["words"]],
        "sounds": [[s, a + at, b + at] for s, a, b in said.get("sounds", [])]}
json.dump(film, open("out/film_words.json", "w"), ensure_ascii=False)
with wave.open(voice, "rb") as f:
    shape, sound = f.getparams(), f.readframes(f.getnframes())
with wave.open("out/film_line.wav", "wb") as f:
    f.setparams(shape)
    f.writeframes(b"\0" * (int(at * shape.framerate) * shape.sampwidth * shape.nchannels) + sound)

when = {}
for w in film["words"]:
    when.setdefault(w["word"].strip(".,!?").lower(), (w["start"], w["end"]))
hi, name, come, inside, around = (when[k][0] for k in ("hi", "mara", "come", "in", "around"))
end = when["around"][1]
json.dump({"cues": [                                   # a hand starts before its word and arrives on it
    {"at_s": round(hi - 0.55, 2), "gesture": "wave_right", "seconds": 1.7, "weight": 1},
    {"at_s": round(come - 0.05, 2), "gesture": "open_palms", "seconds": 1.15, "weight": 0.8},
    {"at_s": round(around - 0.25, 2), "gesture": "beat_left", "seconds": 0.7, "weight": 0.9}]}, open("out/cues.json", "w"), indent=1)
brows = {"browInnerUp": 0.5, "browOuterUpLeft": 0.3, "browOuterUpRight": 0.3}
json.dump({"seconds": seconds,
           "keys": [{"at_s": 0, "expression": "neutral"}, {"at_s": 3.35, "expression": "smile", "strength": 0.6, "ease_s": 0.5},
                    {"at_s": hi - 0.15, "expression": "joy", "strength": 0.9, "ease_s": 0.35},
                    {"at_s": come - 0.2, "expression": "smile", "strength": 0.8, "ease_s": 0.4},
                    {"at_s": end - 0.1, "expression": "joy", "strength": 0.7, "ease_s": 0.4}],
           # the eyes find the lens before the head and the feet turn; shot.bpy.py turns the head
           "gaze": [{"at_s": 0, "yaw_deg": 0, "pitch_deg": -4}, {"at_s": 2.75, "yaw_deg": -20, "pitch_deg": 0},
                    {"at_s": 3.5, "yaw_deg": -4, "pitch_deg": 0}, {"at_s": around - 0.1, "yaw_deg": 14, "pitch_deg": 0},
                    {"at_s": end - 0.05, "yaw_deg": 0, "pitch_deg": 0}],
           "accents": [{"at_s": hi + 0.04, "shapes": brows, "rise_s": 0.14, "hold_s": 0.2},
                       {"at_s": inside, "shapes": {"browInnerUp": 0.45}, "rise_s": 0.13, "hold_s": 0.15},
                       {"at_s": around, "shapes": {n: 0.7 * v for n, v in brows.items()}, "rise_s": 0.13, "hold_s": 0.2}],
           "blinks": [{"at_s": t} for t in (1.1, 2.72, when["mara"][1] + 0.03, around - 0.14, min(seconds - 0.4, end + 0.35))]},
          open("out/keys.json", "w"), indent=1)
