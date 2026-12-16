"""Readings measure.grade does not give, for the screen and photographic styles: held frames, red-cyan fringe share
and disparity. Run in sandbox.run with numpy and Pillow: python readings.py out/f00.png ... (frames in order)."""
import json, sys
import numpy as np
from PIL import Image


def held_share(frames):
    """Share of frame pairs whose mean absolute difference is under 0.02 % of full scale: a repeated frame."""
    d = [np.abs(a.astype(int) - b.astype(int)).mean() / 2.55 for a, b in zip(frames, frames[1:])]
    return round(sum(v < 0.02 for v in d) / max(1, len(d)), 2)


def fringe_share(a):
    """Per cent of pixels whose red and green differ by more than 15 % of full scale (an anaglyph's coloured edges)."""
    a = a.astype(int); return round(100 * float((np.abs(a[..., 0] - a[..., 1]) > 38).mean()), 2)


def disparity(a):
    """Horizontal shift in pixels that best aligns the red channel's edges with the green channel's; 0 when aligned."""
    a = a.astype(float); r, g = np.abs(np.diff(a[..., 0], axis=1)), np.abs(np.diff(a[..., 1], axis=1))
    score = lambda s: max((r[:, s:] * g[:, :-s]).sum(), (r[:, :-s] * g[:, s:]).sum())   # noqa: E731
    best = max(range(1, 31), key=score)
    return best if score(best) > 1.05 * (r * g).sum() else 0


if __name__ == "__main__":
    frames = [np.asarray(Image.open(p).convert("RGB")) for p in sys.argv[1:]]
    mid = frames[len(frames) // 2]
    print(json.dumps({"held_share": held_share(frames) if len(frames) > 1 else None,
                      "fringe_share": fringe_share(mid), "disparity": disparity(mid)}))
