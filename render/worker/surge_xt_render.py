# SPDX-License-Identifier: GPL-3.0-or-later
"""Surge XT, offline, as a program of its own: ``python surge_xt_render.py <events.json> <patch.json> <out.wav> <rate>``.

This file imports ``surgepy`` (Surge XT's Python binding, GPL-3.0), so it is GPL-3.0-or-later and runs only as its
own process: ``sound_music.render`` writes the two JSON files, starts this program with the binding's folder on
``PYTHONPATH`` and reads the WAV it writes. Nothing else imports it.

``patch.json`` (``studio.surge_patch.v1``, the text the model writes): ``{"params": {"scene/0/osc/0/type": 2,
"scene/0/filterunit/0/cutoff": -12.0, ...}}``. Each key is a path through ``getPatch()``'s tree, numbers indexing
lists; each value is in the parameter's own units and inside its range (``getParamMin``/``getParamMax``). Start is
Surge's init patch. ``events.json``: ``{"seconds": s, "events": [[t_s, "on"|"off", channel, key, velocity] |
[t_s, "cc", channel, cc, value] | [t_s, "bend", channel, value -8192..8191]]}``.

Exit 2 with one line on stderr for a patch it cannot use (an unknown path, a value out of range); exit 1 otherwise.
"""
import json
import struct
import sys


def fail(code, message):
    sys.stderr.write(message + "\n")
    sys.exit(code)


def node(tree, path):
    here = tree
    for part in path.split("/"):
        if isinstance(here, (list, tuple)):
            if not part.isdigit() or int(part) >= len(here):
                return None
            here = here[int(part)]
        elif isinstance(here, dict):
            if part not in here:
                return None
            here = here[part]
        else:
            return None
    return None if isinstance(here, (dict, list, tuple)) else here


def main(argv):
    if len(argv) != 5:
        fail(1, "usage: surge_xt_render.py <events.json> <patch.json> <out.wav> <rate>")
    import surgepy  # noqa: PLC0415

    events = json.load(open(argv[1]))
    patch = json.load(open(argv[2]))
    rate = int(argv[4])
    s = surgepy.createSurge(rate)
    tree = s.getPatch()
    for path, value in sorted((patch.get("params") or {}).items()):
        param = node(tree, path)
        if param is None:
            fail(2, f"params.{path} is not a Surge XT parameter path (getPatch's tree)")
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            fail(2, f"params.{path} is a number in the parameter's own units")
        lo, hi = s.getParamMin(param), s.getParamMax(param)
        if not lo <= value <= hi:
            fail(2, f"params.{path} is {lo:g} to {hi:g}; {value:g} is outside")
        s.setParamVal(param, value)
    block = s.getBlockSize()
    total = int(round(float(events["seconds"]) * rate / block)) + 1
    queue = sorted(events.get("events") or [], key=lambda e: (e[0], 0 if e[1] == "off" else 1))
    left, right, k = [], [], 0
    for b in range(total):
        now = (b + 1) * block / rate
        while k < len(queue) and queue[k][0] < now:
            e = queue[k]
            if e[1] == "on":
                s.playNote(int(e[2]), int(e[3]), int(e[4]), 0)
            elif e[1] == "off":
                s.releaseNote(int(e[2]), int(e[3]), 0)
            elif e[1] == "cc":
                s.channelController(int(e[2]), int(e[3]), int(e[4]))
            elif e[1] == "bend":
                s.pitchBend(int(e[2]), int(e[3]))
            k += 1
        s.process()
        out = s.getOutput()
        left.extend(float(v) for v in out[0])
        right.extend(float(v) for v in out[1])
    frames = len(left)
    payload = struct.pack(f"<{frames * 2}f", *[v for pair in zip(left, right) for v in pair])
    with open(argv[3], "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 36 + len(payload)) + b"WAVE" + b"fmt "
                + struct.pack("<IHHIIHH", 16, 3, 2, rate, rate * 8, 8, 32) + b"data" + struct.pack("<I", len(payload)))
        f.write(payload)


if __name__ == "__main__":
    main(sys.argv)
