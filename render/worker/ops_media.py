"""The structured FFmpeg ops: ``media.transcode`` (CPU), ``media.transcode.gpu`` (NVENC), ``video.frames``,
``audio.process``, ``media.evidence`` and ``media.concat``.

``ops.py`` imports this module lazily, only when such a call's command is built; the GPU node imports it too (the GPU
tools tarball carries the whole ``render`` package), so it is standard library only. Every argv is built from the op
table's enums and numbers and the call's input names, never from a caller's own FFmpeg arguments, so no allowlist is
needed and no shell runs. Every input is behind ``-protocol_whitelist file,pipe`` (``call_inputs.guard_inputs``). A combination the builder will not make (a codec the container cannot hold, a scale on a
stream copy) is refused ``OP_NOT_ALLOWED`` by name.

Two binaries, each by its record name (``call_inputs.tool``):

- ``ffmpeg``: the CPU ops run the distribution's FFmpeg on ``render-cpu-film`` (``/usr/bin/ffmpeg``, GPL, with x264,
  x265, libvpx, SVT-AV1, LAME, Vorbis, Opus and the SoX resampler; the recipe fails when one is missing). It runs as a
  separate process on our servers and is never distributed; on a native host it is the person's own FFmpeg;
- ``ffmpeg.lgpl``: ``media.transcode.gpu`` runs the GPU node's LGPL FFmpeg (``/opt/render/bin/ffmpeg``) with NVENC.

What the image carries (``protocol.carried(call)``) decides the CPU encoders: a codec whose encoder the image lacks
is refused ``NOT_IN_IMAGE`` by name, never swapped for another, and a container whose default video is H.264 takes
the image's default instead on an image without libx264 (``container_default_video``: VP9, or AV1 in an MP4). H.264
there is Cisco's OpenH264 when the person turned it on (``-c:v libopenh264``, at a bitrate: it takes no CRF).
``media.concat`` writes ``out/output.webm`` (VP9, Opus at 48 kHz) on such an image, ``out/output.mp4`` otherwise.

Outputs: ``out/output.<container>`` for a transcode, ``out/audio.<ext>`` for audio, and ``video.frames``'s
``out/frame_NNNN.<ext>`` and ``out/sheet.<ext>`` through ``tool_run.py frames`` (it reads the duration first; with
``times`` it seeks once per named second, in the order given).
"""
from __future__ import annotations

import json
from typing import Any, Mapping

from ..protocol import carried, container_video, missing_encoder_message, video_encoder
from .call_inputs import guard_inputs, input_names, one_input, output_room, refuse, refuse_overwrite, tool
from .ops_tools import TOOL_RUN
PREFIX = ("-nostdin", "-hide_banner", "-y")

#: Per container: the video codecs it may hold, the audio codecs, and the defaults when a call names neither.
CONTAINERS: dict[str, tuple[frozenset, frozenset, str, str]] = {
    "mp4": (frozenset({"h264", "hevc", "av1", "copy", "none"}), frozenset({"aac", "mp3", "opus", "copy", "none"}), "h264", "aac"),
    "mov": (frozenset({"h264", "hevc", "prores", "copy", "none"}), frozenset({"aac", "pcm", "copy", "none"}), "h264", "aac"),
    "webm": (frozenset({"vp9", "av1", "none"}), frozenset({"opus", "vorbis", "none"}), "vp9", "opus"),
    "mkv": (frozenset({"h264", "hevc", "vp9", "av1", "prores", "copy", "none"}),
            frozenset({"aac", "opus", "mp3", "flac", "pcm", "vorbis", "copy", "none"}), "h264", "aac"),
    "gif": (frozenset({"gif"}), frozenset({"none"}), "gif", "none"),
    "mp3": (frozenset({"none"}), frozenset({"mp3", "copy"}), "none", "mp3"),
    "m4a": (frozenset({"none"}), frozenset({"aac", "copy"}), "none", "aac"),
    "wav": (frozenset({"none"}), frozenset({"pcm"}), "none", "pcm"),
    "flac": (frozenset({"none"}), frozenset({"flac"}), "none", "flac"),
    "ogg": (frozenset({"none"}), frozenset({"vorbis", "opus"}), "none", "vorbis"),
    "opus": (frozenset({"none"}), frozenset({"opus"}), "none", "opus"),
}
CPU_VIDEO = frozenset({"h264", "hevc", "vp9", "av1", "prores", "gif", "copy", "none"})
CPU_AUDIO = frozenset({"aac", "opus", "mp3", "flac", "pcm", "vorbis", "copy", "none"})
GPU_CONTAINERS = ("mp4", "mov", "mkv")
GPU_VIDEO = frozenset({"h264", "hevc", "copy", "none"})
GPU_AUDIO = frozenset({"aac", "opus", "flac", "pcm", "copy", "none"})

X26X_PRESET = {"fast": "veryfast", "medium": "medium", "slow": "slow"}
VPX_CPU_USED = {"fast": "4", "medium": "2", "slow": "1"}
SVT_PRESET = {"fast": "10", "medium": "7", "slow": "4"}
NVENC_PRESET = {"fast": "p2", "medium": "p4", "slow": "p6"}
DEFAULT_CRF = {"h264": 20, "hevc": 24, "vp9": 32, "av1": 35}
#: OpenH264's bitrate when the call names none, in kbit/s: it has no constant-quality mode the call's CRF maps to.
OPENH264_BITRATE_K = 6000
AUDIO_CODEC = {"aac": "aac", "opus": "libopus", "mp3": "libmp3lame", "flac": "flac", "pcm": "pcm_s16le",
               "vorbis": "libvorbis"}
AUDIO_BITRATE_K = {"aac": 192, "opus": 128, "mp3": 192, "vorbis": 160}


def _number(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else repr(float(value))


def _trim(p: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    """``-ss`` before the input (a fast seek; frames are re-encoded from there) and ``-t`` after it."""
    before = ["-ss", _number(p["start"])] if p.get("start") is not None else []
    after = ["-t", _number(p["duration"])] if p.get("duration") is not None else []
    return before, after


def _scale_fps(p: Mapping[str, Any]) -> list[str]:
    """The scale (aspect kept, even sides) and frame-rate filters a call asks for."""
    width, height, fps = p.get("width"), p.get("height"), p.get("fps")
    chain = []
    if width is not None and height is not None:
        chain.append(f"scale=w={width}:h={height}:force_original_aspect_ratio=decrease")
        chain.append("scale=trunc(iw/2)*2:trunc(ih/2)*2")
    elif width is not None:
        chain.append(f"scale={width}:-2")
    elif height is not None:
        chain.append(f"scale=-2:{height}")
    if fps is not None:
        chain.append(f"fps={_number(fps)}")
    return chain


def container_default_video(container: Any, carries: Mapping[str, Any]) -> str | None:
    """The video a ``container`` gets when the call names none on an image that carries ``carries``: the table's
    default, except that a container whose default is H.264 takes ``protocol.container_video`` on an image without
    libx264 (VP9, or AV1 in an MP4); None when it holds neither, so the call must name one."""
    if container not in CONTAINERS:
        return None
    videos, _, video_default, _ = CONTAINERS[container]
    if video_default == "h264" and "libx264" not in carries.get("encoders", ()):
        return container_video(videos & CPU_VIDEO, carries)
    return video_default


def _codecs(p: Mapping[str, Any], containers: Mapping[str, tuple], video_ok: frozenset, audio_ok: frozenset,
            where: str, carries: Mapping[str, Any] | None = None) -> tuple[str, str, str]:
    container = p.get("container")
    if container not in containers:
        raise refuse(f"params.container is one of {', '.join(containers)}{where}")
    videos, audios, video_default, audio_default = containers[container]
    if carries is not None and "video" not in p:
        video_default = container_default_video(container, carries)
        if video_default is None:
            named = sorted(v for v in videos & video_ok if v not in ("copy", "none") and video_encoder(v, carries))
            raise refuse(f"a {container} file has no default video on this image ("
                         + missing_encoder_message("h264", carries) + ")"
                         + (f": name video {' or '.join(named)}" if named else ""), "NOT_IN_IMAGE")
    video, audio = p.get("video", video_default), p.get("audio", audio_default)
    if video not in videos or video not in video_ok:
        raise refuse(f"a {container} file{where} cannot hold video {video}; it takes {', '.join(sorted(videos & video_ok))}")
    if audio not in audios or audio not in audio_ok:
        raise refuse(f"a {container} file{where} cannot hold audio {audio}; it takes {', '.join(sorted(audios & audio_ok))}")
    if video == "copy" and _scale_fps(p):
        raise refuse("a stream copy cannot be scaled or retimed: name a video codec")
    if video == audio == "none":
        raise refuse("a transcode keeps at least one of video and audio")
    if video in ("none", "copy", "gif", "prores") and p.get("crf") is not None:
        raise refuse(f"params.crf does not apply to video {video}")
    if video in ("none", "copy") and p.get("video_bitrate_k") is not None:
        raise refuse(f"params.video_bitrate_k does not apply to video {video}")
    if audio in ("none", "copy", "flac", "pcm") and p.get("audio_bitrate_k") is not None:
        raise refuse(f"params.audio_bitrate_k does not apply to audio {audio}")
    if audio in ("none", "copy") and (p.get("audio_rate") is not None or p.get("audio_channels") is not None):
        raise refuse(f"audio_rate and audio_channels do not apply to audio {audio}")
    return container, video, audio


def _audio_args(p: Mapping[str, Any], audio: str) -> list[str]:
    if audio == "none":
        return ["-an"]
    if audio == "copy":
        return ["-c:a", "copy"]
    args = ["-c:a", AUDIO_CODEC[audio]]
    if audio in AUDIO_BITRATE_K:
        args += ["-b:a", f"{p.get('audio_bitrate_k', AUDIO_BITRATE_K[audio])}k"]
    if p.get("audio_rate") is not None:
        args += ["-ar", str(p["audio_rate"])]
    if p.get("audio_channels") is not None:
        args += ["-ac", str(p["audio_channels"])]
    return args


def _rate(p: Mapping[str, Any], codec: str, crf: int) -> list[str]:
    """A target bitrate when the call names one, else constant quality at ``crf``."""
    if p.get("video_bitrate_k") is not None:
        k = p["video_bitrate_k"]
        return ["-b:v", f"{k}k", "-maxrate", f"{k * 2}k", "-bufsize", f"{k * 4}k"]
    return ["-crf", str(crf)] + (["-b:v", "0"] if codec in ("vp9", "av1") else [])


def _cpu_video_args(p: Mapping[str, Any], video: str, container: str,
                    carries: Mapping[str, Any] | None = None) -> list[str]:
    speed = p.get("speed", "medium")
    filters = _scale_fps(p)
    if video == "none":
        return ["-vn"]
    if video == "copy":
        return ["-c:v", "copy"]
    if video == "gif":
        graph = ",".join([*filters, "split[a][b]"]) + ";[a]palettegen[p];[b][p]paletteuse"
        return ["-vf", graph, "-c:v", "gif", "-loop", "0"]
    encoder = video_encoder(video, carries) if carries is not None else None
    if carries is not None and encoder is None:
        raise refuse(missing_encoder_message(video, carries), "NOT_IN_IMAGE")
    vf = ["-vf", ",".join(filters)] if filters else []
    crf = p.get("crf", DEFAULT_CRF.get(video))
    if video == "h264" and encoder == "libopenh264":
        if p.get("crf") is not None:
            raise refuse("OpenH264 takes a bitrate, not a CRF: name params.video_bitrate_k")
        k = p.get("video_bitrate_k", OPENH264_BITRATE_K)
        return [*vf, "-c:v", "libopenh264", "-b:v", f"{k}k", "-maxrate", f"{k * 2}k", "-pix_fmt", "yuv420p"]
    if video == "h264":
        return [*vf, "-c:v", "libx264", "-preset", X26X_PRESET[speed], *_rate(p, video, crf), "-pix_fmt", "yuv420p"]
    if video == "hevc":
        tag = ["-tag:v", "hvc1"] if container in ("mp4", "mov") else []
        return [*vf, "-c:v", "libx265", "-preset", X26X_PRESET[speed], *_rate(p, video, crf), "-pix_fmt", "yuv420p", *tag]
    if video == "vp9":
        return [*vf, "-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", VPX_CPU_USED[speed], "-row-mt", "1",
                *_rate(p, video, crf), "-pix_fmt", "yuv420p"]
    if video == "av1":
        return [*vf, "-c:v", "libsvtav1", "-preset", SVT_PRESET[speed], *_rate(p, video, crf), "-pix_fmt", "yuv420p"]
    if video == "prores":
        return [*vf, "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"]
    raise refuse(f"video {video} is not a CPU codec")


def _command(binary: str, call: Any, video_args: list[str], audio_args: list[str], container: str) -> list[str]:
    source = one_input(call, "input")
    before, after = _trim(call.params)
    mux = ["-movflags", "+faststart"] if container in ("mp4", "mov", "m4a") else []
    maps = ["-map", "0:v:0?", "-map", "0:a:0?"] if container != "gif" else ["-map", "0:v:0"]
    refuse_overwrite(call, f"out/output.{container}")
    return guard_inputs([binary, *PREFIX, *before, "-i", source, *after, *maps, *video_args, *audio_args, *mux,
                         f"out/output.{container}"])


def transcode_command(call: Any) -> list[str]:
    """``media.transcode`` on the CPU: the distribution FFmpeg, every codec named by the call's enums, each made by
    an encoder this image carries (``protocol.carried``)."""
    carries = carried(call)
    container, video, audio = _codecs(call.params, CONTAINERS, CPU_VIDEO, CPU_AUDIO, "", carries)
    return _command(tool(call, "ffmpeg"), call, _cpu_video_args(call.params, video, container, carries),
                    _audio_args(call.params, audio), container)


def transcode_gpu_command(call: Any) -> list[str]:
    """``media.transcode.gpu``: the GPU node's LGPL FFmpeg, H.264 or HEVC on NVENC, scaled on the CPU first."""
    p = call.params
    containers = {k: CONTAINERS[k] for k in GPU_CONTAINERS}
    container, video, audio = _codecs(p, containers, GPU_VIDEO, GPU_AUDIO, " on the GPU node")
    if video in ("none", "copy"):
        video_args = ["-vn"] if video == "none" else ["-c:v", "copy"]
    else:
        filters = _scale_fps(p)
        vf = ["-vf", ",".join(filters)] if filters else []
        rate = (["-b:v", f"{p['video_bitrate_k']}k", "-maxrate", f"{p['video_bitrate_k'] * 2}k"]
                if p.get("video_bitrate_k") is not None else ["-rc", "vbr", "-cq", str(p.get("crf", 23)), "-b:v", "0"])
        tag = ["-tag:v", "hvc1"] if video == "hevc" and container in ("mp4", "mov") else []
        video_args = [*vf, "-c:v", f"{video}_nvenc", "-preset", NVENC_PRESET[p.get("speed", "medium")], *rate,
                      "-pix_fmt", "yuv420p", *tag]
    return _command(tool(call, "ffmpeg.lgpl"), call, video_args, _audio_args(p, audio), container)


# -- audio.process ------------------------------------------------------------------------------------------

#: The default bitrate of each lossy audio format, in kbit/s.
FORMAT_BITRATE_K = {"mp3": 192, "opus": 128, "aac": 192, "ogg": 160}
AUDIO_FORMATS = {"wav": ("wav", None), "flac": ("flac", "flac"), "mp3": ("mp3", "libmp3lame"),
                 "opus": ("opus", "libopus"), "aac": ("m4a", "aac"), "ogg": ("ogg", "libvorbis")}
WAV_CODEC = {"16": "pcm_s16le", "24": "pcm_s24le", "32f": "pcm_f32le"}
FLAC_FORMAT = {"16": ["-sample_fmt", "s16"], "24": ["-sample_fmt", "s32", "-bits_per_raw_sample", "24"]}


def audio_command(call: Any) -> list[str]:
    """``audio.process``: resample with the SoX resampler, channels, trim, EBU R128 loudness, bit depth, format."""
    p = call.params
    source = one_input(call, "audio")
    fmt = p.get("format")
    if fmt not in AUDIO_FORMATS:
        raise refuse(f"params.format is one of {', '.join(AUDIO_FORMATS)}")
    ext, codec = AUDIO_FORMATS[fmt]
    depth = p.get("bit_depth")
    if depth is not None and fmt not in ("wav", "flac"):
        raise refuse(f"params.bit_depth applies to wav and flac, not {fmt}")
    if p.get("bitrate_k") is not None and fmt in ("wav", "flac"):
        raise refuse(f"params.bitrate_k does not apply to lossless {fmt}")
    if fmt == "flac" and depth == "32f":
        raise refuse("flac holds 16 or 24 bit samples, not 32-bit float")
    before, after = _trim(p)
    filters = []
    if p.get("loudness") is not None:
        filters.append(f"loudnorm=I={_number(p['loudness'])}:TP=-1.5:LRA=11")
    rate = p.get("sample_rate", 48000 if filters else None)
    if rate is not None:
        filters.append(f"aresample={rate}:resampler=soxr")
    args = [tool(call, "ffmpeg"), *PREFIX, *before, "-i", source, *after, "-vn", "-map", "0:a:0"]
    if filters:
        args += ["-af", ",".join(filters)]
    if p.get("channels") is not None:
        args += ["-ac", str(p["channels"])]
    if fmt == "wav":
        args += ["-c:a", WAV_CODEC[depth or "16"]]
    else:
        args += ["-c:a", codec, *(FLAC_FORMAT[depth] if fmt == "flac" and depth else [])]
        if fmt in FORMAT_BITRATE_K:
            args += ["-b:a", f"{p.get('bitrate_k', FORMAT_BITRATE_K[fmt])}k"]
    refuse_overwrite(call, f"out/audio.{ext}")
    return guard_inputs([*args, f"out/audio.{ext}"])


# -- video.frames -------------------------------------------------------------------------------------------

def frames_command(call: Any) -> list[str]:
    """``video.frames`` through ``tool_run.py frames``, which reads the duration before it picks the frame times."""
    p = call.params
    source = one_input(call, "video")
    if sum(p.get(key) is not None for key in ("every_s", "count", "times")) != 1:
        raise refuse("video.frames takes exactly one of params.every_s, params.count and params.times")
    if p.get("times") is not None and (p.get("start") is not None or p.get("duration") is not None):
        raise refuse("params.times names each second itself; start and duration apply to every_s and count")
    if p.get("columns") is not None and not p.get("sheet"):
        raise refuse("params.columns lays out the contact sheet: set params.sheet")
    room = output_room(call)
    spec = {"params": dict(p), "inputs": sorted(input_names(call)), "room": room, "source": source}
    return [tool(call, "python"), "-I", TOOL_RUN, "frames", json.dumps(spec, sort_keys=True)]


# -- media.evidence -----------------------------------------------------------------------------------------

def evidence_command(call: Any) -> list[str]:
    """``media.evidence`` through ``tool_run.py evidence`` on the gfx interpreter (Pillow measures each picture);
    the runner reads the source's duration before it checks the window and decodes."""
    p = call.params
    source = one_input(call, "source")
    mode = p.get("mode", "video")
    if p.get("end") is not None and p["end"] <= p.get("start", 0):
        raise refuse("params.end is after params.start")
    if mode == "dense" and not p.get("dense"):
        raise refuse("mode dense reads only params.dense: name the windows")
    if mode == "audio" and p.get("dense"):
        raise refuse("mode audio reads no pictures: params.dense applies to video and dense")
    if mode == "dense" and p.get("max_seconds") is not None:
        raise refuse("params.max_seconds bounds a whole window; mode dense reads only its windows")
    spec = {"params": dict(p), "inputs": sorted(input_names(call)), "room": output_room(call), "source": source}
    return [tool(call, "python.gfx"), "-I", TOOL_RUN, "evidence", json.dumps(spec, sort_keys=True)]


# -- media.concat -------------------------------------------------------------------------------------------

def concat_command(call: Any) -> list[str]:
    """``media.concat`` through ``tool_run.py concat``, which reads each clip's streams and writes its texts to files
    before it builds the graph; H.264 in yuv420p needs even sides."""
    p = call.params
    for key, default in (("width", 1080), ("height", 1920)):
        if int(p.get(key, default)) % 2:
            raise refuse(f"params.{key} is even: H.264 in yuv420p halves the colour planes")
    carries = carried(call)
    if "libx264" not in carries.get("encoders", ()) and video_encoder("vp9", carries) is None:
        raise refuse(missing_encoder_message("vp9", carries), "NOT_IN_IMAGE")
    spec = {"params": dict(p), "inputs": sorted(input_names(call)), "room": output_room(call)}
    return [tool(call, "python"), "-I", TOOL_RUN, "concat", json.dumps(spec, sort_keys=True)]
