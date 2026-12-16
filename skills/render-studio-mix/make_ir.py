"""A generated room impulse response for afir: decaying noise, darker as it decays, mono 48 kHz 16-bit.

`sandbox.run {runtime: python, entry: make_ir.py, argv: ["0.6", "room"]}` writes out/ir/room.wav with an RT60 of
0.6 s. Standard library only. The same RT60 and seed give the same bytes, so record both in the provenance line
("generated", this script's sha256). Starting RT60s: a small bedroom 0.3 s, a living room 0.5 s, a station hall 1.8 s.
"""

from __future__ import annotations

import math
import random
import struct
import sys
import wave
from pathlib import Path

RATE = 48_000


def impulse(rt60: float, seed: int = 7) -> list[float]:
    """Exponential decay reaching -60 dB at rt60, a one-pole low-pass closing as the tail decays, peak 0.9."""
    rng = random.Random(seed)
    n = int(rt60 * 1.2 * RATE)
    out, low = [], 0.0
    for i in range(n):
        t = i / RATE
        decay = 10 ** (-3 * t / rt60)
        cutoff = 12_000 * (1 - t / (rt60 * 1.2)) + 1_500
        a = math.exp(-2 * math.pi * cutoff / RATE)
        low = (1 - a) * rng.uniform(-1, 1) + a * low
        out.append(low * decay)
    out[0] = 1.0                       # the direct sound
    peak = max(abs(v) for v in out)
    return [0.9 * v / peak for v in out]


def main(argv: list[str]) -> int:
    rt60 = float(argv[0]) if argv else 0.5
    name = argv[1] if len(argv) > 1 else "room"
    path = Path("out/ir") / f"{name}.wav"
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(b"".join(struct.pack("<h", round(v * 32767)) for v in impulse(rt60)))
    print(path, rt60)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
