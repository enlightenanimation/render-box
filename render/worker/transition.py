"""``video.transition``: clips joined with a named transition over each cut, through FFmpeg's ``xfade`` and
``acrossfade``. ``join(params, tools)`` writes ``out/output.mp4`` (WebM where the image has no libx264) and
``out/transition.json``, the time of every cut in the joined film.

A transition overlaps two clips, so the film is shorter than its clips by the transitions' lengths, and a clip must
be longer than the transitions on its two sides. The plan (``plan``) and the graph (``graph``) are plain arithmetic
and text, tested without FFmpeg."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Mapping, Sequence

#: The ``xfade`` transitions offered: each is in FFmpeg 4.3 and later.
TRANSITIONS = ("fade", "fadeblack", "fadewhite", "dissolve", "wipeleft", "wiperight", "wipeup", "wipedown",
               "slideleft", "slideright", "slideup", "slidedown", "smoothleft", "smoothright", "circleopen",
               "circleclose", "radial", "pixelize")
CLIPS_MAX = 16
KNOWN = {"clips", "transition", "transitions", "duration", "width", "height", "fps", "crf"}


class Absent(Exception):
    """The image lacks what the op needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input gave no film worth returning."""


def plan(lengths: Sequence[float], names: Sequence[str], duration: float) -> list[dict[str, Any]]:
    """Each cut's transition and where it starts in the joined film (``xfade``'s offset): the film so far, less the
    transition. A clip shorter than the transitions on its sides cannot carry them."""
    if len(names) != len(lengths) - 1:
        raise Refusal(f"{len(lengths)} clips have {len(lengths) - 1} cuts: params.transitions names {len(names)}")
    for index, length in enumerate(lengths):
        sides = (index > 0) + (index < len(lengths) - 1)
        if length <= sides * duration + 0.04:
            raise Refusal(f"clip {index} is {length:.2f} s: it carries {sides} transition(s) of {duration:g} s and "
                          "must be longer than them together")
    cuts, total = [], lengths[0]
    for index, name in enumerate(names):
        offset = total - duration
        cuts.append({"cut": index + 1, "transition": name, "starts_s": round(offset, 3), "duration_s": duration})
        total = offset + lengths[index + 1]
    return cuts


def graph(lengths: Sequence[float], sound: Sequence[bool], cuts: Sequence[Mapping[str, Any]], width: int, height: int,
          fps: float, rate: int) -> str:
    """The filter graph: every clip made one size, rate, pixel format and timebase (``xfade`` refuses a mix), a silent
    track for a clip with no sound, then one ``xfade`` and one ``acrossfade`` a cut. Outputs ``[outv]`` and ``[outa]``."""
    layout = f"aformat=sample_fmts=fltp:sample_rates={rate}:channel_layouts=stereo"
    parts = []
    for index, length in enumerate(lengths):
        parts.append(f"[{index}:v]scale=w={width}:h={height}:force_original_aspect_ratio=decrease,"
                     f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={fps:g},format=yuv420p,"
                     f"settb=AVTB,setpts=PTS-STARTPTS[v{index}]")
        source = f"[{index}:a]" if sound[index] else f"anullsrc=r={rate}:cl=stereo,"
        parts.append(f"{source}atrim=duration={length:.3f},asetpts=PTS-STARTPTS,{layout}[a{index}]")
    video, audio = "[v0]", "[a0]"
    for index, cut in enumerate(cuts, start=1):
        last = index == len(cuts)
        nv, na = ("[outv]", "[outa]") if last else (f"[xv{index}]", f"[xa{index}]")
        parts.append(f"{video}[v{index}]xfade=transition={cut['transition']}:duration={cut['duration_s']:g}:"
                     f"offset={cut['starts_s']:.3f}{nv}")
        parts.append(f"{audio}[a{index}]acrossfade=d={cut['duration_s']:g}:c1=tri:c2=tri{na}")
        video, audio = nv, na
    return ";".join(parts)


def facts(path: str, ffprobe: str) -> dict[str, Any]:
    done = subprocess.run([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                          stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failure(f"{path} is not a video FFmpeg can read: {done.stderr[-300:]}")
    doc = json.loads(done.stdout)
    streams = doc.get("streams") or []
    picture = next((s for s in streams if s.get("codec_type") == "video"), None)
    if picture is None:
        raise Refusal(f"{path} has no video stream")
    try:
        length = float(picture.get("duration") or doc["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        raise Failure(f"{path} states no length") from None
    return {"length": length, "width": int(picture["width"]), "height": int(picture["height"]),
            "sound": any(s.get("codec_type") == "audio" for s in streams)}


def names_for(params: Mapping[str, Any], cuts: int) -> list[str]:
    each = params.get("transitions")
    names = list(each) if each is not None else [params.get("transition") or "fade"] * cuts
    wrong = [n for n in names if n not in TRANSITIONS]
    if wrong:
        raise Refusal(f"{wrong[0]} is not a transition: {', '.join(TRANSITIONS)}")
    return names


def join(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of video.transition")
    ffmpeg, ffprobe = tools.get("ffmpeg"), tools.get("ffprobe")
    if not ffmpeg or not ffprobe:
        raise Absent("this image carries no FFmpeg")
    clips = list(params.get("clips") or ())
    if not 2 <= len(clips) <= CLIPS_MAX:
        raise Refusal(f"params.clips lists 2 to {CLIPS_MAX} videos")
    duration = float(params.get("duration", 0.5))
    read = [facts(clip, ffprobe) for clip in clips]
    lengths = [r["length"] for r in read]
    cuts = plan(lengths, names_for(params, len(clips) - 1), duration)
    width = int(params.get("width") or read[0]["width"]) // 2 * 2
    height = int(params.get("height") or read[0]["height"]) // 2 * 2
    fps = float(params.get("fps") or 30)
    encoders = subprocess.run([ffmpeg, "-hide_banner", "-encoders"], stdin=subprocess.DEVNULL, capture_output=True,
                              text=True).stdout
    if " libx264 " in encoders:
        rate, target = 44100, "out/output.mp4"
        encode = ["-c:v", "libx264", "-preset", "medium", "-crf", str(int(params.get("crf", 18))), "-pix_fmt",
                  "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "96k", "-ar", "44100"]
    elif " libvpx-vp9 " in encoders:
        rate, target = 48000, "out/output.webm"
        encode = ["-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", "2", "-row-mt", "1", "-crf",
                  str(int(params.get("crf", 32))), "-b:v", "0", "-pix_fmt", "yuv420p", "-c:a", "libopus", "-b:a",
                  "96k", "-ar", "48000"]
    else:
        raise Absent("this image carries neither a libx264 nor a libvpx-vp9 encoder")
    Path("out").mkdir(exist_ok=True)
    inputs = [arg for clip in clips for arg in ("-i", clip)]
    done = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex",
                           graph(lengths, [r["sound"] for r in read], cuts, width, height, fps, rate),
                           "-map", "[outv]", "-map", "[outa]", *encode, target],
                          stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failure(f"FFmpeg did not join the clips: {done.stderr[-300:]}")
    expected = round(sum(lengths) - duration * len(cuts), 3)
    written = facts(target, ffprobe)["length"]
    if abs(written - expected) > 0.25:
        raise Failure(f"the film is {written:.2f} s, not the {expected:.2f} s its clips and transitions make")
    report = {"schema": "render.video_transition.v1", "output": target, "width": width, "height": height, "fps": fps,
              "duration_s": round(written, 3), "expected_s": expected, "cuts": cuts,
              "clips": [{"input": c, "length_s": round(n, 3), "sound": r["sound"]} for c, n, r in zip(clips, lengths, read)]}
    Path("out/transition.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"video_encoder": encode[1], "cuts": len(cuts)}
