"""``terminal.record``: a terminal session written as a VHS tape (charmbracelet/vhs 2.0.0, MIT) and recorded to video.

VHS types the tape's commands into a real shell behind ttyd (MIT), shows it in the image's Chrome and writes the
frames with FFmpeg. The call's tape keeps its settings, typing, keys and sleeps; the worker owns where it writes:
every ``Output`` line is dropped and one ``Output out/terminal.<format>`` is added, and ``Source`` and
``Screenshot`` lines are refused, so a tape reads only the call's own files and writes only under ``out/``. The
commands run in the worker's own sandbox, with no internet, like ``sandbox.run``.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
FORMATS = ("mp4", "gif", "webm")
TAPE_MAX_BYTES = 64 * 1024
REFUSED = ("Source", "Screenshot")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The tape gave no result worth using."""


def own_tape(text: str, target: str) -> str:
    """The call's tape with its ``Output`` lines replaced by one line writing ``target``; refuses Source and Screenshot."""
    kept = []
    for n, line in enumerate(text.splitlines(), 1):
        word = line.strip().split(" ", 1)[0]
        if word in REFUSED:
            raise Refusal(f"the tape's line {n} is {word}: a tape reads only its own lines and writes only the recording")
        if word == "Output":
            continue
        kept.append(line)
    return f"Output {target}\n" + "\n".join(kept) + "\n"


def probe(path: Path, ffprobe: str) -> dict[str, Any]:
    done = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                           "stream=width,height,nb_read_frames:format=duration", "-of", "json", str(path)],
                          capture_output=True, text=True, timeout=120)
    if done.returncode != 0:
        raise Failure(f"ffprobe could not read {path.name}: {done.stderr.strip()[-300:]}")
    data = json.loads(done.stdout)
    stream = (data.get("streams") or [{}])[0]
    return {"width": int(stream.get("width") or 0), "height": int(stream.get("height") or 0),
            "frames": int(stream.get("nb_read_frames") or 0), "seconds": round(float(data.get("format", {}).get("duration") or 0), 3)}


def _has_x264(ffmpeg: str) -> bool | None:
    try:
        done = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True)
    except OSError:
        return None
    return " libx264 " in done.stdout if done.returncode == 0 else None


def record(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"tape", "files", "format"}
    if unknown:
        raise Refusal(f"terminal.record takes tape, files and format, not {sorted(unknown)}")
    if "format" in params:
        fmt = params["format"]
        if fmt not in FORMATS:
            raise Refusal(f"params.format is one of {list(FORMATS)}")
    else:
        fmt = None
    vhs, ttyd, chrome = tools.get("vhs"), tools.get("ttyd"), os.environ.get("CHROME")
    if not vhs or not Path(vhs).exists() or not ttyd or not Path(ttyd).exists() or not chrome:
        raise Absent("this image carries no VHS, ttyd and Chrome")
    ffmpeg = tools.get("ffmpeg", "/usr/bin/ffmpeg")
    if fmt is None:
        fmt = "webm" if _has_x264(ffmpeg) is False else "mp4"
    elif fmt == "mp4" and _has_x264(ffmpeg) is False:
        raise Absent("this image carries no libx264 encoder for mp4; pass format webm or gif")
    tape = Path(params["tape"])
    raw = tape.read_bytes()
    if len(raw) > TAPE_MAX_BYTES:
        raise Refusal(f"the tape is {len(raw)} bytes; at most {TAPE_MAX_BYTES}")
    OUT.mkdir(exist_ok=True)
    target = OUT / f"terminal.{fmt}"
    own = Path(".terminal.tape")
    own.write_text(own_tape(raw.decode("utf-8", errors="replace"), str(target)))
    with tempfile.TemporaryDirectory() as bins:
        # VHS starts its browser by name from PATH (go-rod's launcher): the image's Chrome answers as chromium.
        os.symlink(chrome, Path(bins) / "chromium")
        path = os.pathsep.join([bins, str(Path(ttyd).parent), str(Path(tools.get("ffmpeg", "/usr/bin/ffmpeg")).parent),
                                os.environ.get("PATH", "")])
        done = subprocess.run([vhs, str(own)], capture_output=True, text=True, timeout=1500,
                              env={**os.environ, "PATH": path, "VHS_NO_SANDBOX": "true", "NO_COLOR": "1"})
    own.unlink()
    if done.returncode != 0:
        raise Failure(f"vhs exited {done.returncode}: {(done.stderr or done.stdout).strip()[-400:]}")
    if not target.is_file() or target.stat().st_size == 0:
        raise Failure(f"vhs wrote no {target}")
    seen = probe(target, tools.get("ffprobe", "/usr/bin/ffprobe"))
    if seen["frames"] < 2 or seen["width"] == 0:
        raise Failure(f"the recording holds {seen['frames']} frames at {seen['width']}x{seen['height']}")
    width = re.search(r"^\s*Set\s+Width\s+(\d+)", raw.decode("utf-8", errors="replace"), re.M)
    report = {"format": fmt, "file": target.name, **seen,
              "asked_width": int(width.group(1)) if width else None}
    (OUT / "terminal.json").write_text(json.dumps(report, indent=1))
    return {"frames": seen["frames"], "seconds": seen["seconds"]}
