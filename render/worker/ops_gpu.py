"""The ffmpeg allowlist (``ffmpeg.nvenc`` here, ``ffmpeg.run`` through ``ops_cpu``) and the one-shot Blender argv
(``blender.render.gpu`` here, the CPU ``blender.render`` through ``ops_cpu``).

``ops.py`` imports this module lazily, only when such a call's command is built, so the op table and these builders
have one owner each. Both take the worker's ``protocol.WorkerCall`` and return the argv the worker runs with
``cwd`` = ``/work/scratch``, where the call's inputs sit at their declared paths. Neither runs a shell, so nothing a
caller sends is ever interpreted by one. A call the builder will not run raises ``protocol.RenderRefusal`` with
``OP_NOT_ALLOWED`` (or ``OUTPUT_SLOTS_EXCEEDED`` for a Blender frame range that cannot fit its slots), naming the
option, codec, format or filter it refused.

``ffmpeg_command(call)``: ``params.args`` is the caller's ffmpeg argv without the program name. The binary is the
record's ``ffmpeg.lgpl`` (``call_inputs.tool``: the GPU image's LGPL build, ``/opt/render/bin/ffmpeg``, no GPL or
nonfree parts; a native host's own FFmpeg), and the builder refuses, by name:

- any option not in ``OPTIONS`` (so ``-filter_script``, ``-attach``, ``-dump_attachment``, ``-progress``,
  ``-report``, ``-protocol_whitelist`` and the like never reach the binary);
- a codec outside ``CODECS``: ``libx264``, ``libx265`` and the other GPL or nonfree codecs are named as such;
  NVENC (``h264_nvenc``, ``hevc_nvenc``), ``libopenh264`` and SVT-AV1 (``libsvtav1``; the T4 has no AV1 encoder)
  are allowed;
- a format outside ``FORMATS`` (no ``tee``, ``hls``, ``dash``, ``segment`` or pipes);
- a filter outside ``FILTERS``: GPL-only filters (``GPL_FILTERS``) and filters that read files or reach a network
  (``IO_FILTERS``) are named as such, any other unknown filter as unknown; a filter option that names a file must
  name one of the call's inputs, and no filter value may be an absolute path, climb with ``..`` or carry a URL;
- an input that is not one of the call's inputs (an image sequence ``%04d`` pattern must match at least one) unless
  it follows ``-f lavfi`` (then it is a filter graph of allowed sources and filters);
- an output outside ``out/`` (the op's one declared folder).

Then one addition: a ``drawtext`` that names no font file of its own gets ``fontfile=`` the record's
``caption-font`` (DejaVu Sans Bold, ``with_default_font``). The LGPL build has no fontconfig, so without one drawtext
has no face to draw in and FFmpeg exits 234 before a frame; a caller who wants another face sends its font file as an
input and names it.

``blender_command(call)``: ``blender -b --factory-startup --disable-autoexec -noaudio <blend>
--python-exit-code 3 -o out/frame_#### --python blender_scene.py -a -- --compute gpu --patch <json>``. The scene
script (``blender_scene.py``, the rule one-shot renders, sessions and the node's boot probe share) applies the call's
patch, every ``blender.render.gpu`` param but ``blend``: engine (``CYCLES``, ``BLENDER_EEVEE``, ``BLENDER_WORKBENCH``),
samples, the frame range (required, so the frame count is known before a node is bought), and, when the op's params
carry them, the Blender session family's other patch keys (camera, ``resolution_x``/``resolution_y``,
``resolution_percentage``, ``transforms``, ``materials``, ``visibility``); frames are PNG. Then the device rule: Cycles renders with OptiX on
the node's GPU and on nothing else (``BLENDER_OPTIX_UNAVAILABLE``, exit 3, never a CPU render billed at the GPU
node's rate), and EEVEE or Workbench must render through NVIDIA's driver (``BLENDER_GPU_UNAVAILABLE`` otherwise).
The frame count must fit the call's output slots (all but the log's). ``blender_patch(params, compute=...)`` is the
patch check alone and ``blender_argv(blender, blend, patch, compute, script=None)`` the argv (``blender`` is the record's
Blender, ``call_inputs.tool(call, "blender")``), which the CPU ``blender.render``
shares with ``compute`` ``cpu`` (where ``blend`` may be None and a ``script`` input runs before the scene rule).
"""
from __future__ import annotations

import json
import os
import re
from typing import Iterable

from ..protocol import RenderRefusal, WorkerCall, carried, valid_path
from . import scene_rule
from .call_inputs import tool

#: Put before every file input the builder passes: the protocols that input may open.
PROTOCOL_WHITELIST = ("-protocol_whitelist", "file,pipe")
#: The scene script Blender runs after loading the file: the package's own (``/opt/render/render/worker/`` in both
#: images).
#: The Blender half of the scene rule (GPL-3.0-or-later, from render-box-blender), beside ``scene_rule.py``. It may
#: be absent: ``render setup --only blender`` places it, and until then the Blender rows are unavailable.
BLENDER_SCENE = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_scene.py")
OUTPUT_PREFIX = "out/"
BLENDER_OUTPUT = "out/frame_####"
#: ``blender.render``'s object log (``trace: true``), run after the scene rule and before the render.
BLENDER_TRACE = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_trace.py")
#: ``blender.render``'s depth and object-id passes (``passes: true``), run after the scene rule and before the render.
BLENDER_PASSES = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_passes.py")
#: ``blender.render``'s splat sets (``params.splats``), imported before the call's script.
BLENDER_SPLATS = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_splats.py")
#: ``blender.render``'s molecules (``params.molecules``), imported and checked before the call's script.
BLENDER_MOLECULES = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_molecules.py")
#: The image's Blender extensions a call names (``params.extensions``), enabled before the call's script.
BLENDER_EXTENSIONS = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_extensions.py")
#: ``blender.render``'s liquid (``params.liquid``), baked and checked after the scene rule, before the frames.
BLENDER_LIQUID = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_liquid.py")
#: ``blender.render``'s smoke and fire (``params.smoke``), baked and checked as the liquid is, after it.
BLENDER_SMOKE = os.path.join(os.path.dirname(os.path.abspath(scene_rule.__file__)), "blender_smoke.py")

#: Options and whether each takes a value. A stream specifier (``-c:v``, ``-b:a:0``) keeps its base name's rule.
OPTIONS: dict[str, int] = {
    **dict.fromkeys(("y", "hide_banner", "nostdin", "nostats", "stats", "an", "vn", "sn", "dn", "shortest",
                     "accurate_seek", "noaccurate_seek", "copyts", "start_at_zero"), 0),
    **dict.fromkeys((
        "loglevel", "v", "threads", "filter_threads", "filter_complex_threads",
        "i", "f", "ss", "sseof", "t", "to", "itsoffset", "stream_loop", "loop", "framerate", "start_number",
        "r", "s", "pix_fmt", "aspect", "frames", "vframes", "aframes", "fps_mode", "vsync",
        "c", "codec", "vcodec", "acodec", "scodec",
        "b", "maxrate", "minrate", "bufsize", "crf", "cq", "qp", "q", "qscale", "rc", "preset", "tune", "profile",
        "level", "g", "bf", "refs", "rc-lookahead", "spatial-aq", "temporal-aq", "aq-strength", "b_ref_mode",
        "multipass", "tier", "svtav1-params", "compression_level", "lossless", "quality",
        "ac", "ar", "sample_fmt", "ch_layout", "channel_layout",
        "vf", "af", "filter", "filter_complex", "lavfi",
        "map", "map_metadata", "map_chapters", "metadata", "disposition", "tag", "movflags", "fflags", "flags",
        "avoid_negative_ts", "max_muxing_queue_size", "update", "strict",
        "color_primaries", "color_trc", "colorspace", "color_range",
        "hwaccel", "hwaccel_output_format", "hwaccel_device", "init_hw_device", "filter_hw_device", "gpu"), 1),
}
CODEC_OPTIONS = frozenset({"c", "codec", "vcodec", "acodec", "scodec"})
FILTER_OPTIONS = frozenset({"vf", "af", "filter", "filter_complex", "lavfi"})

#: The encoders and decoders of the GPU image's LGPL build that a call may name.
CODECS = frozenset({
    "copy", "h264_nvenc", "hevc_nvenc", "libopenh264", "libsvtav1", "libopus", "aac", "libwebp", "png", "mjpeg",
    "pcm_s16le", "pcm_s24le", "flac", "mov_text", "srt", "ass", "webvtt", "gif",
    "h264_cuvid", "hevc_cuvid", "libdav1d", "h264", "hevc", "av1"})
#: GPL or nonfree codecs, refused by name (the build has none of them).
GPL_CODECS = frozenset({"libx264", "libx264rgb", "libx265", "libxvid", "libfdk_aac", "libxavs", "libxavs2",
                        "libdavs2", "libvidstab"})
FORMATS = frozenset({"mp4", "mov", "matroska", "webm", "image2", "wav", "flac", "ogg", "opus", "mpegts", "adts",
                     "srt", "ass", "webvtt", "gif", "apng", "mp3", "ipod", "null", "lavfi"})
HWACCELS = frozenset({"cuda", "nvdec", "auto", "none"})
#: Output names FFmpeg gives to muxers outside ``FORMATS`` (HLS, DASH, Smooth Streaming, HDS, concat lists).
PLAYLIST_SUFFIXES = (".m3u8", ".m3u", ".mpd", ".ism", ".f4m", ".ffconcat")

#: Filters (and lavfi sources) that are LGPL and touch no file or network beyond the ones checked below.
FILTERS = frozenset({
    "scale", "scale_cuda", "scale2ref", "hwupload", "hwupload_cuda", "hwdownload", "format", "fps", "setpts",
    "asetpts", "settb", "trim", "atrim", "crop", "pad", "tpad", "overlay", "overlay_cuda", "concat", "split",
    "asplit", "volume", "loudnorm", "ebur128", "aresample", "aformat", "amix", "amerge", "pan", "anull", "null",
    "setsar", "setdar", "transpose", "hflip", "vflip", "rotate", "colorspace", "zscale", "gblur", "drawtext",
    "subtitles", "ass", "fade", "afade", "xfade", "acrossfade", "adelay", "apad", "atempo", "chromakey", "colorkey",
    "alphamerge", "alphaextract", "colorchannelmixer", "hue", "tile", "thumbnail", "select", "aselect", "framestep",
    "reverse", "areverse", "loop", "aloop", "yadif", "yadif_cuda", "bwdif", "palettegen", "paletteuse",
    "silencedetect", "showinfo",
    # layout: a split screen or a grid of clips (libavfilter vf_stack.c, LGPL)
    "vstack", "hstack", "xstack",
    # grading: a .cube or .3dl LUT the call stages as an input (libavfilter vf_lut3d.c, LGPL)
    "lut3d", "lut1d",
    # mixing: shaping, dynamics, convolution reverb (afir's impulse response is a second -i), repair
    "highpass", "lowpass", "equalizer", "acompressor", "sidechaincompress", "alimiter", "afir", "aecho", "adeclick",
    "afftdn", "agate",
    "color", "testsrc", "testsrc2", "smptebars", "smptehdbars", "rgbtestsrc", "nullsrc", "anullsrc", "sine"})
#: FFmpeg's GPL-only filters (``--enable-gpl``), refused by name.
GPL_FILTERS = frozenset({
    "blackframe", "boxblur", "colormatrix", "cover_rect", "cropdetect", "delogo", "eq", "find_rect", "fspp", "histeq",
    "hqdn3d", "interlace", "kerndeint", "mcdeint", "mpdecimate", "nnedi", "owdenoise", "perspective", "phase", "pp",
    "pp7", "pullup", "repeatfields", "sab", "smartblur", "spp", "stereo3d", "super2xsai", "tinterlace", "uspp",
    "vaguedenoiser", "vidstabdetect", "vidstabtransform", "frei0r", "frei0r_src", "lensfun", "rubberband"})
#: Filters that read arbitrary files, take commands or reach a network, refused whatever their licence.
IO_FILTERS = frozenset({"movie", "amovie", "sendcmd", "asendcmd", "zmq", "azmq", "ladspa", "lv2", "metadata",
                        "ametadata", "signature", "dnn_processing", "sr", "derain"})
#: Filter options whose value is a file the filter reads: it must be one of the call's inputs.
FILE_OPTIONS = frozenset({"filename", "fontfile", "textfile", "file"})
#: ``subtitles`` and ``ass`` take their file as the first positional value too, and as ``f`` (which on the audio
#: filters, ``highpass=f=80``, is a frequency); ``lut3d`` and ``lut1d`` take their LUT file first.
POSITIONAL_FILE_FILTERS = frozenset({"subtitles", "ass", "lut3d", "lut1d"})

_SEQUENCE_RE = re.compile(r"%0?\d*d")
_FILTER_NAME_RE = re.compile(r"[A-Za-z0-9_]+")
_LABEL_RE = re.compile(r"^(\[[^\]]*\])*|(\[[^\]]*\])*$")


def _refuse(message: str, code: str = "OP_NOT_ALLOWED") -> RenderRefusal:
    return RenderRefusal(code, message, 403)


def _input_paths(call: WorkerCall) -> set[str]:
    return {i["name"] for i in call.inputs}


# -- the filter graph --------------------------------------------------------------------------------------

def _split(text: str, separators: str) -> list[str]:
    """Split at top-level separators, keeping quoted ('…') and escaped (\\x) characters and [labels] whole."""
    parts, current, quoted, bracket, escaped = [], [], False, 0, False
    for ch in text:
        if escaped:
            current.append(ch)
            escaped = False
        elif ch == "\\":
            current.append(ch)
            escaped = True
        elif ch == "'":
            current.append(ch)
            quoted = not quoted
        elif not quoted and ch == "[":
            bracket += 1
            current.append(ch)
        elif not quoted and ch == "]":
            bracket = max(0, bracket - 1)
            current.append(ch)
        elif not quoted and not bracket and ch in separators:
            parts.append("".join(current))
            current = []
        else:
            current.append(ch)
    if quoted:
        raise _refuse("a filter graph has an unclosed quote")
    parts.append("".join(current))
    return parts


def _unquote(value: str) -> str:
    out, quoted, escaped = [], False, False
    for ch in value:
        if escaped:
            out.append(ch)
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == "'":
            quoted = not quoted
        else:
            out.append(ch)
    return "".join(out).strip()


def _check_value(filter_name: str, value: str) -> None:
    plain = _unquote(value)
    if plain.startswith("/") or "://" in plain or ".." in plain.split("/"):
        raise _refuse(f"filter {filter_name} names {plain[:80]!r}: no absolute path, parent folder or URL")


def _check_filter(text: str, inputs: set[str]) -> None:
    body = _LABEL_RE.sub("", text.strip()).strip()
    if not body:
        return
    head, _, args = body.partition("=")
    name = head.split("@", 1)[0].strip()
    if not _FILTER_NAME_RE.fullmatch(name):
        raise _refuse(f"{head[:60]!r} is not a filter name")
    if name in GPL_FILTERS:
        raise _refuse(f"filter {name} is GPL-only, and this op's ffmpeg is the LGPL build")
    if name in IO_FILTERS:
        raise _refuse(f"filter {name} reads files, takes commands or reaches a network")
    if name not in FILTERS:
        raise _refuse(f"filter {name} is not on the allowlist")
    for k, option in enumerate(_split(args, ":") if args else []):
        key, has_key, value = option.partition("=")
        if not has_key:
            key, value = "", option
        key = _unquote(key)
        _check_value(name, value)
        positional = name in POSITIONAL_FILE_FILTERS and (key == "f" or (not key and k == 0))
        names_file = key in FILE_OPTIONS or positional
        if names_file and _unquote(value) not in inputs:
            raise _refuse(f"filter {name} reads {_unquote(value)[:80]!r}, which is not one of the call's inputs")


def check_graph(graph: str, inputs: Iterable[str]) -> None:
    """Every filter of a filter graph (chains split by ``;``, filters by ``,``) is on the allowlist."""
    held = set(inputs)
    for chain in _split(graph, ";"):
        for item in _split(chain, ","):
            _check_filter(item, held)


_LEADING_LABELS_RE = re.compile(r"^\s*(?:\[[^\]]*\]\s*)*")
_TRAILING_LABELS_RE = re.compile(r"(?:\s*\[[^\]]*\])*\s*$")


def _names_font(args: str) -> bool:
    """A ``drawtext``'s options name a font file: a ``fontfile`` key, or a first value with no key (drawtext's first
    option is ``fontfile``)."""
    options = _split(args, ":") if args.strip() else []
    if options and "=" not in options[0] and options[0].strip():
        return True
    return any(_unquote(option.partition("=")[0]) == "fontfile" for option in options if "=" in option)


def with_default_font(graph: str, font: str) -> str:
    """``graph`` with ``fontfile=<font>`` after the options of every ``drawtext`` that names no font file; every other
    byte as sent (the parts ``_split`` returns join back to the text it split)."""
    chains = []
    for chain in _split(graph, ";"):
        items = []
        for item in _split(chain, ","):
            lead = _LEADING_LABELS_RE.match(item).end()
            trail = max(lead, _TRAILING_LABELS_RE.search(item, lead).start())
            body = item[lead:trail]
            head, eq, args = body.partition("=")
            if head.split("@", 1)[0].strip() == "drawtext" and not _names_font(args):
                joint = "=" if not eq else (":" if args.strip() and not args.rstrip().endswith(":") else "")
                body = f"{body}{joint}fontfile={font}"
            items.append(item[:lead] + body + item[trail:])
        chains.append(",".join(items))
    return ";".join(chains)


# -- ffmpeg.nvenc and ffmpeg.run --------------------------------------------------------------------------------------------

def _sequence_matches(pattern: str, inputs: set[str]) -> bool:
    regex = re.compile("".join(r"\d+" if _SEQUENCE_RE.fullmatch(p) else re.escape(p)
                               for p in re.split(r"(%0?\d*d)", pattern)))
    return any(regex.fullmatch(path) for path in inputs)


def _check_input(token: str, inputs: set[str]) -> None:
    if token in inputs:
        return
    if _SEQUENCE_RE.search(token) and valid_path(_SEQUENCE_RE.sub("0", token)) and _sequence_matches(token, inputs):
        return
    raise _refuse(f"input {token[:120]!r} is not one of the call's inputs")


def _check_output(token: str) -> None:
    plain = _SEQUENCE_RE.sub("0", token)
    if not (valid_path(plain) and plain.startswith(OUTPUT_PREFIX) and plain != OUTPUT_PREFIX):
        raise _refuse(f"output {token[:120]!r} is not a file under {OUTPUT_PREFIX}")


def _check_codec(value: str) -> None:
    if value in GPL_CODECS:
        raise _refuse(f"codec {value} is GPL or nonfree, and this op's ffmpeg is the LGPL build: use libsvtav1, or "
                      "media.transcode, whose row names the codecs this image has")
    if value not in CODECS:
        raise _refuse(f"codec {value[:60]!r} is not on the allowlist")


def ffmpeg_command(call: WorkerCall) -> list[str]:
    """The ffmpeg argv (``ffmpeg.nvenc``, and ``ffmpeg.run`` after ``ops_cpu``'s GPU refusals): the caller's ``params.args``
    after the allowlist, behind ``-nostdin -hide_banner -y``, with ``-protocol_whitelist file,pipe`` before every file
    input."""
    args = call.params.get("args")
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise _refuse("params.args is ffmpeg's argument list")
    inputs = _input_paths(call)
    pending_format: str | None = None
    seen_input = seen_output = False
    file_inputs: list[int] = []
    graphs: list[int] = []
    k = 0
    while k < len(args):
        token = args[k]
        if not token.startswith("-") or token == "-":
            if token == "-":
                raise _refuse("ffmpeg.run writes files under out/, never to a pipe")
            _check_output(token)
            if token in inputs:
                # -y truncates the output in place, and an input is the store's read-only file (call_inputs)
                raise _refuse(f"output {token[:120]!r} is one of the call's inputs; write a new file under {OUTPUT_PREFIX}")
            if pending_format is None and token.lower().endswith(PLAYLIST_SUFFIXES):
                # FFmpeg picks the muxer from the name when no -f does: these name the playlist muxers FORMATS leaves out
                raise _refuse(f"output {token[:120]!r} would be written by a playlist muxer; name a format with -f")
            seen_output, pending_format = True, None
            k += 1
            continue
        base = token[1:].split(":", 1)[0]
        if base not in OPTIONS:
            raise _refuse(f"ffmpeg option {token[:60]} is not on the allowlist")
        if OPTIONS[base] == 0:
            k += 1
            continue
        if k + 1 >= len(args):
            raise _refuse(f"ffmpeg option {token} needs a value")
        value = args[k + 1]
        if base == "i":
            if pending_format == "lavfi":
                check_graph(value, inputs)
                graphs.append(k + 1)
            else:
                _check_input(value, inputs)
                file_inputs.append(k)
            seen_input, pending_format = True, None
        elif base == "f":
            if value not in FORMATS:
                raise _refuse(f"format {value[:60]!r} is not on the allowlist")
            pending_format = value
        elif base in CODEC_OPTIONS:
            _check_codec(value)
        elif base in FILTER_OPTIONS:
            check_graph(value, inputs)
            graphs.append(k + 1)
        elif base == "hwaccel" and value not in HWACCELS:
            raise _refuse(f"hwaccel {value[:40]!r} is not on the allowlist")
        elif "/" in value and base not in ("metadata", "b", "maxrate", "minrate", "bufsize"):
            # each piece of a key=value:key=value list is a value of its own (-svtav1-params fgs-table=/x)
            pieces = re.split(r"[:=,]", value)
            if "://" in value or any(p.startswith("/") or ".." in p.split("/") for p in pieces):
                raise _refuse(f"{token} {value[:80]!r}: no absolute path, parent folder or URL")
        k += 2
    if not seen_input:
        raise _refuse("ffmpeg.run reads at least one input (-i)")
    if not seen_output:
        raise _refuse(f"ffmpeg.run writes at least one file under {OUTPUT_PREFIX}")
    # FFmpeg probes an input's bytes when no -f names its format: an "mp4" that is a playlist would open the network
    # reads it lists. Every file input may open only files and pipes (P1); a lavfi graph opens no protocol.
    argv = list(args)
    font = carried(call)["tools"].get("caption-font")
    if font:   # the LGPL build has no fontconfig: a drawtext with no font file of its own would have no face
        for k in graphs:
            argv[k] = with_default_font(argv[k], font)
    for k in reversed(file_inputs):
        argv[k:k] = PROTOCOL_WHITELIST
    return [tool(call, "ffmpeg.lgpl"), "-nostdin", "-hide_banner", "-y", *argv]


# -- blender.render.gpu (and the argv the CPU blender.render shares) -------------------------------------------

#: Blender's exit code when the scene script raises or refuses (``--python-exit-code``); 0 would let a CPU render go on.
PYTHON_EXIT_CODE = scene_rule.EXIT_CODE
OPTIX_UNAVAILABLE = scene_rule.OPTIX_UNAVAILABLE
#: The params of ``blender.render.gpu`` that are the scene patch (everything but the file itself).
PATCH_PARAMS = scene_rule.PATCH_KEYS


def blender_patch(params: dict, *, compute: str) -> dict:
    """The call's scene patch, checked by the one rule sessions use too; ``OP_NOT_ALLOWED`` names what it refuses."""
    try:
        return scene_rule.validate_patch({k: v for k, v in params.items() if k in PATCH_PARAMS}, compute=compute)
    except scene_rule.PatchError as error:
        raise _refuse(str(error)) from None


def blender_argv(blender: str, blend: str | None, patch: dict, compute: str, script: str | None = None,
                 trace: bool = False, splats: list[str] | None = None, molecules: list[str] | None = None,
                 molnodes: str | None = None, liquid: bool = False, passes: bool = False,
                 extensions: list[str] | None = None, smoke: bool = False) -> list[str]:
    """The one-shot Blender argv for a checked patch: the patched frame range, one image a frame under ``out/``. With no
    blend Blender starts on its empty startup scene; a script runs before the scene rule, so it never changes the
    device, the engine or the samples the patch sets. With ``splats`` the splat files are imported
    (``blender_splats.py``) before the script, so the script finds them by name; with ``molecules`` the structure files
    are imported through Molecular Nodes at ``molnodes`` and checked (``blender_molecules.py``), after the splats and
    before the script. With ``liquid`` every Mantaflow liquid domain is baked and checked (``blender_liquid.py``) after
    the scene rule, which sets the frame range the bake runs to; with ``smoke`` every Mantaflow gas domain likewise
    (``blender_smoke.py``), after the liquid. With ``trace`` the object log
    (``blender_trace.py``) is written to ``out/trace.json`` after the scene rule, before the frames render; with
    ``passes`` (``blender_passes.py``, after the trace) each frame's depth and object ids are written beside it and the
    cameras to ``out/passes.json``. With ``extensions`` the image's Blender extensions of those ids are enabled
    (``blender_extensions.py``) after the splats and molecules and before the script, which calls their operators."""
    return [blender, "-b", "--factory-startup", "--disable-autoexec", "-noaudio", *([blend] if blend else []),
            "--python-exit-code", str(PYTHON_EXIT_CODE), *(["--python", BLENDER_SPLATS] if splats else []),
            *(["--python", BLENDER_MOLECULES] if molecules else []),
            *(["--python", BLENDER_EXTENSIONS] if extensions else []), *(["--python", script] if script else []),
            "-o", BLENDER_OUTPUT, "--python", BLENDER_SCENE, *(["--python", BLENDER_LIQUID] if liquid else []),
            *(["--python", BLENDER_SMOKE] if smoke else []),
            *(["--python", BLENDER_TRACE] if trace else []), *(["--python", BLENDER_PASSES] if passes else []), "-a",
            "--", "--compute", compute, "--patch", json.dumps(patch, sort_keys=True, separators=(",", ":")),
            *(["--splats", json.dumps(splats)] if splats else []),
            *(["--molecules", json.dumps(molecules), "--molnodes", str(molnodes)] if molecules else []),
            *(["--extensions", json.dumps(extensions)] if extensions else [])]


def blender_command(call: WorkerCall) -> list[str]:
    """``blender.render.gpu``: the call's blend file and scene patch on the GPU node's device rule."""
    p = call.params
    blend = p.get("blend")
    if not isinstance(blend, str) or blend not in _input_paths(call) or blend.startswith("-"):
        raise _refuse("params.blend is one of the call's inputs")
    if "frame_start" not in p or "frame_end" not in p:
        raise _refuse("params.frame_start and params.frame_end are required: the frame count is known before a node "
                      "is bought")
    patch = blender_patch(p, compute="gpu")
    frames, room = patch["frame_end"] - patch["frame_start"] + 1, len(call.slots) - 1
    if frames > room:
        raise _refuse(f"{frames} frames do not fit the call's {room} output slots", "OUTPUT_SLOTS_EXCEEDED")
    return blender_argv(tool(call, "blender"), blend, patch, "gpu")
