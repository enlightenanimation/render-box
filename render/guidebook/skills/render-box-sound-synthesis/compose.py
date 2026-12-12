"""Write editable music.midi and music.render inputs. No sound, upload or paid call."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path

PITCHES = "C C# D D# E F F# G G# A A# B".split()
SCALES = {"major": (0, 2, 4, 5, 7, 9, 11), "minor": (0, 2, 3, 5, 7, 8, 10)}
STYLES = ("orchestra", "electronic", "hybrid")


def compose(style="hybrid", bars=8, bpm=112, tonic="D", scale="minor",
            progression=(1, 6, 3, 7), motif=(0, 2, 4, 1), keys=()):
    """One-based scale degrees for bar roots. Motif offsets are diatonic steps from each root."""
    if style not in STYLES or tonic not in PITCHES or scale not in SCALES:
        raise ValueError("Use an orchestral, electronic or hybrid score and a supported key")
    if type(bars) is not int or not 1 <= bars <= 64 or type(bpm) is not int or not 40 <= bpm <= 240:
        raise ValueError("Use 1 to 64 bars at 40 to 240 bpm")
    if not progression or len(progression) > 64 or any(type(d) is not int or not 1 <= d <= 7 for d in progression):
        raise ValueError("Use one scale degree from 1 to 7 per chord")
    if len(motif) != 4 or any(type(d) is not int or not -5 <= d <= 7 for d in motif):
        raise ValueError("Use four motif offsets from -5 to 7")
    if len(keys) > 128 or any(type(k) is not int or not 0 <= k <= 127 for k in keys) or len(set(keys)) != len(keys):
        raise ValueError("Sample keys must be distinct MIDI pitches")
    tempo = {"schema": "studio.tempo_map.v1", "bpm": [[0, bpm]], "meter": [[0, "4/4"]],
             "key": [[0, f"{tonic} {scale}"]]}
    files = {"music/tempo.json": tempo}
    regions = {}

    def track(name, channel, voice):
        regions[name] = {"schema": "studio.midi_region.v1", "id": name, "track": name, "channel": channel,
                         "start_beat": 0, "length_beats": 4 * bars, "instrument": voice, "notes": {}}
        files[f"music/regions/{name}.region.json"] = regions[name]

    def tone(degree, base):
        octave, i = divmod(degree, 7)
        return base + PITCHES.index(tonic) + 12 * octave + SCALES[scale][i]

    def put(name, pos, duration, pitch, velocity):
        # Positions and lengths are in sixteenths, then converted to exact quarter beats.
        region = regions[name]
        nid = f"{name}-{bar:02d}-{pos:02d}"
        if nid in region["notes"]:
            raise ValueError(f"Duplicate onset in {name}")
        region["notes"][nid] = {"pitch": pitch, "vel": velocity,
                                "start": str(Fraction(16 * bar + pos, 4)), "dur": str(Fraction(duration, 4))}

    if style != "electronic":
        track("cello", 0, "gm:42")
        track("viola", 1, "gm:41")
        track("violin", 2, "gm:40")
        track("horn", 3, "gm:60")
        track("flute", 4, "gm:73")
    if style != "orchestra":
        track("pulse", 5, "surge:music/pulse.surge.json")
        files["music/pulse.surge.json"] = {"schema": "studio.surge_patch.v1", "params": {"scene/0/osc/0/type": 2}}
        track("bass", 6, "gm:38")
        track("lead", 7, "gm:80")
        track("drums", 9, "gm:0")
    if keys:
        track("slices", 8, "sfz:bank/instrument.sfz")

    for bar in range(bars):
        root = progression[bar % len(progression)] - 1
        # Dynamic arc and a short answer at phrase ends. Existing note IDs survive reharmonisation.
        energy = round(18 * min(bar + 1, bars - bar) / ((bars + 1) // 2))
        end = (bar + 1) % 4 == 0 or bar + 1 == bars
        if style != "electronic":
            put("cello", 0, 15, tone(root, 36), 64 + energy)
            put("viola", 0, 8, tone(root + 2, 48), 52 + energy)
            put("viola", 8, 7, tone(root + 4, 48), 56 + energy)
            put("horn", 0, 12 if end else 6, tone(root + 4, 48), 48 + energy)
            for i, offset in enumerate(motif):
                put("violin", i * 4, 4 if i % 2 else 3, tone(root + offset, 60), 70 + energy - 4 * (i % 2))
            put("flute", 8, 4, tone(root + 2, 72), 48 + energy)
            put("flute", 12, 3, tone(root if end else root + 4, 72), 57 + energy)
        if style != "orchestra":
            for i in range(8):
                put("pulse", i * 2, 1, tone(root + (0, 2, 4, 7)[i % 4], 48), 61 + energy - 7 * (i % 2))
            for i, offset in enumerate(motif):
                put("bass", i * 4 + 2, 2, tone(root, 36), 80 + energy)
                put("lead", i * 4, 3, tone(root + offset, 60), 62 + energy)
                put("drums", i * 4, 1, 36 if i % 2 == 0 else 38, 84 + energy)
                put("drums", i * 4 + 2, 1, 46 if i == 3 and end else 42, 60 + energy)
        if keys:
            for i, pos in enumerate((0, 6, 10, 14)):
                put("slices", pos, 2, keys[(bar * 4 + i) % len(keys)], 71 + energy)
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path, help="new source directory")
    ap.add_argument("--style", choices=STYLES, default="hybrid")
    ap.add_argument("--tonic", choices=PITCHES, default="D")
    ap.add_argument("--scale", choices=SCALES, default="minor")
    ap.add_argument("--bpm", type=int, default=112)
    ap.add_argument("--bars", type=int, default=8)
    ap.add_argument("--progression", type=int, nargs="+", default=[1, 6, 3, 7])
    ap.add_argument("--motif", type=int, nargs=4, default=[0, 2, 4, 1])
    ap.add_argument("--slices", type=Path, help="sound.resample slices.json from a bank you have rights to use")
    args = ap.parse_args()
    try:
        keys = [] if not args.slices else [s["key"] for s in json.loads(args.slices.read_text())["slices"]]
        if args.slices and not keys:
            ap.error("No playable slices")
        files = compose(args.style, args.bars, args.bpm, args.tonic, args.scale, args.progression, args.motif, keys)
        args.output.mkdir(parents=True, exist_ok=False)
        for rel, obj in files.items():
            path = args.output / rel
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
    except (KeyError, ValueError, TypeError, OSError) as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
