#!/usr/bin/env python3
"""Measured checks for cut-out puppet rounds (render-pipeline-cut-out-2d).

holes FRAMES --rest REST.png [--bg ff00ff] [--tol 40] [--slack 40] [--out FILE]
    Frames are renders on a key-colour background. Background pixels that cannot be reached from the frame's border
    are holes: a joint that opened, a part that left its parent. A frame fails when its hole area exceeds the rest
    pose's by more than --slack pixels.

lipsync --report report.json --alignment alignment.json --rig rig.json [--fps 24] [--min-talk 0.8]
        [--min-rest 0.8] [--pause 0.3] [--max-changes 12] [--out FILE]
    report.json is puppet.render's (mouth_sprites, one sprite a frame); alignment.json is audio.align's; the rest
    sprite is the rig's mouth sprite with the lowest from_value. During words the mouth must be off rest on at least
    --min-talk of the frames; in pauses longer than --pause seconds it must rest on at least --min-rest; no second
    may hold more than --max-changes mouth changes.

transcript --alignment alignment.json --to transcript.json
    Writes audio.align's words as the {words: [{word, start, end}]} file face.visemes reads.

mouth-keys --frames frames.json --part mouth --to mouth.curves.jsonl
    face.visemes' frame table (one shape a frame) as sprite keys on the mouth part, one key per change: a drawn mouth
    sheet shows every shape, closed ones (A, B) included, which a jawOpen threshold would fold into rest. After the
    table's last frame the mouth goes to --rest (default X), so it does not hold the last word's shape into silence.

bake --curves keys.curves.jsonl --frames N --to dense.curves.jsonl
    Writes every number channel on every frame (linear between keys, held past the ends), so motion.step can hold it;
    sprite keys pass through unchanged.

limits --motion motion.json
    puppet.render's motion.json: every part's screen angle stays inside its rig limits on every frame, the range the
    rig round proved opens no hole. (An enclosed background in animation, such as an arm raised beside the head, is a
    loop, not a torn joint; the hole check belongs to the stress poses.)

Exits 1 when a check fails. Plain Python with Pillow.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image


def _frames(path):
    p = Path(path)
    return sorted(p.glob("*.png")) if p.is_dir() else [p]


def hole_area(png, bg, tol):
    im = Image.open(png).convert("RGB")
    w, h = im.size
    px = im.load()
    is_bg = [[max(abs(c - b) for c, b in zip(px[x, y], bg)) <= tol for x in range(w)] for y in range(h)]
    seen = [[False] * w for _ in range(h)]
    stack = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while stack:
        x, y = stack.pop()
        if 0 <= x < w and 0 <= y < h and not seen[y][x] and is_bg[y][x]:
            seen[y][x] = True
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return sum(1 for y in range(h) for x in range(w) if is_bg[y][x] and not seen[y][x])


def cmd_holes(a):
    bg = tuple(int(a.bg[i:i + 2], 16) for i in (0, 2, 4))
    rest = hole_area(a.rest, bg, a.tol)
    rows = [(f.name, hole_area(f, bg, a.tol)) for f in _frames(a.frames)]
    bad = [{"frame": n, "hole_px": v} for n, v in rows if v > rest + a.slack]
    return {"check": "holes", "rest_hole_px": rest, "frames": len(rows), "worst_px": max(v for _, v in rows),
            "frames_with_new_holes": bad, "ok": not bad}


def _words(alignment):
    doc = json.loads(Path(alignment).read_text())
    return [w for line in doc.get("lines", []) for w in line.get("words", [])]


def cmd_lipsync(a):
    sprites = json.loads(Path(a.report).read_text()).get("mouth_sprites")
    if not sprites:
        return {"check": "lipsync", "ok": False, "error": "report has no mouth_sprites: the rig has no mouth"}
    mouth = json.loads(Path(a.rig).read_text())["mouth"]
    rest = min(mouth["sprites"], key=lambda s: float(s[1]))[0]
    n, fps = len(sprites), a.fps
    talk = [False] * n
    words = _words(a.alignment)
    for w in words:
        for f in range(int(w["start_s"] * fps), min(n, int(w["end_s"] * fps) + 1)):
            talk[f] = True
    pause = [False] * n
    edges = [0.0] + [t for w in words for t in (w["start_s"], w["end_s"])] + [n / fps]
    for s, e in zip(edges[0::2], edges[1::2]):
        if e - s > a.pause:
            for f in range(int(s * fps) + 1, min(n, int(e * fps))):
                pause[f] = True
    tf = [f for f in range(n) if talk[f]]
    pf = [f for f in range(n) if pause[f]]
    talk_share = sum(sprites[f] != rest for f in tf) / len(tf) if tf else 0.0
    rest_share = sum(sprites[f] == rest for f in pf) / len(pf) if pf else 1.0
    changes = [i + 1 for i in range(n - 1) if sprites[i] != sprites[i + 1]]
    busiest = max((sum(1 for c in changes if s <= c < s + fps) for s in range(0, n, max(1, fps // 4))), default=0)
    ok = talk_share >= a.min_talk and rest_share >= a.min_rest and busiest <= a.max_changes
    return {"check": "lipsync", "frames": n, "rest_sprite": rest, "talk_frames": len(tf),
            "off_rest_while_talking": round(talk_share, 3), "pause_frames": len(pf),
            "resting_in_pauses": round(rest_share, 3), "most_changes_in_a_second": busiest, "ok": ok}


def cmd_mouth_keys(a):
    doc = json.loads(Path(a.frames).read_text())
    shapes = doc.get("frames") if isinstance(doc, dict) else doc
    rows, last = [], None
    for f, s in enumerate(shapes):
        if s != last:
            rows.append({"part": a.part, "ch": "sprite", "f": f, "v": s}); last = s
    if shapes and last != a.rest:      # the table ends on the last word's shape: close the mouth after it
        rows.append({"part": a.part, "ch": "sprite", "f": len(shapes), "v": a.rest})
    Path(a.to).write_text("".join(json.dumps(r) + "\n" for r in rows))
    return {"check": "mouth-keys", "keys": len(rows), "frames": len(shapes), "ok": bool(rows)}


def cmd_bake(a):
    rows = [json.loads(x) for x in Path(a.curves).read_text().splitlines() if x.strip()]
    chans, out = {}, []
    for r in rows:
        if r["ch"] == "sprite":
            out.append(r)
        else:
            chans.setdefault((r["part"], r["ch"]), {})[int(r["f"])] = float(r["v"])
    for (part, ch), keys in chans.items():
        fs = sorted(keys)
        for f in range(a.frames):
            if f <= fs[0]:
                v = keys[fs[0]]
            elif f >= fs[-1]:
                v = keys[fs[-1]]
            else:
                lo = max(k for k in fs if k <= f); hi = min(k for k in fs if k >= f)
                v = keys[lo] if hi == lo else keys[lo] + (keys[hi] - keys[lo]) * (f - lo) / (hi - lo)
            out.append({"part": part, "ch": ch, "f": f, "v": round(v, 4)})
    Path(a.to).write_text("".join(json.dumps(r) + "\n" for r in out))
    return {"check": "bake", "channels": len(chans), "frames": a.frames, "ok": True}


def cmd_limits(a):
    doc = json.loads(Path(a.motion).read_text())
    curves, limits = doc.get("curves") or {}, doc.get("limits") or {}
    bad = []
    for name, (lo, hi) in limits.items():
        for f, v in enumerate(curves.get(name) or []):
            if not lo - 1e-6 <= v <= hi + 1e-6:
                bad.append({"curve": name, "frame": f, "value": v, "limits": [lo, hi]}); break
    return {"check": "limits", "curves_with_limits": len(limits), "outside": bad, "ok": bool(limits) and not bad}


def cmd_transcript(a):
    words = [{"word": w["text"], "start": w["start_s"], "end": w["end_s"]} for w in _words(a.alignment)]
    Path(a.to).write_text(json.dumps({"words": words}, indent=1) + "\n")
    return {"check": "transcript", "words": len(words), "ok": bool(words)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("holes")
    h.add_argument("frames"); h.add_argument("--rest", required=True); h.add_argument("--bg", default="ff00ff")
    h.add_argument("--tol", type=int, default=40); h.add_argument("--slack", type=int, default=40)
    s = sub.add_parser("lipsync")
    for k in ("--report", "--alignment", "--rig"):
        s.add_argument(k, required=True)
    s.add_argument("--fps", type=int, default=24); s.add_argument("--min-talk", type=float, default=0.8)
    s.add_argument("--min-rest", type=float, default=0.8); s.add_argument("--pause", type=float, default=0.3)
    s.add_argument("--max-changes", type=int, default=12)
    t = sub.add_parser("transcript")
    t.add_argument("--alignment", required=True); t.add_argument("--to", required=True)
    mk = sub.add_parser("mouth-keys")
    mk.add_argument("--frames", required=True); mk.add_argument("--part", default="mouth"); mk.add_argument("--rest", default="X"); mk.add_argument("--to", required=True)
    bk = sub.add_parser("bake")
    bk.add_argument("--curves", required=True); bk.add_argument("--frames", type=int, required=True); bk.add_argument("--to", required=True)
    lm = sub.add_parser("limits")
    lm.add_argument("--motion", required=True)
    for p in (h, s, t, mk, bk, lm):
        p.add_argument("--out")
    a = ap.parse_args()
    res = {"holes": cmd_holes, "lipsync": cmd_lipsync, "transcript": cmd_transcript, "mouth-keys": cmd_mouth_keys,
           "bake": cmd_bake, "limits": cmd_limits}[a.cmd](a)
    print(json.dumps(res))
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    sys.exit(0 if res["ok"] else 1)


if __name__ == "__main__":
    main()
