# Reads transcript.json, drops pauses over 0.5 s and filler words, writes keep ranges for media.concat.
import json

MAX_GAP = 0.5          # seconds of silence allowed between kept words
PAD = 0.06             # keep a little air around each range
FILLER = {"um", "uh", "erm", "like,"}
TARGET = 20.0          # seconds wanted

t = json.load(open("transcript.json"))
words = [w for w in t["words"] if w["word"].lower() not in FILLER]   # unverified: field names

ranges, start, prev_end = [], None, None
for w in words:
    if start is None:
        start, prev_end = w["start"], w["end"]
    elif w["start"] - prev_end > MAX_GAP:
        ranges.append([max(0.0, start - PAD), prev_end + PAD])
        start, prev_end = w["start"], w["end"]
    else:
        prev_end = w["end"]
if start is not None:
    ranges.append([max(0.0, start - PAD), prev_end + PAD])

kept, total = [], 0.0
for a, b in ranges:                      # keep from the top until the target length is reached
    if total + (b - a) > TARGET:
        break
    kept.append({"start": round(a, 3), "end": round(b, 3)})
    total += b - a

json.dump({"ranges": kept, "seconds": round(total, 2)}, open("out/ranges.json", "w"), indent=1)
