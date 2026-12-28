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
import os
import re
from typing import Any, Mapping

from ..protocol import carried, container_video, missing_encoder_message, video_encoder
from .call_inputs import guard_inputs, input_names, one_input, output_room, refuse, refuse_overwrite, tool
from .ops_tools import TOOL_RUN
PREFIX = ("-nostdin", "-hide_banner", "-y")

#: The VJ codecs: frames stored as GPU textures (DXT1, DXT5 or YCoCg-DXT5 under Snappy) that a VJ program such as
#: Resolume or VDMX draws without decoding on the CPU. HAP is Vidvox's open format (FFmpeg's hap encoder, which needs
#: libsnappy); DXV is Resolume's (FFmpeg's dxv encoder, DXT1, since FFmpeg 7.0). Both live in a QuickTime .mov, both
#: need a frame whose sides are multiples of 4, and neither takes a CRF or a bitrate.
VJ_VIDEO = frozenset({"hap", "hap_alpha", "hap_q", "dxv"})
#: Per container: the video codecs it may hold, the audio codecs, and the defaults when a call names neither.
CONTAINERS: dict[str, tuple[frozenset, frozenset, str, str]] = {
    "mp4": (frozenset({"h264", "hevc", "av1", "copy", "none"}), frozenset({"aac", "mp3", "opus", "copy", "none"}), "h264", "aac"),
    "mov": (frozenset({"h264", "hevc", "prores", *VJ_VIDEO, "copy", "none"}), frozenset({"aac", "pcm", "copy", "none"}), "h264", "aac"),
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
CPU_VIDEO = frozenset({"h264", "hevc", "vp9", "av1", "prores", "gif", *VJ_VIDEO, "copy", "none"})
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
    if (video in ("none", "copy", "gif", "prores") or video in VJ_VIDEO) and p.get("crf") is not None:
        raise refuse(f"params.crf does not apply to video {video}")
    if (video in ("none", "copy") or video in VJ_VIDEO) and p.get("video_bitrate_k") is not None:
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
    if video in VJ_VIDEO:
        # Texture blocks are 4 x 4: a side that is not a multiple of 4 is padded (clear for hap_alpha), never scaled.
        # DXV's width goes to a multiple of 16: FFmpeg 8.0's DXV decodes a 644 or 648 px wide file skewed (measured
        # 14 Dec 2026, PSNR 3 dB; 640, 656 and 1920 decode at 37 dB), so the encode pads to a width every reader takes.
        clear = "black@0" if video == "hap_alpha" else "black"
        w = 16 if video == "dxv" else 4
        graph = ",".join([*filters, f"pad=ceil(iw/{w})*{w}:ceil(ih/4)*4:0:0:color={clear}"])
        if video == "dxv":
            return ["-vf", graph, "-c:v", "dxv", "-pix_fmt", "rgba"]
        return ["-vf", graph, "-c:v", "hap", "-format", video, "-compressor", "snappy", "-chunks", "4",
                "-pix_fmt", "rgba"]
    raise refuse(f"video {video} is not a CPU codec")


#: A numbered picture: what stands before its number, the number, and the ending.
FRAME_NAME = re.compile(r"(.*?)([0-9]+)(\.(?:png|jpe?g|webp|tiff?|exr))", re.IGNORECASE)
FRAMES_FPS = 24


def frame_run(call: Any, source: str) -> list[str] | None:
    """The reader of a film whose ``input`` is its first frame: ``source`` and every picture numbered after it among
    the call's inputs, at ``params.fps`` (24 when unnamed). None when no picture follows ``source``; a missing number is refused."""
    first = FRAME_NAME.fullmatch(source)
    if not first:
        return None
    before, digits, ending = first.groups()
    numbers = {int(m[2]) for m in map(FRAME_NAME.fullmatch, input_names(call))
               if m and m[1] == before and m[3] == ending and (len(m[2]) == len(digits) or len(m[2]) > len(digits) and m[2][0] != "0")}
    start = int(digits)
    last = max(numbers, default=start)
    if last <= start:
        return None
    gap = next((n for n in range(start, last) if n not in numbers), None)
    if gap is not None:
        raise refuse(f"the frames from {source} stop before {before}{gap:0{len(digits)}d}{ending}, which is not among the call's "
                     "inputs: send every frame, or make one call for each unbroken run")
    if "%" in before:
        raise refuse(f"{source}: a frame's name holds no % sign")
    return ["-framerate", _number(call.params.get("fps", FRAMES_FPS)), "-start_number", str(start),
            "-i", f"{before}%0{len(digits)}d{ending}"]


def _film_params(call: Any) -> tuple[list[str] | None, Mapping[str, Any]]:
    """The reader of a numbered run of frames and the call's params without ``fps``, which that reader took; a file of
    its own keeps both (None, the params as they came)."""
    reader = frame_run(call, one_input(call, "input"))
    return reader, call.params if reader is None else {k: v for k, v in call.params.items() if k != "fps"}


def _command(binary: str, call: Any, video_args: list[str], audio_args: list[str], container: str,
             reader: list[str] | None = None) -> list[str]:
    reader = reader or ["-i", one_input(call, "input")]
    before, after = _trim(call.params)
    mux = ["-movflags", "+faststart"] if container in ("mp4", "mov", "m4a") else []
    maps = ["-map", "0:v:0?", "-map", "0:a:0?"] if container != "gif" else ["-map", "0:v:0"]
    refuse_overwrite(call, f"out/output.{container}")
    return guard_inputs([binary, *PREFIX, *before, *reader, *after, *maps, *video_args, *audio_args, *mux,
                         f"out/output.{container}"])


def transcode_command(call: Any) -> list[str]:
    """``media.transcode`` on the CPU: the distribution FFmpeg, every codec named by the call's enums, each made by
    an encoder this image carries (``protocol.carried``)."""
    carries = carried(call)
    container, video, audio = _codecs(call.params, CONTAINERS, CPU_VIDEO, CPU_AUDIO, "", carries)
    # DXV runs on the image's LGPL FFmpeg (``ffmpeg.lgpl``, FFmpeg 7.0 or later): the hosted image's distribution
    # FFmpeg 6.1 has no DXV encoder. On the open image both names are the one LGPL build.
    binary = tool(call, "ffmpeg.lgpl" if video == "dxv" else "ffmpeg")
    reader, params = _film_params(call)
    return _command(binary, call, _cpu_video_args(params, video, container, carries),
                    _audio_args(params, audio), container, reader)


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


# -- audio.fx and video.grade ------------------------------------------------------------------------------

def _linear(db: float) -> str:
    """A level in dB as the linear amplitude FFmpeg's dynamics filters take."""
    return f"{10 ** (float(db) / 20):.6f}"


#: ``audio.fx``'s effects in the order they run (clean, shape, dynamics, space, level), each with the parameters that
#: turn it on and the FFmpeg filter they write. Every filter is LGPL and takes numbers only: no file, no expression.
FX_CHAIN = (
    (("highpass_hz",), lambda p: f"highpass=f={_number(p['highpass_hz'])}"),
    (("lowpass_hz",), lambda p: f"lowpass=f={_number(p['lowpass_hz'])}"),
    (("denoise_db",), lambda p: f"afftdn=nr={_number(p['denoise_db'])}"),
    (("gate_db",), lambda p: f"agate=threshold={_linear(p['gate_db'])}"),
    (("deess",), lambda p: f"deesser=i={_number(p['deess'])}"),
    (("eq_hz", "eq_gain_db"), lambda p: f"equalizer=f={_number(p['eq_hz'])}:t=q:w={_number(p.get('eq_q', 1))}:g={_number(p['eq_gain_db'])}"),
    (("compress_threshold_db", "compress_ratio"),
     lambda p: f"acompressor=threshold={_linear(p['compress_threshold_db'])}:ratio={_number(p['compress_ratio'])}:attack=10:release=150"),
    (("tempo",), lambda p: f"atempo={_number(p['tempo'])}"),
    (("echo_delay_ms", "echo_decay"), lambda p: f"aecho=0.8:0.9:{_number(p['echo_delay_ms'])}:{_number(p['echo_decay'])}"),
    (("gain_db",), lambda p: f"volume={_number(p['gain_db'])}dB"),
    (("limit_db",), lambda p: f"alimiter=limit={_linear(p['limit_db'])}"),
)


def audio_fx_command(call: Any) -> list[str]:
    """``audio.fx``: a fixed-order chain of FFmpeg audio filters, each written from numbers the row bounds."""
    p = call.params
    source = one_input(call, "audio")
    filters = []
    for keys, write in FX_CHAIN:
        given = [k for k in keys if p.get(k) is not None]
        if given and len(given) != len(keys):
            raise refuse(f"params.{' and params.'.join(keys)} go together")
        if given:
            filters.append(write(p))
    if p.get("eq_q") is not None and p.get("eq_hz") is None:
        raise refuse("params.eq_q shapes the equaliser band: name params.eq_hz and params.eq_gain_db")
    if not filters:
        raise refuse("audio.fx needs at least one effect; for format, level and trim alone use audio.process")
    fmt = p.get("format", "wav")
    codec = ["-c:a", "pcm_s24le"] if fmt == "wav" else ["-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24"]
    refuse_overwrite(call, f"out/fx.{fmt}")
    return guard_inputs([tool(call, "ffmpeg"), *PREFIX, "-i", source, "-vn", "-map", "0:a:0", "-af", ",".join(filters),
                         *codec, f"out/fx.{fmt}"])


#: A staged file's name may enter a filter graph only when it holds none of the graph's own punctuation.
GRAPH_SAFE_NAME = re.compile(r"[A-Za-z0-9_./-]+")
GRADE_FILES = {"lut": (".cube",), "curve": (".acv",)}


def grade_command(call: Any) -> list[str]:
    """``video.grade``: one staged LUT (``lut3d``) or Photoshop curve (``curves``) over a clip, mixed at ``strength``."""
    p = call.params
    one_input(call, "video")
    named = [k for k in GRADE_FILES if p.get(k) is not None]
    if len(named) != 1:
        raise refuse("video.grade takes exactly one of params.lut (a .cube file) and params.curve (an .acv file)")
    kind = named[0]
    path = one_input(call, kind)
    if not path.lower().endswith(GRADE_FILES[kind]) or not GRAPH_SAFE_NAME.fullmatch(path):
        raise refuse(f"params.{kind} names a {GRADE_FILES[kind][0]} input whose name holds only letters, digits, "
                     "dot, dash, underscore and slash")
    if kind == "curve" and p.get("interp") is not None:
        raise refuse("params.interp applies to a LUT, not a curve")
    grade = (f"lut3d=file={path}:interp={p.get('interp', 'tetrahedral')}" if kind == "lut" else f"curves=psfile={path}")
    strength = float(p.get("strength", 1))
    graph = grade if strength >= 1 else f"split[a][b];[b]{grade}[g];[a][g]blend=all_mode=normal:all_opacity={_number(strength)}"
    carries = carried(call)
    shaped = {"container": p.get("container", "mp4"), **({"crf": p["crf"]} if p.get("crf") is not None else {})}
    container, video, audio = _codecs(shaped, CONTAINERS, CPU_VIDEO, CPU_AUDIO, "", carries)
    video_args = _cpu_video_args(shaped, video, container, carries)
    mux = ["-movflags", "+faststart"] if container in ("mp4", "mov") else []
    refuse_overwrite(call, f"out/graded.{container}")
    return guard_inputs([tool(call, "ffmpeg"), *PREFIX, "-i", p["video"], "-map", "0:v:0", "-map", "0:a:0?", "-vf", graph,
                         *video_args, *_audio_args(shaped, audio), *mux, f"out/graded.{container}"])


# -- video.alpha, video.gif, video.stabilize, audio.loudness, color.ocio_lut ------------------------------------

def _graph_file(call: Any, key: str, suffixes: tuple[str, ...]) -> str:
    """An input named by ``params[key]`` that may be written into a filter graph: the suffix and a plain name."""
    path = one_input(call, key)
    if not path.lower().endswith(suffixes) or not GRAPH_SAFE_NAME.fullmatch(path):
        raise refuse(f"params.{key} names a {' or '.join(suffixes)} input whose name holds only letters, digits, "
                     "dot, dash, underscore and slash")
    return path


#: ``video.alpha``'s two containers: the codec arguments that keep the alpha plane, and the pixel format.
ALPHA_CODEC = {"webm": ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-row-mt", "1", "-b:v", "0"],
               "mov": ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]}


def alpha_command(call: Any) -> list[str]:
    """``video.alpha``: a clip with an alpha channel, from a source that has one or from a fill and a matte clip."""
    p = call.params
    source = one_input(call, "video")
    matte = one_input(call, "matte", required=False)
    container = p.get("container", "webm")
    if container == "mov" and p.get("crf") is not None:
        raise refuse("params.crf applies to webm (VP9); ProRes 4444 in a mov takes none")
    codec = list(ALPHA_CODEC[container]) + (["-crf", str(p.get("crf", 30))] if container == "webm" else [])
    refuse_overwrite(call, f"out/alpha.{container}")
    head = [tool(call, "ffmpeg"), *PREFIX, "-i", source]
    if matte is None:
        body = ["-map", "0:v:0", "-vf", "format=yuva444p"]
    else:
        body = ["-i", matte, "-filter_complex", "[0:v]format=rgba[f];[1:v]format=gray[m];[f][m]alphamerge[v]", "-map", "[v]"]
    return guard_inputs([*head, *body, "-an", *codec, f"out/alpha.{container}"])


def gif_command(call: Any) -> list[str]:
    """``video.gif``: a palette made from the clip, or one the call stages, then used; the two GIF filters in one call."""
    p = call.params
    source = one_input(call, "video")
    palette = _graph_file(call, "palette", (".png",)) if p.get("palette") is not None else None
    if palette is not None and p.get("colors") is not None:
        raise refuse("params.colors sizes a palette this op makes; a staged params.palette already has its colours")
    shape = [f"fps={_number(p.get('fps', 15))}"]
    if p.get("width") is not None:
        shape.append(f"scale={p['width']}:-1:flags=lanczos")
    use = f"paletteuse=dither={p.get('dither', 'sierra2_4a')}"
    refuse_overwrite(call, "out/anim.gif")
    head = [tool(call, "ffmpeg"), *PREFIX, "-i", source]
    if palette is None:
        graph = ",".join(shape) + f",split[a][b];[a]palettegen=max_colors={p.get('colors', 256)}[p];[b][p]{use}"
        body = ["-vf", graph]
    else:
        body = ["-i", palette, "-filter_complex", f"[0:v]{','.join(shape)}[x];[x][1:v]{use}[v]", "-map", "[v]"]
    encode = guard_inputs([*head, *body, "-an", "-c:v", "gif", "-loop", str(p.get("loop", 0)), "out/anim.gif"])
    if p.get("max_kb") is None:
        return encode
    refuse_overwrite(call, "out/gif.json")
    spec = {"ffmpeg": encode, "gifsicle": tool(call, "gifsicle"), "max_kb": int(p["max_kb"])}
    return [tool(call, "python"), "-I", os.path.join(os.path.dirname(TOOL_RUN), "gif_fit.py"), json.dumps(spec, sort_keys=True)]


def stabilize_command(call: Any) -> list[str]:
    """``video.stabilize`` through ``worker/steady.py``: measured shifts on a smoothed path, moved by FFmpeg's LGPL
    ``crop``; neither the GPL vid.stab nor ``deshake``, which turns flat pictures."""
    p = call.params
    source = one_input(call, "video")
    reach = int(p.get("range_px", 16))
    carries = carried(call)
    shaped = {"container": p.get("container", "mp4"), **({"crf": p["crf"]} if p.get("crf") is not None else {})}
    container, video, audio = _codecs(shaped, CONTAINERS, CPU_VIDEO, CPU_AUDIO, "", carries)
    mux = ["-movflags", "+faststart"] if container in ("mp4", "mov") else []
    refuse_overwrite(call, f"out/stable.{container}")
    encode = guard_inputs([tool(call, "ffmpeg"), *PREFIX, "-i", source, "-map", "0:v:0", "-map", "0:a:0?", "-vf", "GRAPH",
                           *_cpu_video_args(shaped, video, container, carries), *_audio_args(shaped, audio), *mux,
                           f"out/stable.{container}"])
    spec = {"ffmpeg": encode, "ffprobe": tool(call, "ffprobe"), "video": source, "reach": reach, "edge": p.get("edge", "mirror")}
    return [tool(call, "python.gfx"), "-I", os.path.join(os.path.dirname(TOOL_RUN), "steady.py"), json.dumps(spec, sort_keys=True)]


def loudness_command(call: Any) -> list[str]:
    """``audio.loudness`` through ``tool_run.py loudness``: loudnorm measures first, then applies what it measured."""
    one_input(call, "audio")
    fmt = call.params.get("format", "wav")
    refuse_overwrite(call, f"out/loudness.{fmt}", "out/loudness.json")
    spec = {"params": dict(call.params), "inputs": sorted(input_names(call))}
    return [tool(call, "python"), "-I", TOOL_RUN, "loudness", json.dumps(spec, sort_keys=True)]


OCIO_BUILTIN = ("default", "cg-config-latest", "studio-config-latest")


def ocio_lut_command(call: Any) -> list[str]:
    """``color.ocio_lut`` through ``tool_run.py ocio_lut`` on the graphics Python, which carries OpenColorIO."""
    p = call.params
    config = one_input(call, "config", required=False)
    if config is not None and not config.lower().endswith(".ocio"):
        raise refuse("params.config is an .ocio file")
    if config is not None and p.get("builtin") is not None:
        raise refuse("name params.config (a staged .ocio file) or params.builtin, not both")
    pair = p.get("transform")
    if not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(v, str) and v.strip() and len(v) <= 120 for v in pair):
        raise refuse("params.transform is two colour space names: [from, to]")
    refuse_overwrite(call, "out/ocio.cube", "out/ocio.json")
    spec = {"params": dict(p), "inputs": sorted(input_names(call))}
    return [tool(call, "python.gfx"), "-I", TOOL_RUN, "ocio_lut", json.dumps(spec, sort_keys=True)]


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
