"""What ``media.verify`` decides: the expectations a caller states, the probe summary those are tested against, and
the structured verdict the worker writes to ``out/verify.json``.

Pure on purpose. The worker hands this module the ffprobe JSON, the decode counts, the three seek results and the
file's digest, so every rule is unit-tested without ffmpeg, a codec or a file. Nothing here reads the clock, a path or
the network: the same file and the same expectations always produce the same verdict.

A verification is the answer to one question a viewer asks — will this play, at the shape and length I promised, with
the audio I promised — not a quality judgement. Q rows, the film verifier and a person's eyes decide quality; this
decides whether the bytes are a complete, decodable file of the promised shape.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

SCHEMA = "media.verify.v1"

#: Seconds a duration may differ from the promise before it fails, when the caller names none.
DEFAULT_TOLERANCE_S = 0.05

#: How far a frame rate may drift from the promise: fractional rates (30000/1001 for 29.97) and a container's rounding
#: both land inside this.
FPS_TOLERANCE = 0.05

#: The container tokens an ffprobe ``format_name`` may list for each supported container, in the order they appear in
#: the usual names (``mov,mp4,m4a,3gp,3g2,mj2`` and ``matroska,webm``).
CONTAINER_TOKENS = {
    "mp4": ("mp4", "mov"),
    "mov": ("mov", "mp4"),
    "webm": ("webm",),
    "mkv": ("matroska",),
}

#: The ffprobe ``codec_name`` each promised video codec means.
VIDEO_CODECS = {"h264": ("h264",), "hevc": ("hevc",), "vp9": ("vp9",), "av1": ("av1", "libaom-av1", "libsvtav1"),
                "hap": ("hap",), "dxv": ("dxv",)}

#: The VJ texture codecs, whose ffprobe tag names the variant.
TEXTURE_CODECS = ("hap", "dxv")

AUDIO_CHOICES = ("required", "optional", "silent")


def expectations(params: Mapping[str, Any]) -> dict[str, Any]:
    """The caller's promises, with the defaults the verdict needs: every check that did not name a value is a skip."""
    tolerance = params.get("duration_tolerance_s")
    audio = params.get("audio") or "optional"
    return {
        "width": params.get("width"),
        "height": params.get("height"),
        "fps": params.get("fps"),
        "duration_s": params.get("duration_s"),
        "duration_tolerance_s": DEFAULT_TOLERANCE_S if tolerance is None else float(tolerance),
        "audio": audio,
        "video_codec": params.get("video_codec") or "any",
        "container": params.get("container"),
    }


def _number(value: Any) -> float | None:
    """A finite float from ffprobe's JSON, which writes numbers as strings and nothing as ``N/A``."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number and abs(number) != float("inf") else None


def rate(value: Any) -> float | None:
    """A frame rate from ``avg_frame_rate``/``r_frame_rate``: ``30000/1001`` is 29.97, ``0/0`` is unknown."""
    if not isinstance(value, str) or not value:
        return None
    if "/" in value:
        numerator, _, denominator = value.partition("/")
        top, bottom = _number(numerator), _number(denominator)
        return round(top / bottom, 3) if top is not None and bottom not in (None, 0) else None
    return _number(value)


def summarize(probe: Mapping[str, Any]) -> dict[str, Any]:
    """The one shape the checks read from ffprobe's answer: container, length, the first video stream, the first audio
    stream. Streams this module does not measure (data, subtitle, attachment) stay out of it."""
    fmt = probe.get("format") if isinstance(probe.get("format"), Mapping) else {}
    streams = probe.get("streams") if isinstance(probe.get("streams"), Sequence) else []
    video = next((s for s in streams if isinstance(s, Mapping) and s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if isinstance(s, Mapping) and s.get("codec_type") == "audio"), None)
    return {
        "container": str(fmt.get("format_name") or "") or None,
        "duration_s": _number(fmt.get("duration")),
        "bytes": int(_number(fmt.get("size")) or 0) or None,
        "video": {
            "codec": str(video.get("codec_name") or "") or None,
            "width": int(_number(video.get("width")) or 0) or None,
            "height": int(_number(video.get("height")) or 0) or None,
            "fps": rate(video.get("avg_frame_rate")) or rate(video.get("r_frame_rate")),
            "pix_fmt": str(video.get("pix_fmt") or "") or None,
            "frames": int(_number(video.get("nb_frames")) or 0) or None,
            # A texture codec's tag says which of its kinds the file holds (HAP's Hap1, Hap5, HapY).
            **({"tag": str(video["codec_tag_string"])} if video.get("codec_name") in TEXTURE_CODECS
               and video.get("codec_tag_string") else {}),
        } if video else None,
        "audio": {
            "codec": str(audio.get("codec_name") or "") or None,
            "channels": int(_number(audio.get("channels")) or 0) or None,
            "sample_rate": int(_number(audio.get("sample_rate")) or 0) or None,
        } if audio else None,
    }


def _check(checks: list[dict[str, Any]], failures: list[str], ident: str, status: str, expected: Any = None,
           actual: Any = None, note: str | None = None) -> None:
    checks.append({"id": ident, "status": status, "expected": expected, "actual": actual, "note": note})
    if status == "fail":
        failures.append(ident)


def evaluate(expectations: Mapping[str, Any], summary: Mapping[str, Any], *, file: str, sha256: str | None,
             decode: Mapping[str, Any] | None = None, seeks: Sequence[Mapping[str, Any]] = (),
             probe_error: str | None = None) -> dict[str, Any]:
    """The verdict: one check per promise, the decode and each seek, and the digest as evidence.

    A check whose promise is absent is a ``skip``, never a pass: a report must not read as proof of something nobody
    promised. ``passed`` is true only when no check failed, so an unreadable file, a broken decode and a wrong shape
    all fail it while the call itself still succeeds.
    """
    checks: list[dict[str, Any]] = []
    failures: list[str] = []
    expected = dict(expectations)

    if probe_error:
        _check(checks, failures, "probe", "fail", "ffprobe reads the file", None, probe_error)
        return _verdict(expected, summary, file, sha256, decode, seeks, checks, failures)
    _check(checks, failures, "probe", "pass", "ffprobe reads the file", summary.get("container"))

    container = expected.get("container")
    if not container:
        _check(checks, failures, "container", "skip", None, summary.get("container"))
    else:
        tokens = CONTAINER_TOKENS.get(str(container), (str(container),))
        name = str(summary.get("container") or "")
        ok = any(token in name.split(",") for token in tokens)
        _check(checks, failures, "container", "pass" if ok else "fail", container, summary.get("container"))

    video = summary.get("video") or {}
    wants_video = any(expected.get(key) not in (None, "any") for key in ("width", "height", "fps", "video_codec"))
    if wants_video and not video:
        # A promise about a stream the file does not have fails once here; its width, rate and codec checks would only
        # repeat that absence, so they are skips and the report names the one cause.
        _check(checks, failures, "video", "fail", "a video stream", None, "the file has no video stream")
    elif not video:
        _check(checks, failures, "video", "skip", None, None, "no video stream and no video promise")
    else:
        _check(checks, failures, "video", "pass", "a video stream", video.get("codec"))

    wanted_size = {k: int(expected[k]) for k in ("width", "height") if expected.get(k) is not None}
    if video:
        if wanted_size:
            actual_size = {key: video.get(key) for key in wanted_size}
            ok = all(actual_size[key] == value for key, value in wanted_size.items())
            _check(checks, failures, "size", "pass" if ok else "fail", wanted_size, actual_size)

        if expected.get("fps") is not None:
            wanted, actual = float(expected["fps"]), video.get("fps")
            ok = actual is not None and abs(float(actual) - wanted) <= FPS_TOLERANCE
            _check(checks, failures, "fps", "pass" if ok else "fail", wanted, actual)

        if expected.get("video_codec") not in (None, "any"):
            wanted = str(expected["video_codec"])
            actual = video.get("codec")
            ok = actual is not None and str(actual) in VIDEO_CODECS.get(wanted, (wanted,))
            _check(checks, failures, "video.codec", "pass" if ok else "fail", wanted, actual)
    else:
        # A promise about a stream the file does not have fails once, on the video check above; its width, rate and
        # codec checks would only repeat that absence.
        if wanted_size:
            _check(checks, failures, "size", "skip", wanted_size, None, "no video stream")
        if expected.get("fps") is not None:
            _check(checks, failures, "fps", "skip", float(expected["fps"]), None, "no video stream")
        if expected.get("video_codec") not in (None, "any"):
            _check(checks, failures, "video.codec", "skip", expected["video_codec"], None, "no video stream")

    if expected.get("duration_s") is not None:
        wanted = float(expected["duration_s"])
        actual = summary.get("duration_s")
        tolerance = float(expected.get("duration_tolerance_s") or DEFAULT_TOLERANCE_S)
        ok = actual is not None and abs(float(actual) - wanted) <= tolerance
        _check(checks, failures, "duration", "pass" if ok else "fail",
               {"seconds": wanted, "tolerance": tolerance}, actual)

    audio = summary.get("audio")
    policy = expected.get("audio") or "optional"
    if policy == "required":
        _check(checks, failures, "audio", "pass" if audio else "fail", "an audio stream",
               (audio or {}).get("codec"))
    elif policy == "silent":
        _check(checks, failures, "audio", "pass" if not audio else "fail", "no audio stream",
               (audio or {}).get("codec"))
    else:
        _check(checks, failures, "audio", "skip", "optional", (audio or {}).get("codec"))

    if decode is not None and not audio and decode.get("audio_seconds") is not None:
        decode = {**decode, "audio_seconds": None}  # audio facts come from audio streams only
    if decode is None:
        _check(checks, failures, "decode", "skip", None, None, "the worker was not asked to decode")
    elif decode.get("error"):
        _check(checks, failures, "decode", "fail", "first video and first audio streams decode when present",
               None, str(decode["error"])[:400])
    else:
        _check(checks, failures, "decode", "pass",
               {"video_frames_above": 0} if video else None,
               {"video_frames": decode.get("video_frames"), "audio_seconds": decode.get("audio_seconds")})

    for seek in seeks:
        ident = str(seek.get("id") or "seek")
        ok = bool(seek.get("ok"))
        _check(checks, failures, ident, "pass" if ok else "fail", {"at_s": seek.get("at_s")},
               None if ok else str(seek.get("error") or "no decoded frame")[:400])

    if sha256:
        _check(checks, failures, "digest", "pass", "the file's sha256", sha256)
    return _verdict(expected, summary, file, sha256, decode, seeks, checks, failures)


def _verdict(expected: Mapping[str, Any], summary: Mapping[str, Any], file: str, sha256: str | None,
             decode: Mapping[str, Any] | None, seeks: Sequence[Mapping[str, Any]],
             checks: list[dict[str, Any]], failures: list[str]) -> dict[str, Any]:
    """The report shape, whether or not the file could be read."""
    return {
        "schema": SCHEMA,
        "file": file,
        "passed": not failures,
        "failures": failures,
        "checks": checks,
        "expectations": dict(expected),
        "container": summary.get("container"),
        "duration_s": summary.get("duration_s"),
        "bytes": summary.get("bytes"),
        "sha256": sha256,
        "video": summary.get("video"),
        "audio": summary.get("audio"),
        "decode": dict(decode) if decode is not None else None,
        "seeks": [dict(seek) for seek in seeks],
    }


def unreadable(file: str, error: str) -> dict[str, Any]:
    """A report for a file ffprobe could not read: nothing is promised, so every promise check is absent and the probe
    itself is the one failure."""
    return evaluate({"duration_tolerance_s": DEFAULT_TOLERANCE_S, "audio": "optional"}, {}, file=file, sha256=None,
                    probe_error=error)
