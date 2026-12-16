"""``video.stabilize``: measure how far the picture moves between neighbouring frames, smooth that path, and shift each
frame back onto the smooth one. Shifts only: no turn and no zoom, so a still subject never tilts.

The measuring is phase correlation on a small grey copy of each frame (NumPy). The moving is FFmpeg's own ``pad``,
``fillborders``, ``crop`` and ``overlay``, with one ``sendcmd`` line a frame, so the build stays LGPL: neither vid.stab
nor ``deshake`` (whose block matching misreads flat pictures and turns them) is used.

usage: steady.py '<json: {ffmpeg: [argv with GRAPH where the filter goes], ffprobe, video, reach, edge}>'
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

SLOT = "GRAPH"
SMALL = 320          # the grey copy's longer side, in pixels
HALF_WINDOW_S = 0.5  # the path is averaged this far to each side


def fail(message: str) -> "NoReturn":  # noqa: F821
    print("TOOL_FAILED " + message, file=sys.stderr)
    raise SystemExit(1)


def probe(ffprobe: str, video: str) -> tuple[int, int, list[float]]:
    done = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                           "stream=width,height:frame=best_effort_timestamp_time", "-of", "json", video],
                          capture_output=True, text=True)
    try:
        read = json.loads(done.stdout)
        stream = read["streams"][0]
        times = [float(f["best_effort_timestamp_time"]) for f in read["frames"]]
        return int(stream["width"]), int(stream["height"]), times
    except (ValueError, KeyError, IndexError, TypeError):
        fail("the video's frames and their times cannot be read: " + done.stderr.strip()[-200:])


def moves(ffmpeg: str, video: str, wide: int, tall: int, reach: int, count: int):
    """How far the picture moved from each frame to the next, in source pixels: ``[(dx, dy)]``, the first ``(0, 0)``."""
    import numpy as np
    scale = min(1.0, SMALL / max(wide, tall))
    w, h = max(16, int(wide * scale) // 2 * 2), max(16, int(tall * scale) // 2 * 2)
    decode = subprocess.Popen([ffmpeg, "-nostdin", "-v", "error", "-i", video, "-map", "0:v:0", "-vf",
                               f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    window = np.outer(np.hanning(h), np.hanning(w))
    ys, xs = np.fft.fftfreq(h, 1 / h), np.fft.fftfreq(w, 1 / w)          # the shift each cell of the correlation stands for
    near = (np.abs(ys)[:, None] <= max(2.0, reach * h / tall)) & (np.abs(xs)[None, :] <= max(2.0, reach * w / wide))
    out, before = [], None
    while len(out) < count:
        raw = decode.stdout.read(w * h)
        if len(raw) < w * h:
            break
        now = np.fft.rfft2((np.frombuffer(raw, np.uint8).reshape(h, w).astype(np.float32) - 128.0) * window)
        if before is None:
            out.append((0.0, 0.0))
        else:
            cross = now * np.conj(before)
            peak = np.fft.irfft2(cross / (np.abs(cross) + 1e-6), s=(h, w))
            peak = np.where(near, peak, -1.0)
            row, col = np.unravel_index(int(peak.argmax()), peak.shape)

            def fine(a: float, b: float, c: float) -> float:        # the top of the parabola through three cells
                under = a - 2 * b + c
                return 0.0 if abs(under) < 1e-9 else max(-0.5, min(0.5, 0.5 * (a - c) / under))
            dy = ys[row] + fine(peak[row - 1, col], peak[row, col], peak[(row + 1) % h, col])
            dx = xs[col] + fine(peak[row, col - 1], peak[row, col], peak[row, (col + 1) % w])
            out.append((float(dx) * wide / w, float(dy) * tall / h))
        before = now
    decode.stdout.close()
    decode.wait()
    return out


def corrections(steps: list[tuple[float, float]], times: list[float], reach: int) -> list[tuple[int, int]]:
    """The whole-pixel shift that puts each frame on the smoothed path, never more than ``reach`` either way."""
    import numpy as np
    path = np.cumsum(np.array(steps, dtype=float), axis=0)
    span = (times[-1] - times[0]) / max(1, len(times) - 1) if len(times) > 1 else 1.0
    half = max(2, int(round(HALF_WINDOW_S / span))) if span > 0 else 2
    padded = np.pad(path, ((half, half), (0, 0)), mode="edge")
    kernel = np.ones(2 * half + 1) / (2 * half + 1)
    smooth = np.stack([np.convolve(padded[:, k], kernel, mode="valid") for k in (0, 1)], axis=1)
    return [(int(round(max(-reach, min(reach, x)))), int(round(max(-reach, min(reach, y))))) for x, y in smooth - path]


def graph(edge: str, reach: int, commands: str) -> str:
    cut = f"sendcmd=f='{commands}',crop@steady=iw-{2 * reach}:ih-{2 * reach}:{reach}:{reach}:exact=1"
    grow = f"pad=iw+{2 * reach}:ih+{2 * reach}:{reach}:{reach}"
    if edge == "original":       # the moved frame lies over the frame as it was, which shows where the border opens
        return f"split[was][moves];[moves]format=yuva444p,{grow}:color=black@0,{cut}[moved];[was][moved]overlay=format=auto"
    fill = {"mirror": f",fillborders={reach}:{reach}:{reach}:{reach}:mode=mirror",
            "clamp": f",fillborders={reach}:{reach}:{reach}:{reach}:mode=smear", "blank": ""}[edge]
    return f"format=yuv444p,{grow}:color=black{fill},{cut}"


def main(argv: list[str]) -> int:
    spec = json.loads(argv[0])
    reach, edge, video = int(spec["reach"]), str(spec["edge"]), str(spec["video"])
    try:
        import numpy  # noqa: F401
    except ImportError:
        fail("this image's graphics Python carries no NumPy, which the motion measuring needs")
    wide, tall, times = probe(spec["ffprobe"], video)
    if len(times) < 2:
        fail("the video has fewer than two frames: there is no shake to measure")
    if min(wide, tall) <= 2 * reach:
        fail(f"the picture is {wide}x{tall}: range_px {reach} is more than half of its shorter side")
    steps = moves(spec["ffmpeg"][0], video, wide, tall, reach, len(times))
    if len(steps) != len(times):
        fail(f"{len(steps)} of the video's {len(times)} frames could be read")
    shifts = corrections(steps, times, reach)
    lines = []
    for k, (x, y) in enumerate(shifts):
        start = 0.0 if k == 0 else max(0.0, (times[k - 1] + times[k]) / 2)
        end = (times[k] + times[k + 1]) / 2 if k + 1 < len(times) else times[k] + 3600.0
        if end > start:
            lines.append(f"{start:.6f}-{end:.6f} [enter] crop@steady x {reach - x}, crop@steady y {reach - y};")
    folder = tempfile.mkdtemp(prefix="steady")
    commands = os.path.join(folder, "shifts.cmd")
    try:
        with open(commands, "w") as handle:
            handle.write("\n".join(lines) + "\n")
        done = subprocess.run([graph(edge, reach, commands) if token == SLOT else token for token in spec["ffmpeg"]])
    finally:
        for name in (commands, folder):
            try:
                (os.rmdir if name == folder else os.remove)(name)
            except OSError:
                pass
    if done.returncode:
        fail(f"FFmpeg ended with {done.returncode} while moving the frames")
    size = lambda rows: round(sum(abs(x) + abs(y) for x, y in rows) / len(rows), 2)   # noqa: E731
    after = [(a[0] + s1[0] - s0[0], a[1] + s1[1] - s0[1]) for a, s0, s1 in zip(steps[1:], shifts, shifts[1:])]
    print(json.dumps({"op": "video.stabilize", "frames": len(times), "range_px": reach, "edge": edge,
                      "moved_px_per_frame": {"before": size(steps[1:]), "after": size(after)},
                      "largest_shift_px": max(max(abs(x), abs(y)) for x, y in shifts)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
