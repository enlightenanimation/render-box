"""The in-image runner of the CPU tool ops: ``tool_run.py <verb> <spec>``, one verb per op, outputs under ``out/``.

The builders in ``ops_tools.py`` and ``ops_media.py`` start it as ``<python> -I tool_run.py <verb> <spec>`` with ``cwd``
= ``/work/scratch``, where the call's inputs sit at their names and ``out/`` exists. ``spec`` is one JSON object,
``{params, inputs, room}``; ``room`` is how many output files the call may write. The interpreter is the one whose
packages the verb needs (``ops_tools`` names them); this file imports only the standard library at the top and each
verb imports its own packages, so the contract test can load it anywhere. Nothing here reaches a network: the worker's
egress is closed and the ML verbs run with the Hugging Face libraries offline.

Verbs: ``capture`` (a HyperFrames page, or one part of a split one), ``capture_join`` (a split capture's parts
joined), ``snapshot`` (a HyperFrames page), ``pdf`` (a page printed by Chrome), ``glsl``, ``lottie`` (a page
this file writes around a shader or a Lottie file), ``manim``, ``probe`` (ffprobe), ``join`` (FFmpeg),
``transcribe`` (whisper.cpp), ``convert`` (libvips), ``trace`` (vtracer), ``cutout`` (Pillow),
``frames`` (FFmpeg), ``evidence`` (FFmpeg and ``media_measure.py``), ``verify`` (ffprobe, FFmpeg and ``media_verify.py``), ``concat`` (FFmpeg), ``rembg``, ``detect`` (Grounding DINO), ``segment`` (SAM 2.1 on an image), ``video_segment``
(SAM 2.1 through a video), ``face_replace`` (MediaPipe and ``face_replace.py``), ``voice_convert`` (OpenVoice V2's
converter and ``voice_convert.py``), ``clean`` (DeepFilterNet or FFmpeg and ``dialogue_clean.py``) and the four
``measure_*`` verbs (``measure.py``: replay, motion, cuts, layout). A verb that cannot finish prints ``TOOL_FAILED <reason>`` on stderr and exits 1, so the call
fails ``OP_FAILED`` with the reason in its log; a tool's own non-zero exit is passed on.

What the image carries (``carries``: GSAP and its FFmpeg's encoders, read from ``IMAGE.json`` under ``RENDER_ROOT``,
``protocol.image_carries`` copied here) decides two things, and only on an image that lacks them: the timeline of the
pages this file writes (``glsl``, ``lottie``: a paused GSAP timeline where the image carries GSAP, else the plain
timeline ``PLAIN_TIMELINE_JS``, which only seeks, pauses and steps by frame), and the default video (H.264 in MP4
with libx264, else VP9 with Opus in WebM; ``default_video``). A call's page that calls gsap.* on an image without
GSAP (it loads the image's ``gsap.min.js``, or reads ``window.gsap`` that nothing defined: ``GSAP_TRAP_JS``, read
back from HyperFrames' output), or an explicit H.264 on an image with neither libx264 nor the host operator's OpenH264,
is refused ``NOT_IN_IMAGE``
(``ToolRefusal``): never drawn on another clock or swapped for another codec. Which timeline and which video ran go in
``NOTES``, which a one-shot run writes to ``op/notes.json`` (``RENDER_OP_RUN``) for the worker's result.

``tool_run.py serve <verb>`` is a model session's resident process (``session_server.py``, design v4 addendum
section 3): it loads the verb's models once (``PRELOAD``), answers ``{"hello": true, "verb", "load_s", "models"}``,
then runs one request per stdin line, ``{seq, verb, spec, cwd}``, in ``cwd`` on the models it holds, answering
``{seq, exit_code, error}`` (and ``notes``, how the verb ran, when it says) on its stdout; whatever a verb prints goes to stderr, the call's log. ``{"quit": true}`` or
the end of stdin ends it. A one-shot call and a session call run the same verb code: ``loaded`` keeps each model for
the life of the process, which is one call in a one-shot worker and every call of a session. ``serve transcribe``
(``audio.transcribe``'s session and warm state) holds one ``whisper-server`` on the loopback instead of loading a model
in Python; each call's answer is written as whisper-cli's own files, or whisper-cli runs (``verb_transcribe``).
"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import traceback
import zlib
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

OUT = Path("out")
#: ``protocol.IMAGE_TOOLS``, copied (this file runs isolated): where the recipe lays each tool out.
IMAGE_TOOLS = {
    "python": "/usr/local/bin/python3", "python.gfx": "/opt/tools/gfx/bin/python",
    "python.manim": "/opt/tools/manim/bin/python", "python.ml": "/opt/tools/ml/bin/python",
    "python.cad": "/opt/tools/cad/bin/python", "python.chem": "/opt/tools/chem/bin/python",
    "python.filmlut": "/opt/tools/filmlut/bin/python",
    "gmsh": "/opt/tools/gmsh/bin/gmsh", "ccx": "/usr/bin/ccx", "pynite": "/opt/tools/gfx/bin/python",
    "python.matchering": "/opt/tools/matchering/bin/python", "marp": "/opt/tools/marp/node_modules/.bin/marp",
    "vhs": "/opt/tools/bin/vhs", "ttyd": "/usr/bin/ttyd",
    "tony-lut": "/opt/tools/luts/tony_mc_mapface.dds", "mypaint-strokes": "/opt/tools/bin/mypaint-strokes",
    "ffmpeg": "/usr/bin/ffmpeg", "ffprobe": "/usr/bin/ffprobe", "ffmpeg.lgpl": "/opt/render/bin/ffmpeg",
    "blender": "/opt/render/blender/blender", "node": "/opt/tools/node/bin/node", "bash": "/bin/bash",
    "mmdc": "/opt/tools/mermaid/node_modules/.bin/mmdc", "mmdc.config": "/opt/tools/mermaid/puppeteer.json",
    "dot": "/usr/bin/dot", "d2": "/opt/tools/bin/d2", "typst": "/opt/tools/bin/typst", "resvg": "/opt/tools/bin/resvg",
    "rsvg-convert": "/usr/bin/rsvg-convert", "fonts": "/opt/tools/fonts",
    "gifsicle": "/usr/bin/gifsicle",
    "vips": "/usr/bin/vips", "vipsthumbnail": "/usr/bin/vipsthumbnail", "glslang": "/usr/bin/glslangValidator",
    "whisper": "/opt/tools/bin/whisper-cli", "whisper-server": "/opt/tools/bin/whisper-server",
    "hyperframes": "/opt/tools/hf/node_modules/hyperframes", "vendor": "/opt/tools/vendor", "models": "/opt/tools/models",
    "caption-font": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "python.vision": "/opt/tools/venv/bin/python", "face-landmarker": "/opt/tools/models/face_landmarker.task",
    "deep-filter": "/opt/tools/bin/deep-filter", "openvoice": "/opt/tools/models/openvoice-v2-converter",
    "mpfb": "/opt/tools/mpfb", "molnodes": "/opt/tools/molnodes",
    "fluidsynth": "/usr/bin/fluidsynth", "soundfont.gm": "/usr/share/sounds/sf3/MuseScore_General_Full.sf3",
    "sfizz_render": "/opt/tools/bin/sfizz_render", "pd": "/usr/bin/puredata", "instruments": "/opt/tools/instruments",
    "motion": "/opt/tools/motion", "inkjs": "/opt/tools/inkjs", "godot": "/opt/tools/bin/godot",
    "alicevision": "/opt/tools/alicevision",
    "surgepy": "/opt/tools/surge", "hrtf": "/opt/tools/hrtf",
    "xprite": "/opt/tools/xprite/node_modules/@xprite/pixelate",
    "style-dictionary": "/opt/tools/style-dictionary/node_modules/style-dictionary/bin/style-dictionary.js",
    "msdfgen": "/opt/tools/bin/msdfgen",
}


#: ``protocol.ML_TOOLS``, copied: what the hosted image's ML set adds.
HOSTED_IMAGE = "render-cpu-film"
ML_TOOLS = {"python.mlg": "/opt/tools/mlg/bin/python", "seedvr2": "/opt/tools/seedvr2", "da3": "/opt/tools/da3",
            "liveportrait": "/opt/tools/liveportrait", "mocap": "/opt/tools/mocap", "latentsync": "/opt/tools/latentsync",
            "python.gpusim": "/opt/tools/gpusim/bin/python-gpu", "python.openmm": "/opt/tools/openmm/bin/python-gpu",
            "python.mace": "/opt/tools/mace/bin/python-gpu", "brush": "/opt/tools/brush/brush_app"}


def record_tools(report: Any) -> dict[str, str]:
    """``protocol.record_tools``, copied: a native record's ``tools`` paths, else ``IMAGE_TOOLS`` (with ``ML_TOOLS`` for
    the hosted image's record)."""
    tools = report.get("tools") if isinstance(report, Mapping) else None
    if not isinstance(tools, Mapping):
        hosted = isinstance(report, Mapping) and report.get("name") == HOSTED_IMAGE
        return {**IMAGE_TOOLS, **(ML_TOOLS if hosted else {})}
    return {str(key): str(path) for entry in tools.values() if isinstance(entry, Mapping)
            for key, path in (entry.get("paths") or {}).items() if path}


def _record() -> Any:
    """``<RENDER_ROOT>/opt/render/IMAGE.json``, or None (a verb called directly runs as the hosted image)."""
    try:
        return json.loads((Path(os.environ.get("RENDER_ROOT") or "/") / "opt" / "render" / "IMAGE.json").read_text())
    except (OSError, ValueError):
        return None


#: Each tool's path where this op runs, by its record name; a tool the host lacks is None (its ops are unavailable).
TOOLS = record_tools(_record())


def _folder(name: str) -> Path | None:
    return Path(TOOLS[name]) if TOOLS.get(name) else None


VENDOR = _folder("vendor")
#: The vendored browser libraries a page may load from ``vendor/`` (no worker reaches a CDN).
VENDOR_LIBS = ("gsap.min.js", "three.min.js", "babylon.js", "p5.min.js", "p5.brush.js", "d3.min.js", "lottie.min.js", "pixi.min.js",
               "pixi.min.mjs", "tactile.js", "svg2roughjs.umd.min.js", "turf.min.js", "model-viewer.min.js", "kaplay.js", "infographic.min.js", "opentype.min.js", "rough.js",
               "JsBarcode.all.min.js")
#: The vendored libraries that are folders of ES modules (the DragonBones player for Pixi imports "pixi.js").
VENDOR_DIRS = ("dragonbones", "spark", "vizzu", "maplibre", "quarks", "pathtracer", "meshline")
#: The ML weights; None on a host without the ML tools, whose ML ops are unavailable (``toolchain.unavailable``).
MODELS = _folder("models")
REMBG_HOME = None if MODELS is None else MODELS / "rembg"
SAM_DIR = None if MODELS is None else MODELS / "sam2.1-hiera-small"
DINO_DIR = None if MODELS is None else MODELS / "grounding-dino-tiny"
FFMPEG = TOOLS.get("ffmpeg")
FFPROBE = TOOLS.get("ffprobe")
VIPS = TOOLS.get("vips")
VIPSTHUMBNAIL = TOOLS.get("vipsthumbnail")
GLSLANG = TOOLS.get("glslang")
WHISPER = TOOLS.get("whisper")
#: ``call_inputs.PROTOCOL_WHITELIST``, copied because this file runs isolated (``-I``): local files and pipes only.
PROTOCOL_WHITELIST = ("-protocol_whitelist", "file,pipe")
#: The working size of a segmented video's frames: the long side, in pixels (SAM 2.1 itself reads 1024).
VIDEO_SEGMENT_SIDE = 1280


class ToolFailure(Exception):
    pass


class ToolRefusal(ToolFailure):
    """A call the image cannot make, refused by name (``NOT_IN_IMAGE``): the worker answers it with that code."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(reason)
        self.code = code


def fail(reason: str) -> None:
    raise ToolFailure(reason)


def refuse_in_image(reason: str) -> None:
    raise ToolRefusal("NOT_IN_IMAGE", reason)


def blender_here() -> bool:
    """Whether this engine's Blender can start: the image names its path, and the program is there. The open image
    names the path before the person has fetched Blender, and a call made then is refused by name, not crashed."""
    path = TOOLS.get("blender")
    return bool(path) and os.access(path, os.X_OK) and Path(path).is_file()


# -- what the image carries (``protocol.image_carries``, copied: this file runs isolated) ------------------------

#: ``protocol.RENDER_CPU_ENCODERS``, ``OPENH264_LIBRARY``, ``OPENH264_MD5S``, ``VIDEO_ENCODERS``, ``HOSTED_CARRIES``
#: and ``GSAP_MISSING``, copied; ``test_render_open_flavour`` checks each copy against protocol's.
RENDER_CPU_ENCODERS = ("aac", "dxv", "gif", "hap", "libmp3lame", "libopus", "libsvtav1", "libvorbis", "libvpx-vp9",
                       "libx264", "libx265", "prores_ks")
OPENH264_LIBRARY = "data/.engine/codecs/libopenh264.so.8"
OPENH264_IN_DATA = OPENH264_LIBRARY.removeprefix("data/")
OPENH264_MD5S = ("1859c0aaf825429cbf36f1f496c5e08c", "9394e36085a540e34fc6e5d16929f151")
VIDEO_ENCODERS = {"h264": "libx264", "hevc": "libx265", "vp9": "libvpx-vp9", "av1": "libsvtav1",
                  "prores": "prores_ks", "gif": "gif", "hap": "hap", "hap_alpha": "hap", "hap_q": "hap", "dxv": "dxv"}
HOSTED_CARRIES = {"gsap": True, "encoders": sorted(RENDER_CPU_ENCODERS), "openh264": False, "tools": {**IMAGE_TOOLS, **ML_TOOLS}}
GSAP_MISSING = ("this scene uses GSAP, which this image does not carry; add it yourself or use the plain timeline")
#: ``protocol.missing_encoder_message("h264", ...)``, copied.
H264_MISSING = ("this image carries no H.264 encoder (no libx264, and OpenH264 is not turned on): ask for video vp9 "
                "or av1 (webm), or turn on Cisco's OpenH264 by running enable-openh264 where the engine runs")


def image_carries(report: Any, root: Any = None, data: Any = None) -> dict[str, Any]:
    """``protocol.image_carries``, copied: ``{gsap, encoders, openh264, tools}`` from an image's own record."""
    report = report if isinstance(report, Mapping) else {}
    binaries = {b.get("name") for b in report.get("binaries") or () if isinstance(b, Mapping)}
    explicit = report.get("carries")
    listed = (report.get("versions") or {}).get("ffmpeg_encoders") if isinstance(report.get("versions"), Mapping) else None
    if isinstance(explicit, Mapping):
        gsap, encoders = explicit.get("gsap") is True, explicit.get("encoders") or ()
    elif isinstance(listed, list):
        gsap, encoders = "gsap" in binaries, listed
    elif "ffmpeg-apt" in binaries:
        gsap, encoders = "gsap" in binaries, RENDER_CPU_ENCODERS
    else:
        gsap, encoders = False, ()
    return {"gsap": gsap, "encoders": sorted({str(e) for e in encoders}), "openh264": openh264_enabled(root, data),
            "tools": record_tools(report)}


def openh264_enabled(root: Any, data: Any = None) -> bool:
    """``protocol.openh264_enabled``, copied: Cisco's library with Cisco's checksum, in the data folder ``data`` when
    given, else under ``root``."""
    if data is not None:
        library = Path(data) / OPENH264_IN_DATA
    elif root is not None:
        library = Path(root) / OPENH264_LIBRARY
    else:
        return False
    try:
        bytes_ = library.read_bytes()
    except OSError:
        return False
    return hashlib.md5(bytes_, usedforsecurity=False).hexdigest() in OPENH264_MD5S


def carries() -> dict[str, Any]:
    """What this image carries, from ``<RENDER_ROOT>/opt/render/IMAGE.json``. A runner with no readable record (a verb
    called directly, as the contract tests call them) runs as the hosted image, ``render-cpu-film``: the worker never
    starts an op on an image without one (``render_worker.op_environment``)."""
    root = Path(os.environ.get("RENDER_ROOT") or "/")
    try:
        report = json.loads((root / "opt" / "render" / "IMAGE.json").read_text())
    except (OSError, ValueError):
        return dict(HOSTED_CARRIES)
    return image_carries(report, root, os.environ.get("RENDER_DATA"))


def has_x264(c: Mapping[str, Any]) -> bool:
    return "libx264" in c.get("encoders", ())


def default_video(c: Mapping[str, Any]) -> str:
    """``protocol.default_video_codec``: H.264 with libx264, else VP9."""
    return "h264" if has_x264(c) else "vp9"


def video_ext(c: Mapping[str, Any]) -> str:
    """The extension of a video this file encodes at the image's default: ``mp4`` for H.264, ``webm`` for VP9."""
    return "mp4" if has_x264(c) else "webm"


def encoder_for(codec: str, c: Mapping[str, Any]) -> str:
    """``protocol.video_encoder``, refused by name (``NOT_IN_IMAGE``) when the image carries none."""
    if codec == "h264" and not has_x264(c):
        if c.get("openh264"):
            return "libopenh264"
        refuse_in_image(H264_MISSING)
    wanted = VIDEO_ENCODERS.get(codec)
    if wanted not in c.get("encoders", ()):
        refuse_in_image(f"this image carries no {wanted} encoder for video {codec}")
    return wanted


def timeline() -> str:
    """The timeline the pages this file writes run on: ``gsap`` where the image carries GSAP, else ``plain``."""
    chosen = "gsap" if carries().get("gsap") else "plain"
    NOTES["timeline"] = chosen
    return chosen


def guard(argv: list[str]) -> list[str]:
    """An FFmpeg or ffprobe argv with ``PROTOCOL_WHITELIST`` before every input; any other argv unchanged."""
    if not argv or argv[0] not in (FFMPEG, FFPROBE):
        return argv
    guarded = [argv[0], *PROTOCOL_WHITELIST] if argv[0] == FFPROBE else [argv[0]]
    for token in argv[1:]:
        if token == "-i":
            guarded += PROTOCOL_WHITELIST
        guarded.append(token)
    return guarded


# -- writing in the call's folder, never into an input ------------------------------------------------------------
#
# A one-use call's inputs sit in its folder as hard links to the worker's store, which stay root's and read-only under
# isolation (``render_worker.link_input``): an input's file is the store's file. So nothing here opens an existing
# name for writing. A file this runner makes (a rewritten page, a vendored library, a generated config, a JSON answer)
# is written under a temporary name in the same folder and renamed over the name (``write_new``, ``copy_new``), and a
# name a tool will write is cleared first (``fresh``, and ``run`` for FFmpeg's ``-y`` outputs): either way only the
# folder's entry changes, never the inode the store holds under a sha256, whatever the call named its inputs.

def write_new(path: Path | str, data: str | bytes) -> None:
    """``path`` holding ``data`` (text as UTF-8) as a new file: written to a temporary name beside it, then renamed
    over ``path`` (``os.replace``, atomic in one folder). An input at ``path`` keeps its bytes: only the name moves."""
    path = Path(path)
    body = data.encode("utf-8") if isinstance(data, str) else bytes(data)
    part = path.with_name(f".{path.name}.{os.getpid()}.part")
    fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0),
                 0o644)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(body)
        os.replace(part, path)
    except BaseException:
        try:
            os.unlink(part)
        except OSError:
            pass
        raise


def copy_new(source: Path | str, target: Path | str) -> None:
    """``source``'s bytes at ``target`` as a new file, as ``write_new`` writes one: never through an input there."""
    target = Path(target)
    part = target.with_name(f".{target.name}.{os.getpid()}.part")
    fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0),
                 0o644)
    try:
        with os.fdopen(fd, "wb") as out, open(source, "rb") as given:
            shutil.copyfileobj(given, out, 1024 * 1024)
        os.replace(part, target)
    except BaseException:
        try:
            os.unlink(part)
        except OSError:
            pass
        raise


def fresh(*paths: Path | str) -> None:
    """Each name cleared before a tool writes it (FFmpeg, whisper.cpp, ``tarfile``): a file or link there is
    unlinked, so the tool makes a new file and never truncates an input's (the store's) inode. A folder is left."""
    for path in paths:
        try:
            if not os.path.isdir(path) or os.path.islink(path):
                os.unlink(path)
        except FileNotFoundError:
            pass


#: FFmpeg's options that take no value, as this file passes them; every other option takes one.
FFMPEG_FLAGS = frozenset({"-nostdin", "-hide_banner", "-y", "-n", "-noaccurate_seek", "-accurate_seek", "-copyts",
                          "-start_at_zero", "-vn", "-an", "-sn", "-dn", "-shortest"})


def ffmpeg_outputs(argv: Sequence[str]) -> list[str]:
    """The files an FFmpeg argv writes: its positional words (each option's value skipped), never one it reads."""
    reads, written, k = set(), [], 1
    while k < len(argv):
        token = argv[k]
        if token in FFMPEG_FLAGS:
            k += 1
        elif token.startswith("-") and token != "-":
            if token == "-i" and k + 1 < len(argv):
                reads.add(argv[k + 1])
            k += 2
        else:
            written.append(token)
            k += 1
    return [path for path in written if path not in reads and path != "-"]


def run(argv: list[str], **kwargs: Any) -> None:
    """A tool's process, its output in the call's log; a non-zero exit fails the verb with that code. FFmpeg's ``-y``
    outputs are cleared first (``fresh``): ``-y`` truncates a file in place, and a call may name an input there."""
    if argv and argv[0] == FFMPEG and "-y" in argv:
        cwd = Path(kwargs.get("cwd") or ".")
        fresh(*(cwd / path for path in ffmpeg_outputs(argv)))
    argv = guard(argv)
    print("$ " + " ".join(argv)[:2000], flush=True)
    done = subprocess.run(argv, stdin=subprocess.DEVNULL, **kwargs)
    if done.returncode != 0:
        raise SystemExit(done.returncode)


def capture_output(argv: list[str]) -> str:
    argv = guard(argv)
    done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if done.returncode != 0:
        fail(f"{Path(argv[0]).name} exited {done.returncode}: {done.stderr.strip()[-400:]}")
    return done.stdout


def outputs() -> list[Path]:
    return sorted(p for p in OUT.rglob("*") if p.is_file())


def hash_file(path: Path) -> tuple[str, int]:
    """The file's sha256 and size, read once in chunks: the digest a caller can compare without downloading again."""
    import hashlib  # noqa: PLC0415 - this file imports no module outside the standard library
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def check_room(room: int) -> None:
    written = outputs()
    if len(written) > room:
        fail(f"the op wrote {len(written)} files under out/; the call has {room} output slots")
    if not written:
        fail("the op wrote nothing under out/")


def jsfloat(value: float) -> str:
    return repr(float(value))


def script_json(value: Any) -> str:
    """A JSON value safe inside an inline ``<script>``."""
    return json.dumps(value, ensure_ascii=True, allow_nan=False).replace("</", "<\\/")


# -- HyperFrames pages -----------------------------------------------------------------------------------------

def copy_vendor(root: Path) -> None:
    """The image's libraries into ``<root>/vendor/``; a file the caller sent at that name wins. The page's timeline
    is decided first (``page_timeline``), and on an image without GSAP ``gsap.min.js`` is not copied: there is none."""
    page_timeline(root)
    gsap = carries().get("gsap")
    (root / "vendor").mkdir(parents=True, exist_ok=True)
    for name in VENDOR_LIBS:
        target = root / "vendor" / name
        # A host made by `render setup` fetches only toolchain.VENDOR (no Pixi, opentype.js, Rough.js or JsBarcode):
        # a library this host does not carry is not copied, and a page that loads it fails in the browser by name.
        if not target.exists() and (gsap or name != "gsap.min.js") and (VENDOR / name).is_file():
            copy_new(VENDOR / name, target)
    for name in VENDOR_DIRS:
        source, target = VENDOR / name, root / "vendor" / name
        if source.is_dir() and not target.exists():
            for path in sorted(source.rglob("*")):
                if path.is_file():
                    target_file = target / path.relative_to(source)
                    target_file.parent.mkdir(parents=True, exist_ok=True)
                    copy_new(path, target_file)


#: A page's load of the image's GSAP: its file (``vendor/gsap.min.js``, any ``gsap*.js``) or an import of the package,
#: none of which an image without GSAP can answer. A call (``gsap.to``) with no load is caught by ``GSAP_TRAP_JS``, so a
#: page that bundles its own GSAP runs.
GSAP_USE = re.compile(r"gsap(?:\.min)?\.js|from\s*['\"]gsap['\"/]|import\s*\(\s*['\"]gsap|require\(\s*['\"]gsap")
#: What the trap prints and throws when a page reads ``window.gsap`` that nothing defined (``GSAP_TRAP_JS``).
GSAP_TRAP_MARK = "RENDER_NOT_IN_IMAGE_GSAP"
#: On an image without GSAP, first in a call's page: ``window.gsap`` read before anything assigned it logs and throws
#: ``GSAP_TRAP_MARK``, and the runner refuses the call ``NOT_IN_IMAGE`` when HyperFrames' output shows it
#: (``trapped``); a page that assigns its own GSAP (a bundle) gets it back on every read.
GSAP_TRAP_JS = ("<script>(()=>{let own;const m=" + json.dumps(GSAP_TRAP_MARK + ": " + GSAP_MISSING)
                + ";Object.defineProperty(window,'gsap',{configurable:true,get(){if(own!==undefined)return own;"
                "console.error(m);throw new Error(m);},set(v){own=v;}});})();</script>")
#: The page files read for it, and the largest one read.
PAGE_SUFFIXES = (".html", ".htm", ".js", ".mjs")
PAGE_FILE_MAX_BYTES = 8 * 1024 * 1024


#: Any mention of the ``gsap`` global in a page's own files: only such a page gets ``GSAP_TRAP_JS``. HyperFrames' own
#: runtime reads ``window.gsap`` to find a timeline, so a trap on a page that never names GSAP fired on that read and
#: refused a plain page ``NOT_IN_IMAGE`` (the open image's walk, 11-20).
GSAP_NAMED = re.compile(r"\bgsap\b")


def _page_matches(root: Path, pattern: re.Pattern[str]) -> bool:
    """Whether any of a page's own files (not ``vendor/``, ``out/`` or ``node_modules/``) matches ``pattern``."""
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).parts
        if (rel and rel[0] in ("vendor", "out", "node_modules")) or path.suffix.lower() not in PAGE_SUFFIXES:
            continue
        if path.is_file() and not path.is_symlink() and path.stat().st_size <= PAGE_FILE_MAX_BYTES:
            if pattern.search(path.read_text(errors="replace")):
                return True
    return False


def page_uses_gsap(root: Path) -> bool:
    """Whether a page's own files (not ``vendor/``) load GSAP (``GSAP_USE``)."""
    return _page_matches(root, GSAP_USE)


def set_trap(root: Path) -> None:
    """``GSAP_TRAP_JS`` first in the page."""
    head_script(root, GSAP_TRAP_JS)


def head_script(root: Path, script: str) -> None:
    """``script`` first in the page's ``index.html`` (after ``<head>`` when it has one): the call's own copy in its
    scratch folder, never an output."""
    index = root / "index.html"
    if not index.is_file() or index.is_symlink():
        return
    text = index.read_text(errors="replace")
    head = re.search(r"<head[^>]*>", text, re.IGNORECASE)
    at = head.end() if head else 0
    write_new(index, text[:at] + script + text[at:])


def trapped(output: str) -> None:
    """A page that read GSAP on an image without it, from what HyperFrames printed: refused ``NOT_IN_IMAGE``."""
    if GSAP_TRAP_MARK in output:
        refuse_in_image(GSAP_MISSING)


def run_teed(argv: list[str], **kwargs: Any) -> str:
    """``run``, with what the program printed also returned (the last 1 MB) so ``trapped`` can read it."""
    argv = guard(argv)
    print("$ " + " ".join(argv)[:2000], flush=True)
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, errors="replace", **kwargs)
    kept: list[str] = []
    for line in process.stdout:
        sys.stdout.write(line)
        kept.append(line)
        if len(kept) > 20000:
            del kept[:10000]
    code = process.wait()
    sys.stdout.flush()
    text = "".join(kept)[-1_000_000:]
    trapped(text)
    if code != 0:
        raise SystemExit(code)
    return text


def page_timeline(root: Path) -> str:
    """The timeline a call's page runs on, noted (``NOTES``): ``gsap`` where the image carries GSAP (``gsap_from``
    image) or the call sent its own ``vendor/gsap.min.js`` (``gsap_from`` call), else ``plain``: the page's own
    clock, seeked by HyperFrames. A page that calls GSAP on an image without it, and sent none, is refused
    ``NOT_IN_IMAGE`` (``GSAP_MISSING``). Only an image without GSAP reads the page's files."""
    if carries().get("gsap"):
        chosen, source = "gsap", "image"
    elif (root / "vendor" / "gsap.min.js").is_file():
        chosen, source = "gsap", "call"
    elif page_uses_gsap(root):
        refuse_in_image(GSAP_MISSING)
    else:
        chosen, source = "plain", None
        if _page_matches(root, GSAP_NAMED):
            set_trap(root)
    NOTES["timeline"] = chosen
    if source:
        NOTES["gsap_from"] = source
    return chosen


def hyperframes() -> str:
    return os.environ.get("HF") or "hyperframes"


def capture_workers() -> int:
    """HyperFrames capture workers: half the machine's vCPUs (8 on the 3XL class). Bench 11-12, a 20 s 1080x1920 page
    on one 3XL: 2 workers 46.6 s, 4 31.0 s, 8 23.7 s, 12 21.6 s, 16 25.2 s; HyperFrames' own auto chose 4. The frames
    are seeked, never timed, so the count changes the seconds and never a byte."""
    cores = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 2)
    return max(1, cores // 2)


#: HyperFrames writes every format but MP4 through its alpha path, which clears the background of ``html`` and ``body``
#: (``html,body{background:transparent !important}``) and captures on a clear backdrop, so on an image without libx264
#: a page that paints its colour on the body came out black. This script, last in the page's body, runs while the page
#: is parsed, before HyperFrames clears anything: it puts the page's own backdrop (the root element's background, else
#: the body's, else the white a browser draws) on a fixed layer behind everything, so the WebM shows what the MP4 does.
BACKDROP_JS = ("<script>(function(){try{var d=document,h=getComputedStyle(d.documentElement),b=getComputedStyle(d.body),"
               "clear=function(s){return (s.backgroundColor==='rgba(0, 0, 0, 0)'||s.backgroundColor==='transparent')"
               "&&s.backgroundImage==='none'},s=clear(h)?b:h,e=d.createElement('div');"
               "e.setAttribute('data-render-backdrop','');"
               "e.style.cssText='position:fixed;left:0;top:0;right:0;bottom:0;z-index:-2147483647;"
               "pointer-events:none;background-color:#fff';"
               "if(!clear(s)){['backgroundColor','backgroundImage','backgroundSize','backgroundPosition',"
               "'backgroundRepeat','backgroundOrigin','backgroundClip'].forEach(function(k){e.style[k]=s[k]});"
               "if(s.backgroundColor==='rgba(0, 0, 0, 0)')e.style.backgroundColor='#fff'}"
               "d.body.insertBefore(e,d.body.firstChild)}catch(_){}})();</script>")


def set_backdrop(root: Path) -> None:
    """``BACKDROP_JS`` last in the body of the page's ``index.html`` (at its end when it closes no body): the call's
    own copy in its scratch folder, never an output."""
    index = root / "index.html"
    if not index.is_file() or index.is_symlink():
        return
    text = index.read_text(errors="replace")
    ends = [m.start() for m in re.finditer(r"</body\s*>", text, re.IGNORECASE)]
    at = ends[-1] if ends else len(text)
    write_new(index, text[:at] + BACKDROP_JS + text[at:])


def hf_render(root: Path, output: Path, fps: int, browser_gpu: bool = False) -> None:
    """A whole page to ``output``: HyperFrames' default MP4 (x264) where the image has libx264, else its WebM (VP9),
    which the caller names ``.webm`` (``video_ext``) and which carries the page's own backdrop (``set_backdrop``).
    SwiftShader (``--no-browser-gpu``) unless ``browser_gpu``: HyperFrames' default probes for a GPU with an extra Chrome
    launch and renders with it where one answers, so a host with a GPU would draw other bytes than the CPU fleet;
    ``web.capture.gpu`` asks for the hardware path (``--browser-gpu``) on an L4 it has proved first (``verb_capture_gpu``)."""
    x264 = has_x264(carries())
    NOTES["video"] = default_video(carries())
    fresh(output)
    argv = [hyperframes(), "render", ".", "-o", str(output.resolve()), "--fps", str(int(fps)),
            "--workers", str(capture_workers()), *([] if x264 else ["--format", "webm"]),
            "--browser-gpu" if browser_gpu else "--no-browser-gpu", "--quiet"]
    if x264:
        run(argv, cwd=root)
    else:   # an image without GSAP may hold a trapped page: what HyperFrames prints is read for the trap
        set_backdrop(root)
        run_teed(argv, cwd=root)


#: HyperFrames' own distributed renderer, the path its Lambda and Cloud Run renderers take: ``plan`` compiles the page
#: and draws its frame ranges, ``renderChunk`` renders one range to an mp4 that starts on a keyframe, ``assemble`` joins
#: the ranges with the page's mixed audio. The functions are not in the package's public exports, so the bundle file
#: that holds them is named here by the version the image pins; an image on another version names its file here, or a
#: split capture fails by name.
HF_PACKAGE = _folder("hyperframes")
HF_DISTRIBUTED = {"0.8.206": "chunk-L5MFWGGU.js"}
#: The CRF of the CLI's default quality ``looks`` (x264 medium at CRF 16), which a whole ``hf_render`` encodes at.
HF_LOOKS_CRF = 16
#: ``node --input-type=module -e HF_DISTRIBUTED_JS <bundle> plan <page> <plan dir> <config json>``, ``... chunk <plan
#: dir> <index> <out> <capture workers>`` or ``... assemble <plan dir> <out> <audio or ""> <part>...``; the last line
#: on stdout is ``@@RESULT <json>``.
HF_DISTRIBUTED_JS = (
    "const [bundle, verb, ...a] = process.argv.slice(1);"
    "const hf = await import(bundle);"
    "const r = verb === 'plan' ? await hf.plan(a[0], JSON.parse(a[2]), a[1])"
    " : verb === 'chunk' ? await hf.renderChunk(a[0], Number(a[1]), a[2], {maxCaptureWorkers: Number(a[3])})"
    " : await hf.assemble(a[0], a.slice(3), a[2] || null, a[1]);"
    "process.stdout.write('\\n@@RESULT ' + JSON.stringify(r ?? null) + '\\n');"
    "process.exit(0);")


def hf_distributed(verb: str, *args: str) -> dict[str, Any]:
    """One call of HyperFrames' distributed renderer; its log goes to the call's log, its answer is returned."""
    version = json.loads((HF_PACKAGE / "package.json").read_text())["version"]
    bundle = HF_DISTRIBUTED.get(version)
    if bundle is None or not (HF_PACKAGE / "dist" / bundle).is_file():
        fail(f"hyperframes {version}'s distributed renderer is not named in tool_run.HF_DISTRIBUTED")
    argv = ["node", "--input-type=module", "-e", HF_DISTRIBUTED_JS, (HF_PACKAGE / "dist" / bundle).as_uri(), verb,
            *args]
    print(f"$ hyperframes distributed {verb} " + " ".join(args)[:1500], flush=True)
    done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    lines = done.stdout.splitlines()
    sys.stdout.write("\n".join(line for line in lines if not line.startswith("@@RESULT "))[-20000:] + "\n")
    sys.stdout.write(done.stderr[-20000:])
    sys.stdout.flush()
    answers = [line[len("@@RESULT "):] for line in lines if line.startswith("@@RESULT ")]
    if done.returncode != 0 or not answers:
        fail(f"hyperframes distributed {verb} exited {done.returncode}: {done.stderr.strip()[-400:]}")
    return json.loads(answers[-1]) or {}


def page_size(root: Path) -> tuple[int, int]:
    """The root composition's ``data-width`` and ``data-height``, the first in ``index.html``: the planner checks the
    numbers and renders the page at its own size."""
    text = (root / "index.html").read_text(errors="replace")
    width, height = (re.search(rf"data-{side}=[\"']?(\d+)", text) for side in ("width", "height"))
    if width is None or height is None:
        fail("index.html names no data-width and data-height on its root composition")
    return int(width.group(1)), int(height.group(1))


def hf_plan(root: Path, fps: int, parts: int) -> tuple[Path, dict[str, Any]]:
    """The page planned into at most ``parts`` frame ranges, in a folder outside the page. Every worker of one split
    capture plans the same page and vendor files, so they draw the same ranges (the planner's hash agreed on every
    worker, bench 11-12). The encoder is the whole render's: ``hyperframes render`` with no ``--quality`` takes its
    default ``looks``, x264 medium (``standard``) at CRF 16, where the planner's ``standard`` alone is CRF 18, so the
    plan names ``crf`` 16 (split check 11-12: the join 18.4 MB without it, 22.5 MB with it, the whole render 22.8 MB)."""
    width, height = page_size(root)
    plan_dir = Path(os.environ.get("TMPDIR", "/tmp")) / "hf-plan"
    shutil.rmtree(plan_dir, ignore_errors=True)
    config = {"fps": int(fps), "width": width, "height": height, "format": "mp4", "quality": "standard",
              "crf": HF_LOOKS_CRF, "maxParallelChunks": int(parts), "runtimeCap": "none",
              "rejectOnSystemFonts": False}
    plan = hf_distributed("plan", str(root.resolve()), str(plan_dir), json.dumps(config, sort_keys=True))
    if not isinstance(plan.get("chunkCount"), int) or plan["chunkCount"] < 1:
        fail(f"the plan drew no frame ranges: {json.dumps(plan)[:300]}")
    return plan_dir, plan


def capture_part(root: Path, fps: int, part: int, parts: int) -> None:
    """Part ``part`` of a split capture: the page planned into ``parts`` ranges, and this part's range rendered to
    ``out/capture.mp4``. A page shorter than the call said may draw fewer ranges; a part past its end renders nothing."""
    if not has_x264(carries()):
        refuse_in_image("a split capture joins H.264 parts, and this image carries no H.264 encoder: leave "
                        "params.seconds out to capture the page whole")
    plan_dir, plan = hf_plan(root, fps, parts)
    if part >= plan["chunkCount"]:
        print(f"the page has {plan['chunkCount']} frame ranges; part {part} renders nothing", flush=True)
        return
    fresh(OUT / "capture.mp4")
    hf_distributed("chunk", str(plan_dir), str(part), str((OUT / "capture.mp4").resolve()), str(capture_workers()))


def hf_snapshot(root: Path, at: float, output: Path) -> None:
    """One frame at ``at`` seconds, copied to ``output``; HyperFrames' own JSON says which file and which time."""
    done = subprocess.run([hyperframes(), "snapshot", ".", "--at", jsfloat(at), "--no-end", "--output", ".snapshots",
                           "--json"], cwd=root, stdin=subprocess.DEVNULL, capture_output=True, text=True)
    sys.stdout.write(done.stderr[-4000:])
    if not carries().get("gsap"):
        trapped((done.stdout or "") + (done.stderr or ""))
    if done.returncode != 0:
        fail(f"hyperframes snapshot exited {done.returncode}: {done.stdout.strip()[-400:]}")
    doc = json.loads(done.stdout)
    if doc.get("ok") is not True or not doc.get("frames"):
        fail("the snapshot did not finish")
    frame = doc["frames"][0]
    if abs(float(frame["time"]) - at) > 0.001:
        fail(f"the snapshot is at {frame['time']} s, not {at} s")
    source = (root / frame["path"]).resolve()
    if not source.is_relative_to((root / ".snapshots").resolve()):
        fail("the snapshot escaped its folder")
    output.parent.mkdir(parents=True, exist_ok=True)
    copy_new(source, output)


#: The plain timeline (an image without GSAP): only what the engine drives. ``seek(t)`` sets the time (clamped to the
#: timeline's length) and calls ``onUpdate(t)``; ``pause`` and ``play`` leave it paused; ``time``, ``progress`` and
#: ``duration`` read it. It reads no clock and keeps no animation frame, so a frame is a function of the seeked time.
PLAIN_TIMELINE_JS = (
    "window.__hfPlain=window.__hfPlain||function(seconds,onUpdate){let t=0;const tl={"
    "seek(v){t=Math.min(Math.max(Number(v)||0,0),seconds);if(onUpdate)onUpdate(t);return tl;},"
    "time(v){return v===undefined?t:tl.seek(v);},totalTime(v){return tl.time(v);},"
    "progress(v){return v===undefined?(seconds?t/seconds:0):tl.seek(v*seconds);},"
    "totalProgress(v){return tl.progress(v);},duration(){return seconds;},totalDuration(){return seconds;},"
    "pause(){return tl;},play(){return tl;},paused(){return true;},isActive(){return false;},kill(){return tl;},"
    "getChildren(){return [];}};return tl;};")


def index_html(width: int, height: int, seconds: float, scripts: tuple[str, ...], timeline: str = "gsap") -> str:
    """The root of a page this file writes: one scene composition, the house shape ``scene.frame`` uses. Its main
    timeline is an empty paused one, GSAP's or the plain one (``PLAIN_TIMELINE_JS``)."""
    tags = "".join(f'<script src="{s}"></script>' for s in scripts)
    main = ('window.__timelines.main=gsap.timeline({paused:true});' if timeline == "gsap" else
            PLAIN_TIMELINE_JS + 'window.__timelines.main=window.__hfPlain(0);')
    return (f'<!doctype html><html><head><meta charset="UTF-8">{tags}'
            f'<style>html,body{{margin:0;width:{width}px;height:{height}px;overflow:hidden;background:#000}}</style>'
            f'</head><body><div id="root" data-composition-id="main" data-width="{width}" data-height="{height}" '
            f'data-duration="{jsfloat(seconds)}"><div id="scene0" data-composition-id="scene0" '
            f'data-composition-src="compositions/scene0.html" data-start="0" data-duration="{jsfloat(seconds)}" '
            f'data-width="{width}" data-height="{height}" data-track-index="1"></div></div>'
            '<script>window.__timelines=window.__timelines||{};'
            f'{main}</script></body></html>')


def clock_script(seconds: float, draw: str, timeline: str = "gsap") -> str:
    """A paused clock that calls ``draw(seconds)`` on every seek, registered last: a GSAP timeline, or the plain one
    (``PLAIN_TIMELINE_JS``), which sets the same seconds on a seek."""
    if timeline != "gsap":
        return (f"const clock={{seconds:0}};"
                f"const tl=window.__hfPlain({jsfloat(seconds)},(t)=>{{clock.seconds=t;{draw}(t);}});"
                f"window.addEventListener('hf-seek',()=>{draw}(clock.seconds));{draw}(0);"
                "window.__timelines['scene0']=tl;")
    return (f"const clock={{seconds:0}};"
            f"const tl=gsap.timeline({{paused:true,onUpdate:()=>{draw}(clock.seconds)}});"
            f"tl.fromTo(clock,{{seconds:0}},{{seconds:{jsfloat(seconds)},duration:{jsfloat(seconds)},ease:'none',"
            f"immediateRender:true}},0);"
            f"window.addEventListener('hf-seek',()=>{draw}(clock.seconds));{draw}(0);"
            "window.__timelines['scene0']=tl;")


def write_page(root: Path, width: int, height: int, seconds: float, body: str, script: str,
               scripts: tuple[str, ...], timeline: str = "gsap") -> None:
    (root / "compositions").mkdir(parents=True, exist_ok=True)
    write_new(root / "index.html", index_html(width, height, seconds, scripts, timeline))
    write_new(root / "compositions" / "scene0.html",
              f'<template><style>#root{{position:absolute;inset:0;overflow:hidden}}</style>'
              f'<div id="root" data-composition-id="scene0" data-width="{width}" data-height="{height}" '
              f'data-duration="{jsfloat(seconds)}">{body}</div><script>(()=>{{{script}}})();</script></template>')


def verb_capture(spec: Mapping[str, Any]) -> None:
    params = spec["params"]
    copy_vendor(Path("."))
    if "part" in params:
        capture_part(Path("."), int(params.get("fps", 30)), int(params["part"]), int(params["parts"]))
    else:
        hf_render(Path("."), OUT / f"capture.{video_ext(carries())}", params.get("fps", 30))


#: HyperFrames' hardware browser mode on Linux (its ``getBrowserGpuArgs``): ANGLE over the driver's EGL, which on the
#: L4 with the NVIDIA 580 driver answers "ANGLE (NVIDIA Corporation, NVIDIA L4/PCIe/SSE2, OpenGL ES 3.2)" (measured 14
#: Dec 2026: a 64-step raymarched 1080p fragment shader at 3.2 ms a frame, against 1,120 ms in SwiftShader).
GPU_CHROME_FLAGS = ("--use-gl=angle", "--use-angle=gl-egl", "--ignore-gpu-blocklist", "--enable-gpu-rasterization")
#: WebGL renderers that are software: a capture that meets one would run at CPU speed on a GPU machine.
SOFTWARE_RENDERERS = ("swiftshader", "llvmpipe", "softpipe", "lavapipe", "software")
#: The probe page: WebGL 2's unmasked renderer written into the DOM Chrome dumps.
WEBGL_PROBE = ("<!doctype html><pre id=r></pre><script>let r='';try{const g=document.createElement('canvas')"
               ".getContext('webgl2');const e=g&&g.getExtension('WEBGL_debug_renderer_info');r=g?(e?g.getParameter("
               "e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)):'no webgl2'}catch(x){r='error '+x}"
               "document.getElementById('r').textContent='RENDERER '+r+' END'</script>")


def hardware_renderer(renderer: str) -> bool:
    """Whether a WebGL renderer string names a hardware GPU (not SwiftShader, llvmpipe or another software one)."""
    low = renderer.lower()
    return bool(low) and not low.startswith(("no webgl", "error")) and not any(s in low for s in SOFTWARE_RENDERERS)


def webgl_renderer() -> str:
    """The WebGL renderer the image's Chrome gets with ``GPU_CHROME_FLAGS``, from one headless launch on a probe page."""
    import tempfile  # noqa: PLC0415

    chrome = os.environ.get("CHROME") or "chrome-headless-shell"
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "probe.html"
        page.write_text(WEBGL_PROBE)
        contained = in_image() or os.environ.get("RENDER_OP_CONTAINED") == "1" or as_root()
        argv = [chrome, "--headless", *GPU_CHROME_FLAGS, *(IMAGE_CHROME_FLAGS if contained else ()),
                f"--user-data-dir={Path(tmp) / 'profile'}", "--dump-dom", page.as_uri()]
        try:
            done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e:
            return f"error {type(e).__name__}"
    found = re.search(r"RENDERER (.*?) END", done.stdout)
    return found.group(1).strip() if found else "error no answer"


def verb_capture_gpu(spec: Mapping[str, Any]) -> None:
    """``web.capture.gpu``: the call's page captured whole with the browser on the machine's GPU. The GPU is proved
    first: a Chrome that gets only a software renderer fails the call by name before any frame is drawn, so a capture
    never runs at CPU speed on a GPU machine unnoticed."""
    renderer = webgl_renderer()
    NOTES["webgl_renderer"] = renderer
    if not hardware_renderer(renderer):
        fail(f"web.capture.gpu found no hardware GPU: Chrome's WebGL renderer is {renderer!r}; web.capture draws the "
             "same page in SwiftShader on CPU")
    copy_vendor(Path("."))
    hf_render(Path("."), OUT / f"capture.{video_ext(carries())}", spec["params"].get("fps", 30), browser_gpu=True)


def verb_capture_join(spec: Mapping[str, Any]) -> None:
    """A split capture's parts (``parts/000.mp4`` on, in order) joined into ``out/capture.mp4`` by HyperFrames'
    assemble with the page's mixed audio. The parts move out of the page first, so this worker plans the very page they
    were rendered from and draws the same ranges; one part a range, or the join fails."""
    params = spec["params"]
    if not has_x264(carries()):
        refuse_in_image("a split capture joins H.264 parts, and this image carries no H.264 encoder")
    held = Path(os.environ.get("TMPDIR", "/tmp")) / "hf-parts"
    shutil.rmtree(held, ignore_errors=True)
    shutil.move("parts", held)
    copy_vendor(Path("."))
    plan_dir, plan = hf_plan(Path("."), int(params.get("fps", 30)), int(params["parts"]))
    parts = sorted(held.glob("*.mp4"))
    if len(parts) != plan["chunkCount"]:
        fail(f"the page draws {plan['chunkCount']} frame ranges and {len(parts)} parts arrived")
    audio = next((p for p in (plan_dir / "audio.m4a", plan_dir / "audio.aac") if p.is_file()), None)
    fresh(OUT / "capture.mp4")
    hf_distributed("assemble", str(plan_dir), str((OUT / "capture.mp4").resolve()), str(audio or ""),
                   *(str(part) for part in parts))


#: The function a page calls with its text boxes (a ``render.layout.v1`` document) each time it draws, and any mention
#: of it in a page's own files: only such a page is given it. In a capture it is not defined, so a page calls it with ``?.``.
LAYOUT_NAMED = re.compile(r"\b__renderLayout\b")
LAYOUT_SCHEMA = "render.layout.v1"
LAYOUT_MAX_BYTES = 4 * 1024 * 1024


@contextlib.contextmanager
def layout_sink(root: Path) -> Any:
    """``window.__renderLayout`` in ``root``'s ``index.html`` while the block runs, and what the page last gave it.
    HyperFrames hands back only a picture, so the page sends its document to this process over the loopback address,
    and waits for the answer: the last one is the frame that was drawn. The path is a secret of this run."""
    import http.server  # noqa: PLC0415
    import secrets  # noqa: PLC0415
    import threading  # noqa: PLC0415

    got: list[str] = []
    path = f"/{secrets.token_hex(16)}"

    class Sink(http.server.BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            size = int(self.headers.get("Content-Length") or 0)
            taken = self.path == path and size <= LAYOUT_MAX_BYTES
            if taken:
                got[:] = [self.rfile.read(size).decode("utf-8", "replace")]
            self.send_response(204 if taken else 404 if self.path != path else 413)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()

        def log_message(self, *_args: Any) -> None:
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Sink)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        head_script(root, "<script>window.__renderLayout=(d)=>{const x=new XMLHttpRequest();"
                    f"x.open('POST','http://127.0.0.1:{server.server_address[1]}{path}',false);"
                    "x.send(JSON.stringify(d));};</script>")
        yield got
    finally:
        server.shutdown()
        server.server_close()


def verb_snapshot(spec: Mapping[str, Any]) -> None:
    """The page at ``at`` seconds as ``out/frame.png``, and, from a page that calls ``window.__renderLayout``, the
    text boxes it gave for that frame as ``out/layout.json``, which ``measure.layout`` reads."""
    root, at = Path("."), float(spec["params"].get("at", 0))
    copy_vendor(root)
    if not _page_matches(root, LAYOUT_NAMED):
        hf_snapshot(root, at, OUT / "frame.png")
        return
    with layout_sink(root) as got:
        hf_snapshot(root, at, OUT / "frame.png")
    if not got:
        fail("the page names window.__renderLayout and never called it: call it each time the page draws")
    try:
        doc = json.loads(got[0])
    except ValueError:
        doc = None
    if not isinstance(doc, dict) or doc.get("schema") != LAYOUT_SCHEMA or not doc.get("frames"):
        fail(f"window.__renderLayout takes a {LAYOUT_SCHEMA} document with its frames (see measure.layout)")
    write_new(OUT / "layout.json", json.dumps(doc, ensure_ascii=False))


SHADERTOY_PRELUDE = """#version 300 es
precision highp float;
uniform vec3 iResolution;
uniform float iTime;
uniform float iTimeDelta;
uniform int iFrame;
uniform vec4 iMouse;
out vec4 hf_FragColor;
"""
SHADERTOY_MAIN = """
void main() {
  vec4 color = vec4(0.0);
  mainImage(color, gl_FragCoord.xy);
  hf_FragColor = vec4(color.rgb, 1.0);
}
"""
#: A buffer pass keeps all four channels it writes: its alpha is state the next frame reads, not coverage.
SHADERTOY_BUFFER_MAIN = """
void main() {
  vec4 color = vec4(0.0);
  mainImage(color, gl_FragCoord.xy);
  hf_FragColor = color;
}
"""
#: ``glsl.render``'s picture inputs (``channel0`` to ``channel3``, sampler ``iChannel0`` to ``iChannel3``) and buffer
#: passes (``buffer_a`` to ``buffer_d``, sampler ``iBufferA`` to ``iBufferD``), in the order the passes run.
GLSL_CHANNELS = ("channel0", "channel1", "channel2", "channel3")
GLSL_BUFFERS = ("buffer_a", "buffer_b", "buffer_c", "buffer_d")
GLSL_TEXTURE_SIDE_MAX = 2048
VERTEX_SHADER = "#version 300 es\nin vec2 a_pos;\nvoid main(){gl_Position=vec4(a_pos,0.0,1.0);}\n"


GLSL_VERSION_LINE = re.compile(r"\A\s*#[ \t]*version[ \t]+([^\r\n]*?)[ \t]*(?:\r?\n|\Z)")


def glsl_sampler(key: str) -> str:
    """The sampler name a shader reads a ``channel<n>`` or ``buffer_<x>`` input by: ``iChannel<n>``, ``iBuffer<X>``."""
    return "iChannel" + key[-1] if key.startswith("channel") else "iBuffer" + key[-1].upper()


def glsl_source(text: str, samplers: tuple[str, ...] = (), buffer: bool = False, noise: str = "") -> str:
    """The fragment shader to compile: a Shadertoy ``mainImage`` gets its prelude and ``main``; anything else must
    already be GLSL ES 3.00. A leading ``#version 300 es`` is the version compiled and is accepted in either form (the
    prelude carries its own, so a ``mainImage`` loses the shader's); any other declared version is refused by name.
    ``noise`` (``glsl_noise.assemble``'s text) goes after the prelude, or after the version line with a default
    float precision, before the shader's own code."""
    declared = GLSL_VERSION_LINE.match(text)
    if declared and declared.group(1).split() != ["300", "es"]:
        fail(f"the shader declares #version {declared.group(1)}, and glsl.render compiles GLSL ES 3.00 only "
             "(#version 300 es)")
    if re.search(r"\bmainImage\s*\(", text) and not re.search(r"\bvoid\s+main\s*\(", text):
        body = text[declared.end():] if declared else text
        uniforms = "".join(f"uniform sampler2D {name};\n" for name in samplers
                           if not re.search(rf"\bsampler2D\s+{name}\b", body))
        return SHADERTOY_PRELUDE + uniforms + noise + body + (SHADERTOY_BUFFER_MAIN if buffer else SHADERTOY_MAIN)
    if not declared:
        fail("the shader is neither a Shadertoy mainImage nor GLSL ES 3.00 (it must start with #version 300 es)")
    if noise:
        return text[:declared.end()].rstrip("\r\n") + "\nprecision highp float;\n" + noise + text[declared.end():]
    return text


def glsl_noise_text(names: Any) -> str:
    """The noise libraries a ``glsl.render`` call names (``glsl_noise.py``), or nothing; a bad list fails by name."""
    if not names:
        return ""
    gn = _beside(Path(__file__).with_name("glsl_noise.py"))
    try:
        return gn.assemble(names)
    except gn.NoiseRefusal as refusal:
        raise ToolRefusal("BAD_REQUEST", str(refusal)) from None


# -- ISF (Interactive Shader Format) generators: a JSON header in a leading comment, GLSL that names ISF built-ins ----
ISF_HEADER = re.compile(r"\A\s*/\*\s*(\{.*?\})\s*\*/", re.S)
#: ISF input types glsl.render can set from params.isf_inputs, and the GLSL type and width of each.
ISF_TYPES = {"float": ("float", 1), "long": ("int", 1), "bool": ("bool", 1), "event": ("bool", 1),
             "color": ("vec4", 4), "point2D": ("vec2", 2)}
ISF_BUILTINS = ("#define TIME iTime\n#define TIMEDELTA iTimeDelta\n#define FRAMEINDEX iFrame\n"
                "#define RENDERSIZE iResolution.xy\n#define isf_FragNormCoord (gl_FragCoord.xy / iResolution.xy)\n"
                "#define vv_FragNormCoord (gl_FragCoord.xy / iResolution.xy)\n#define DATE vec4(2026.0, 1.0, 1.0, iTime)\n"
                "#define texture2D texture\n#define PASSINDEX 0\n")


def isf_header(text: str) -> dict | None:
    """The ISF JSON header of ``text``, or None when the shader is not ISF (no leading ``/*{...}*/`` naming INPUTS,
    ISFVSN or CATEGORIES)."""
    match = ISF_HEADER.match(text)
    if not match:
        return None
    try:
        header = json.loads(match.group(1))
    except ValueError:
        return None
    return header if isinstance(header, dict) and {"INPUTS", "ISFVSN", "CATEGORIES"} & set(header) else None


def _isf_numbers(text: str, width: int, name: str) -> list[float]:
    try:
        values = [float(v) for v in text.split(",")]
    except ValueError:
        fail(f"params.isf_inputs {name}: {text!r} is not {width} comma-separated number(s)")
    if len(values) != width:
        fail(f"params.isf_inputs {name} takes {width} number(s), not {len(values)}")
    return values


def _isf_literal(kind: str, values: Sequence[float]) -> str:
    if kind == "int":
        return str(int(round(values[0])))
    if kind == "bool":
        return "true" if values[0] else "false"
    parts = ", ".join(repr(float(v)) for v in values)
    return f"{kind}({parts})" if kind != "float" else repr(float(values[0]))


def isf_source(text: str, inputs: Sequence[str], seconds: float) -> str:
    """An ISF generator as GLSL ES 3.00 for glsl.render: the header's inputs become ``#define``s, at their DEFAULT,
    at a ``name=value`` from ``inputs``, or swinging ``name=a..b`` from a at t=0 to b at half the clip and back to a at
    its end (a cosine, so the last frame meets the first with no jump); the ISF built-ins name glsl.render's uniforms.
    Image, audio and multi-pass ISF shaders are refused by name: glsl.render feeds generators."""
    header = isf_header(text) or {}
    if header.get("PASSES") or header.get("PERSISTENT_BUFFERS") or header.get("IMPORTED"):
        fail("this ISF shader has passes, persistent buffers or imported images: glsl.render takes single-pass ISF "
             "generators (write the passes as buffer_a to buffer_d instead)")
    declared: dict[str, tuple[str, int, Any]] = {}
    for item in header.get("INPUTS") or []:
        name, kind = item.get("NAME"), item.get("TYPE")
        if kind not in ISF_TYPES:
            fail(f"the ISF input {name} is of type {kind}: glsl.render feeds generators (float, long, bool, event, "
                 "color, point2D), not image or audio inputs")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_]\w*", name):
            fail(f"the ISF input name {name!r} is not a GLSL name")
        declared[name] = (*ISF_TYPES[kind], item.get("DEFAULT"))
    chosen: dict[str, str] = {}
    for entry in inputs:
        name, sep, value = str(entry).partition("=")
        if not sep or name not in declared:
            fail(f"params.isf_inputs {entry!r}: each entry is name=value or name=a..b for an input the shader "
                 f"declares ({', '.join(declared) or 'none'})")
        chosen[name] = value
    lines = []
    for name, (kind, width, default) in declared.items():
        if name in chosen:
            low, dots, high = chosen[name].partition("..")
            if dots:
                if kind in ("int", "bool"):
                    fail(f"params.isf_inputs {name} is a {kind}: only float, color and point2D inputs swing")
                a, b = _isf_literal(kind, _isf_numbers(low, width, name)), _isf_literal(kind, _isf_numbers(high, width, name))
                expr = f"mix({a}, {b}, 0.5 - 0.5 * cos(6.283185307179586 * iTime / {float(seconds)!r}))"
            else:
                expr = _isf_literal(kind, _isf_numbers(low, width, name))
        else:
            values = default if isinstance(default, list) else [0.0] * width if default is None else [default]
            if kind == "vec4" and len(values) == 3:
                values = [*values, 1.0]
            expr = _isf_literal(kind, [float(v) for v in values][:width] + [0.0] * (width - len(values)))
        lines.append(f"#define {name} ({expr})\n")
    body = text[ISF_HEADER.match(text).end():] if ISF_HEADER.match(text) else text
    if re.search(r"\bvarying\b|\bIMG_(?:PIXEL|NORM_PIXEL|THIS_PIXEL|SIZE)\b", body):
        fail("this ISF shader reads an image (IMG_*) or a vertex varying: glsl.render takes single-pass generators")
    body = re.sub(r"\bgl_FragColor\b", "hf_FragColor", body)
    return ("#version 300 es\nprecision highp float;\nuniform vec3 iResolution;\nuniform float iTime;\n"
            "uniform float iTimeDelta;\nuniform int iFrame;\nout vec4 hf_FragColor;\n" + ISF_BUILTINS
            + "".join(lines) + body)


def png_rgba(path: Path) -> tuple[int, int, bytes]:
    """A PNG's width, height and 8-bit RGBA pixels, top row first, read with the standard library alone (the page
    interpreter carries no Pillow): 8-bit grey, grey with alpha, RGB or RGBA, not interlaced; anything else is refused
    by name, so a caller converts it with image.convert first."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(f"{path.name} is not a PNG: glsl.render's channel inputs are PNG pictures")
    pos, chunks, head = 8, [], None
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR":
            head = body
        elif kind == b"IDAT":
            chunks.append(body)
        elif kind == b"IEND":
            break
    if head is None or len(head) < 13:
        fail(f"{path.name} has no PNG header")
    width, height = int.from_bytes(head[0:4], "big"), int.from_bytes(head[4:8], "big")
    depth, colour, interlace = head[8], head[9], head[12]
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(colour)
    if depth != 8 or channels is None or interlace:
        fail(f"{path.name} is a PNG glsl.render cannot read (8-bit grey, grey with alpha, RGB or RGBA, not interlaced): "
             "convert it with image.convert first")
    if not (1 <= width <= GLSL_TEXTURE_SIDE_MAX and 1 <= height <= GLSL_TEXTURE_SIDE_MAX):
        fail(f"{path.name} is {width}x{height}: a channel picture is at most {GLSL_TEXTURE_SIDE_MAX} pixels on a side")
    raw, stride = zlib.decompress(b"".join(chunks)), width * channels
    rows, prev = [], bytearray(stride)
    for y in range(height):
        kind, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for x in range(stride):
            a = line[x - channels] if x >= channels else 0
            b, c = prev[x], (prev[x - channels] if x >= channels else 0)
            if kind == 1:
                line[x] = (line[x] + a) & 255
            elif kind == 2:
                line[x] = (line[x] + b) & 255
            elif kind == 3:
                line[x] = (line[x] + (a + b) // 2) & 255
            elif kind == 4:
                guess = a + b - c
                pa, pb, pc = abs(guess - a), abs(guess - b), abs(guess - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
            elif kind != 0:
                fail(f"{path.name} has an unknown PNG row filter {kind}")
        rows.append(bytes(line))
        prev = line
    out = bytearray()
    for line in rows:
        for x in range(width):
            px = line[x * channels:(x + 1) * channels]
            out += {1: bytes((px[0], px[0], px[0], 255)), 2: bytes((px[0], px[0], px[0], px[1])),
                    3: bytes(px) + b"\xff", 4: bytes(px)}[channels]
    return width, height, bytes(out)


def glsl_script(fragment: str, width: int, height: int, fps: int, seconds: float, timeline: str = "gsap",
                buffers: tuple[tuple[str, str], ...] = (),
                channels: tuple[tuple[str, int, int, str], ...] = ()) -> str:
    """The page script: ``buffers`` are (sampler, fragment) passes run in order before the image each frame, each
    into its own pair of half-float targets (a pass reads its own and later buffers as they were last frame, earlier
    ones as written this frame: Shadertoy's order); ``channels`` are (sampler, width, height, base64 RGBA) pictures,
    uploaded with their top row at the top of the screen. A frame that is not the next one replays the buffers from
    frame 0, so a seek renders the same picture as a run straight through."""
    passes = [(name, src) for name, src in buffers] + [("", fragment)]
    return (
        f"const canvas=document.getElementById('glsl-canvas');"
        f"const gl=canvas.getContext('webgl2',{{preserveDrawingBuffer:true,antialias:false}});"
        "if(!gl)throw new Error('GLSL_WEBGL2_UNAVAILABLE');"
        "function shader(type,src){const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);"
        "if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error('GLSL_COMPILE_FAILED '+gl.getShaderInfoLog(s));"
        "return s;}"
        f"const VS={script_json(VERTEX_SHADER)};"
        "function program(src){const p=gl.createProgram();gl.attachShader(p,shader(gl.VERTEX_SHADER,VS));"
        "gl.attachShader(p,shader(gl.FRAGMENT_SHADER,src));gl.linkProgram(p);"
        "if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error('GLSL_LINK_FAILED '+gl.getProgramInfoLog(p));"
        "return p;}"
        f"const PASSES={script_json([[n, s] for n, s in passes])}.map(([n,s])=>({{name:n,prog:program(s)}}));"
        f"const CHANNELS={script_json([list(c) for c in channels])};"
        "const buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);"
        "gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);"
        "const tex={};let unit=0;"
        "gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);"
        "for(const [n,w,h,b64] of CHANNELS){const bin=atob(b64);const px=new Uint8Array(bin.length);"
        "for(let i=0;i<bin.length;i++)px[i]=bin.charCodeAt(i);const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);"
        "gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,px);"
        "gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);"
        "gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.REPEAT);"
        "tex[n]={unit:unit++,read:()=>t,size:[w,h]};}"
        "gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);"
        "const BUFS=PASSES.filter(p=>p.name);"
        "if(BUFS.length&&!gl.getExtension('EXT_color_buffer_float'))throw new Error('GLSL_FLOAT_BUFFER_UNAVAILABLE');"
        "for(const b of BUFS){b.pair=[0,1].map(()=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);"
        f"gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,{width},{height},0,gl.RGBA,gl.HALF_FLOAT,null);"
        "gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);"
        "gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);"
        "const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);"
        "gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);"
        "if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw new Error('GLSL_FLOAT_BUFFER_UNAVAILABLE');"
        "return {t,f};});b.cur=0;"
        f"tex[b.name]={{unit:unit++,read:()=>b.pair[b.cur].t,size:[{width},{height}]}};}}"
        "function clearBuffers(){for(const b of BUFS){for(const s of b.pair){gl.bindFramebuffer(gl.FRAMEBUFFER,s.f);"
        "gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);}b.cur=0;}}"
        "clearBuffers();"
        "function run(p,target,f,t){const prog=p.prog;gl.bindFramebuffer(gl.FRAMEBUFFER,target);"
        f"gl.viewport(0,0,{width},{height});gl.useProgram(prog);"
        "const loc=gl.getAttribLocation(prog,'a_pos');"
        "gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);"
        "const u=n=>gl.getUniformLocation(prog,n);"
        f"if(u('iResolution'))gl.uniform3f(u('iResolution'),{width},{height},1);"
        "if(u('iTime'))gl.uniform1f(u('iTime'),t);"
        f"if(u('iTimeDelta'))gl.uniform1f(u('iTimeDelta'),{jsfloat(1 / fps)});"
        "if(u('iFrame'))gl.uniform1i(u('iFrame'),f);"
        "if(u('iMouse'))gl.uniform4f(u('iMouse'),0,0,0,0);"
        f"if(u('u_resolution'))gl.uniform2f(u('u_resolution'),{width},{height});"
        "if(u('u_time'))gl.uniform1f(u('u_time'),t);"
        "for(const n in tex){const l=u(n);if(l){gl.activeTexture(gl.TEXTURE0+tex[n].unit);"
        "gl.bindTexture(gl.TEXTURE_2D,tex[n].read());gl.uniform1i(l,tex[n].unit);}}"
        "gl.drawArrays(gl.TRIANGLES,0,3);}"
        "let last=-1;"
        "function step(f){const t=f/" + str(fps) + ";for(const b of BUFS){const w=1-b.cur;run(b,b.pair[w].f,f,t);b.cur=w;}}"
        f"function draw(t){{const f=Math.round(t*{fps});"
        "if(BUFS.length){if(f<=last){clearBuffers();last=-1;}while(last<f){last++;step(last);}}"
        "run(PASSES[PASSES.length-1],null,f,t);}"
        + clock_script(seconds, "draw", timeline))


def verb_glsl(spec: Mapping[str, Any]) -> None:
    p = spec["params"]
    width, height, fps = int(p.get("width", 1080)), int(p.get("height", 1920)), int(p.get("fps", 30))
    seconds = float(p.get("seconds", 4))
    samplers = tuple(glsl_sampler(k) for k in GLSL_CHANNELS + GLSL_BUFFERS if p.get(k))
    root = Path(".glsl")
    (root / "assets").mkdir(parents=True, exist_ok=True)
    noise = glsl_noise_text(p.get("noise"))
    text = Path(p["shader"]).read_text()
    if isf_header(text) is not None:
        text = isf_source(text, p.get("isf_inputs") or [], seconds)
    fragment = glsl_source(text, samplers, noise=noise)
    buffers = tuple((glsl_sampler(k), glsl_source(Path(p[k]).read_text(), samplers, buffer=True, noise=noise))
                    for k in GLSL_BUFFERS if p.get(k))
    for label, source in (("shader", fragment), *buffers):
        write_new(root / f"{label}.frag", source)
        checked = subprocess.run([GLSLANG, "-S", "frag", str(root / f"{label}.frag")], capture_output=True, text=True)
        if checked.returncode != 0:
            fail(f"the {'shader' if label == 'shader' else label + ' pass'} does not compile: "
                 + (checked.stdout + checked.stderr).strip()[-1200:])
    pictures = {k: png_rgba(Path(p[k])) for k in GLSL_CHANNELS if p.get(k)}
    channels = tuple((glsl_sampler(k), w, h, base64.b64encode(px).decode()) for k, (w, h, px) in pictures.items())
    clock = timeline()
    if clock == "gsap":
        copy_new(VENDOR / "gsap.min.js", root / "assets" / "gsap.min.js")
    write_page(root, width, height, seconds,
               f'<canvas id="glsl-canvas" width="{width}" height="{height}" '
               f'style="width:{width}px;height:{height}px;display:block"></canvas>',
               glsl_script(fragment, width, height, fps, seconds, clock, buffers, channels),
               ("assets/gsap.min.js",) if clock == "gsap" else (), clock)
    if p.get("still"):
        hf_snapshot(root, 0.0, OUT / "frame.png")
    else:
        hf_render(root, OUT / f"shader.{video_ext(carries())}", fps)


def lottie_facts(doc: Mapping[str, Any]) -> tuple[int, int, float, float, float]:
    """Width, height, frame rate, first and last frame of a Lottie (Bodymovin) document."""
    try:
        width, height, rate, first, last = int(doc["w"]), int(doc["h"]), float(doc["fr"]), float(doc["ip"]), float(doc["op"])
    except (KeyError, TypeError, ValueError):
        fail("the animation is not a Lottie document (it needs w, h, fr, ip and op)")
    if width < 1 or height < 1 or rate <= 0 or last <= first:
        fail("the animation's size, frame rate or frame range is empty")
    return width, height, rate, first, last


def verb_lottie(spec: Mapping[str, Any]) -> None:
    p = spec["params"]
    doc = json.loads(Path(p["animation"]).read_text())
    width0, height0, rate, first, last = lottie_facts(doc)
    width, height = int(p.get("width", width0)), int(p.get("height", height0))
    seconds = (last - first) / rate
    fps = int(p.get("fps", min(60, max(1, round(rate)))))
    root = Path(".lottie")
    (root / "assets").mkdir(parents=True, exist_ok=True)
    clock = timeline()
    libraries = ("gsap.min.js", "lottie.min.js") if clock == "gsap" else ("lottie.min.js",)
    for name in libraries:
        copy_new(VENDOR / name, root / "assets" / name)
    frames = last - first
    script = (f"const anim=lottie.loadAnimation({{container:document.getElementById('lottie-box'),renderer:'svg',"
              f"loop:false,autoplay:false,animationData:{script_json(doc)}}});"
              f"function draw(s){{anim.goToAndStop(Math.min({jsfloat(frames - 1)},Math.max(0,s*{jsfloat(rate)})),true);}}"
              + clock_script(seconds, "draw", clock))
    write_page(root, width, height, seconds,
               f'<div id="lottie-box" style="width:{width}px;height:{height}px"></div>', script,
               tuple(f"assets/{name}" for name in libraries), clock)
    if p.get("still_frame") is not None:
        frame = int(p["still_frame"])
        if frame >= frames:
            fail(f"still_frame {frame} is past the animation's {int(frames)} frames")
        hf_snapshot(root, frame / rate, OUT / "frame.png")
    else:
        hf_render(root, OUT / f"lottie.{video_ext(carries())}", fps)


# -- programs ---------------------------------------------------------------------------------------------------

def manim_format(p: Mapping[str, Any], c: Mapping[str, Any]) -> str:
    """The format a Manim call writes: its own, else MP4 on an image with libx264 and WebM (VP9) on one without."""
    return p.get("format") or ("mp4" if has_x264(c) else "webm")


def manim_argv(p: Mapping[str, Any], c: Mapping[str, Any] | None = None) -> list[str]:
    """Manim's argv. Its MP4 and GIF are x264 by its own choice; on an image without libx264 they are SVT-AV1
    (``--video-codec``), an AV1 MP4 (GIF segments are MP4 before the palette pass). WebM is VP9 and transparent
    MOV qtrle either way."""
    c = HOSTED_CARRIES if c is None else c
    fmt = manim_format(p, c)
    if fmt == "mov" and not p.get("transparent") and not has_x264(c):
        refuse_in_image("an opaque Manim mov is H.264, and " + H264_MISSING + "; or render webm or mp4 (AV1)")
    codec = (["--video-codec", encoder_for("av1", c)]
             if fmt in ("mp4", "gif") and not p.get("transparent") and not has_x264(c) else [])
    entry = [str(Path(__file__).with_name("manim_trace.py"))] if p.get("trace") else ["-m", "manim"]
    return [sys.executable, *entry, "render", f"-q{p.get('quality', 'h')}", "--format", fmt, *codec,
            "--media_dir", ".manim", "--disable_caching", "--progress_bar", "none",
            *(["--fps", str(p["fps"])] if p.get("fps") else []), *(["-t"] if p.get("transparent") else []),
            p["script"], p["scene"]]


def verb_manim(spec: Mapping[str, Any]) -> None:
    p = spec["params"]
    c = carries()
    run(manim_argv(p, c), env={**os.environ, "MPLBACKEND": "Agg"})
    fmt = manim_format(p, c)
    if fmt != "png":
        NOTES["video"] = ("vp9" if fmt == "webm" else "gif" if fmt == "gif" else
                          "qtrle" if p.get("transparent") else "h264" if has_x264(c) else "av1")
    tree = Path(".manim") / ("images" if fmt == "png" else "videos")
    found = sorted(f for f in tree.rglob(f"*.{fmt}") if "partial_movie_files" not in f.parts)
    if not found:
        fail(f"manim wrote no .{fmt} for scene {p['scene']}")
    room = spec["room"] - bool(p.get("trace"))
    if len(found) > room:
        fail(f"manim wrote {len(found)} .{fmt} files; the call has {room} slots (render an animation as video)")
    if p.get("trace") and not (OUT / "trace.json").is_file():
        fail("manim drew no frame, so it wrote no object log (out/trace.json)")
    for k, source in enumerate(found):
        name = f"{p['scene']}.{fmt}" if len(found) == 1 else f"{p['scene']}_{k:04d}.{fmt}"
        copy_new(source, OUT / name)


# -- media.probe, media.join, audio.transcribe, web.pdf (design v8 section 1.2) ----------------------------------

def verb_probe(spec: Mapping[str, Any]) -> None:
    """ffprobe's own JSON of every input named, with its format, streams and chapters, to ``out/probe.json``."""
    found = {}
    for name in spec["params"]["files"]:
        found[name] = json.loads(capture_output([FFPROBE, "-v", "error", "-show_format", "-show_streams",
                                                 "-show_chapters", "-of", "json", name]))
    write_new(OUT / "probe.json", json.dumps(found, indent=1, sort_keys=True))


def verb_verify(spec: Mapping[str, Any]) -> None:
    """Probe one file, decode its first video and first audio streams when present, and seek at the start, middle
    and end of its first video stream. Measure the entire file's sha256 and size. Writes
    ``out/verify.json``; a file that misses a promise is the report's verdict, never the call's own failure, so a
    caller always learns why. ``media_verify.py`` decides the verdict; this verb only measures."""
    module = media_verify()
    params = spec["params"]
    name = params["file"]
    if name not in spec["inputs"]:  # ops_tools._spec carries the input names as plain strings
        fail("params.file is one of the call's inputs")
    try:
        probe = json.loads(capture_output([FFPROBE, "-v", "error", "-show_format", "-show_streams",
                                           "-of", "json", name]))
    except ToolFailure as failure:
        report = module.unreadable(name, str(failure)[:400])
        write_new(OUT / "verify.json", json.dumps(report, indent=1, sort_keys=True))
        return
    summary = module.summarize(probe)
    digest, size = hash_file(Path(name))

    decode: dict[str, Any] = {"video_frames": None, "audio_seconds": None, "error": None}
    # Each stream is decoded alone. FFmpeg's out_time is the progress of the whole output, so a decode with video and
    # audio both mapped reports the longer stream's length for both; audio seconds come only from an audio-only decode.
    for kind, key in (("v", "video"), ("a", "audio")):
        if not summary[key]:
            continue
        # Sound is decoded to 16-bit PCM at its own rate and channel count into the null device and its length is the
        # bytes written: out_time is the start of the last packet, a packet short of the stream's true end.
        sink = (["-f", "null", "-"] if kind == "v" else
                ["-c:a", "pcm_s16le", "-f", "s16le", "-y", os.devnull])
        try:
            progress = capture_output([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror", "-i", name,
                                       "-map", f"0:{kind}:0", "-progress", "pipe:1", "-nostats", *sink])
        except ToolFailure as failure:
            decode["error"] = str(failure)[:400]
            break
        if kind == "v":
            frames = [int(m.group(1)) for m in re.finditer(r"^frame=(\d+)$", progress, re.MULTILINE)]
            if frames:
                decode["video_frames"] = frames[-1]
        else:
            sizes = [int(m.group(1)) for m in re.finditer(r"^total_size=(\d+)$", progress, re.MULTILINE)]
            rate, channels = summary["audio"].get("sample_rate"), summary["audio"].get("channels")
            if sizes and rate and channels:
                decode["audio_seconds"] = round(sizes[-1] / (2 * int(channels)) / int(rate), 3)

    seeks = []
    if summary["video"]:
        duration = float(summary["duration_s"] or 0.0)
        for label, at in (("start", 0.0), ("middle", round(duration / 2, 3)),
                          ("end", round(max(0.0, duration - 0.1), 3))):
            try:
                capture_output([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror",
                                "-ss", f"{at:.6f}", "-i", name, "-map", "0:v:0?", "-frames:v", "1", "-f", "null", "-"])
                seeks.append({"id": f"seek:{label}", "at_s": at, "ok": True, "error": None})
            except ToolFailure as failure:
                seeks.append({"id": f"seek:{label}", "at_s": at, "ok": False, "error": str(failure)[:400]})

    report = module.evaluate(module.expectations(params), summary, file=name, sha256=digest,
                             decode=decode, seeks=seeks)
    report["bytes"] = size
    write_new(OUT / "verify.json", json.dumps(report, indent=1, sort_keys=True))


#: Per container of ``media.join``: the re-encode's video and audio codecs on an image with libx264.
JOIN_CODECS = {"mp4": ("libx264", "aac"), "mov": ("libx264", "aac"), "mkv": ("libx264", "aac"),
                 "webm": ("libvpx-vp9", "libopus")}
#: On an image without libx264 (``ops_media.container_default_video``): an MP4 holds AV1 and an MKV the default VP9;
#: a MOV has no default video there, so its re-encode is refused by name.
JOIN_VIDEO_WITHOUT_X264 = {"mp4": "av1", "mkv": "vp9", "webm": "vp9"}


def join_codecs(container: str, c: Mapping[str, Any]) -> tuple[str, str]:
    """The re-encode's video and audio encoders for ``container`` on this image."""
    if has_x264(c):
        return JOIN_CODECS[container]
    if container not in JOIN_VIDEO_WITHOUT_X264:
        refuse_in_image(f"a {container} join re-encodes to H.264, and " + H264_MISSING)
    return encoder_for(JOIN_VIDEO_WITHOUT_X264[container], c), JOIN_CODECS[container][1]


def join_list(parts: list[str]) -> str:
    """The concat demuxer's list: each part a relative file, quoted as the demuxer reads it."""
    return "".join("file '" + part.replace("'", "'\\''") + "'\n" for part in parts)


def verb_join(spec: Mapping[str, Any]) -> None:
    """The parts in order into ``out/join.<container>``: a stream copy when they share codecs and shapes
    (``reencode`` false, the default), else one concat filter with every part fitted into ``width`` x ``height``
    (default 1080x1920, letterboxed) at ``fps`` (default 30) and 48 kHz stereo; re-encoded parts each need audio."""
    p = spec["params"]
    c = carries()
    default = "mp4" if not p.get("reencode") or has_x264(c) else "webm"
    parts, container = list(p["parts"]), p.get("container", default)
    target = str(OUT / f"join.{container}")
    if not p.get("reencode"):
        write_new(".join.txt", join_list(parts))
        run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-i", ".join.txt",
             "-map", "0", "-c", "copy", *(["-movflags", "+faststart"] if container in ("mp4", "mov") else []), target])
        return
    video, audio = join_codecs(container, c)
    NOTES["video_encoder"] = video
    width, height, fps = int(p.get("width", 1080)), int(p.get("height", 1920)), p.get("fps", 30)
    inputs = [token for part in parts for token in ("-i", part)]
    shaped = "".join(
        f"[{k}:v:0]scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={jsfloat(fps)}[v{k}];"
        f"[{k}:a:0]aresample=48000,aformat=channel_layouts=stereo[a{k}];" for k in range(len(parts)))
    graph = shaped + "".join(f"[v{k}][a{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[v][a]"
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph,
         "-map", "[v]", "-map", "[a]", "-c:v", video, "-pix_fmt", "yuv420p", "-c:a", audio,
         *(["-movflags", "+faststart"] if container in ("mp4", "mov") else []), target])


def whisper_words(doc: Mapping[str, Any]) -> list[dict]:
    """whisper.cpp's full JSON (``-ojf``) to ``[{word, start, end, p}]``: its text tokens, timed in seconds, with the
    special tokens (``[_BEG_]``, ``[_TT_…]``) left out and sub-word pieces joined to the word they start."""
    words: list[dict] = []
    for segment in doc.get("transcription") or []:
        for token in segment.get("tokens") or []:
            text = str(token.get("text", ""))
            if not text.strip() or text.startswith("[_"):
                continue
            offsets = token.get("offsets") or {}
            start, end = offsets.get("from", 0) / 1000, offsets.get("to", 0) / 1000
            p = round(float(token.get("p", 0)), 3)
            if words and not text.startswith(" "):
                words[-1].update(word=words[-1]["word"] + text, end=end, p=min(words[-1]["p"], p))
            else:
                words.append({"word": text.strip(), "start": start, "end": end, "p": p})
    return words


def _whisper_model() -> str:
    return os.environ.get("VK_WHISPER_MODEL") or str(MODELS / "ggml-small.bin")


def _whisper_threads() -> str:
    return str(os.cpu_count() or 4)


def verb_transcribe(spec: Mapping[str, Any]) -> None:
    """whisper.cpp (the image's ggml model) on the input's first audio stream: ``out/transcript.json`` (text and
    words with their times), ``out/transcript.srt``, ``.vtt`` and ``.ass``. In a session that holds a whisper-server
    (``PRELOAD``), the server hears the audio and ``WhisperServer.transcribe`` writes whisper-cli's own three files from
    its answer; whatever it cannot reproduce exactly runs whisper-cli here instead, so the outputs are the same bytes
    either way. ``NOTES["heard_by"]`` (and ``NOTES["fallback"]``, the reason, when a held server did not answer)
    names the program that heard the call."""
    p = spec["params"]
    language = p.get("language", "auto")
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", p["audio"], "-vn", "-map", "0:a:0",
         "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", ".transcribe.wav"])
    base = OUT / "transcript"
    served = LOADED.get(WHISPER_SERVED)
    why = served.transcribe(".transcribe.wav", language, base) if served is not None else None
    heard_by = "whisper-server" if served is not None and why is None else "whisper-cli"
    # Which program heard this call, in the call's log and (in a session) its answer's notes: a warm state that falls
    # back on every call still gives the right bytes, so only this line shows it, and the bake requires the server.
    NOTES["heard_by"] = heard_by
    if why is not None:
        NOTES["fallback"] = why
    print(f"transcribe heard by {heard_by}" + (f" (fallback: {why})" if why is not None else ""), flush=True)
    if heard_by == "whisper-cli":
        fresh(*(base.with_suffix(suffix) for suffix in (".json", ".srt", ".vtt")))
        run([WHISPER, "-m", _whisper_model(), "-f", ".transcribe.wav", "-l", language, "-t", _whisper_threads(),
             "-ojf", "-osrt", "-ovtt", "-of", str(base)])
    doc = json.loads(base.with_suffix(".json").read_text())
    words = whisper_words(doc)
    text = " ".join(str(seg.get("text", "")).strip() for seg in doc.get("transcription") or []).strip()
    language = (doc.get("result") or {}).get("language")
    write_new(base.with_suffix(".json"), json.dumps({"language": language, "text": text, "words": words}, indent=1))
    srt = base.with_suffix(".srt")
    if srt.exists() and not srt.read_text().strip():
        # Audio with no speech: whisper writes an empty .srt, which ffmpeg refuses to read. The answer is a transcript
        # with no words, not a failed call, so the .ass is the same header ffmpeg writes with no line under it.
        write_new(base.with_suffix(".ass"), EMPTY_ASS)
        return
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", str(base.with_suffix(".srt")),
         str(base.with_suffix(".ass"))])


#: What ffmpeg's srt-to-ass conversion writes above its first line: ``audio.transcribe``'s .ass for silent audio.
EMPTY_ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 384
PlayResY: 288
ScaledBorderAndShadow: yes
YCbCr Matrix: None

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, \
StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,16,&Hffffff,&Hffffff,&H0,&H0,0,0,0,0,100,100,0,0,1,1,0,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


# -- the warm whisper (a session's whisper-server) -------------------------------------------------------------------

WHISPER_SERVER = TOOLS.get("whisper-server")
#: The name the loaded server goes by in ``LOADED`` (and so in a session's ``versions.models``).
WHISPER_SERVED = "whisper-server:ggml-small"
#: whisper.cpp's language table at the pinned tag (``g_lang`` in src/whisper.cpp, v1.9.5): code to the full name the
#: server answers. whisper-cli writes the code; the server's verbose_json names the language in full.
WHISPER_LANGUAGES = {
    "en": "english", "zh": "chinese", "de": "german", "es": "spanish", "ru": "russian", "ko": "korean",
    "fr": "french", "ja": "japanese", "pt": "portuguese", "tr": "turkish", "pl": "polish", "ca": "catalan",
    "nl": "dutch", "ar": "arabic", "sv": "swedish", "it": "italian", "id": "indonesian", "hi": "hindi",
    "fi": "finnish", "vi": "vietnamese", "he": "hebrew", "uk": "ukrainian", "el": "greek", "ms": "malay",
    "cs": "czech", "ro": "romanian", "da": "danish", "hu": "hungarian", "ta": "tamil", "no": "norwegian",
    "th": "thai", "ur": "urdu", "hr": "croatian", "bg": "bulgarian", "lt": "lithuanian", "la": "latin",
    "mi": "maori", "ml": "malayalam", "cy": "welsh", "sk": "slovak", "te": "telugu", "fa": "persian",
    "lv": "latvian", "bn": "bengali", "sr": "serbian", "az": "azerbaijani", "sl": "slovenian", "kn": "kannada",
    "et": "estonian", "mk": "macedonian", "br": "breton", "eu": "basque", "is": "icelandic", "hy": "armenian",
    "ne": "nepali", "mn": "mongolian", "bs": "bosnian", "kk": "kazakh", "sq": "albanian", "sw": "swahili",
    "gl": "galician", "mr": "marathi", "pa": "punjabi", "si": "sinhala", "km": "khmer", "sn": "shona",
    "yo": "yoruba", "so": "somali", "af": "afrikaans", "oc": "occitan", "ka": "georgian", "be": "belarusian",
    "tg": "tajik", "sd": "sindhi", "gu": "gujarati", "am": "amharic", "yi": "yiddish", "lo": "lao",
    "uz": "uzbek", "fo": "faroese", "ht": "haitian creole", "ps": "pashto", "tk": "turkmen", "nn": "nynorsk",
    "mt": "maltese", "sa": "sanskrit", "lb": "luxembourgish", "my": "myanmar", "bo": "tibetan", "tl": "tagalog",
    "mg": "malagasy", "as": "assamese", "tt": "tatar", "haw": "hawaiian", "ln": "lingala", "ha": "hausa",
    "ba": "bashkir", "jw": "javanese", "su": "sundanese", "yue": "cantonese",
}
_WHISPER_CODES = {name: code for code, name in WHISPER_LANGUAGES.items()}
#: What each request sends beside the audio and the language, so the decode is whisper-cli's for verb_transcribe's
#: argv (``-m -f -l -t -ojf -osrt -ovtt -of``) at the pinned tag, field for field (examples/cli/cli.cpp against
#: examples/server/server.cpp, v1.9.5). The server's own defaults differ in three: greedy best-of-2 where the CLI runs a
#: 5-beam search with best-of 5, a 60-character segment wrap when max_len is 0 (the CLI wraps nothing; -1 turns the
#: wrap off, since whisper_full wraps only when max_len > 0), and an extra language-detection pass it adds to
#: verbose_json. Token timestamps are on, as -ojf turns them on. Every other field is the same in both programs:
#: temperature 0 with 0.2 fallback steps, entropy 2.4, logprob -1, no-speech 0.6, word threshold 0.01, no context
#: carried between windows (whisper_full_default_params, which the server also forces on), no prompt, no VAD.
WHISPER_FIELDS = {"response_format": "verbose_json", "token_timestamps": "true", "max_len": "-1", "beam_size": "5",
                  "best_of": "5", "temperature": "0.0", "temperature_inc": "0.2", "no_language_probabilities": "true"}


def _parent_death_signal() -> Callable[[], None] | None:
    """What the server's child runs before exec, made here before the fork: on Linux the child then gets SIGTERM when
    this process dies, a killed session's included. None where there is no prctl."""
    try:
        import ctypes  # noqa: PLC0415
        import signal  # noqa: PLC0415

        prctl = ctypes.CDLL("libc.so.6", use_errno=True).prctl
    except (OSError, AttributeError):
        return None
    return lambda: prctl(1, signal.SIGTERM)   # PR_SET_PDEATHSIG


def _free_port() -> int:
    import socket  # noqa: PLC0415

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _float32_g6(value: Any) -> float | None:
    """A probability as whisper-cli prints it into ``-ojf``: the token's float, written by ``std::ostream`` at its
    default six significant digits, read back. The server sends the same float in full; None for one it cannot be."""
    import struct  # noqa: PLC0415

    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    try:
        single = struct.unpack("<f", struct.pack("<f", float(value)))[0]
    except (OverflowError, struct.error):
        return None
    return float("%.6g" % single)


def _centiseconds(seconds: Any) -> int | None:
    """whisper.cpp's integer time (10 ms units) back from the server's ``t * 0.01`` seconds."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not math.isfinite(seconds):
        return None
    return round(seconds * 100)


def _cli_text(value: Any) -> bool:
    """A string whisper-cli would also have written as readable JSON: no control character (it escapes only quotes
    and backslashes, so one makes its file unreadable) and no replacement character (the server's stand-in for bytes
    that are not UTF-8, which make the CLI's file unreadable)."""
    return isinstance(value, str) and "\ufffd" not in value and not any(ord(c) < 0x20 for c in value)


def _cli_timestamp(t: int, comma: bool = False) -> str:
    """whisper.cpp's ``to_timestamp`` (examples/common-whisper.cpp): HH:MM:SS.mmm, with a comma for SRT."""
    msec = t * 10
    hr, msec = divmod(msec, 3_600_000)
    minute, msec = divmod(msec, 60_000)
    sec, msec = divmod(msec, 1000)
    return "%02d:%02d:%02d%s%03d" % (hr, minute, sec, "," if comma else ".", msec)


def served_files(answer: Any) -> tuple[dict, str, str] | None:
    """whisper-server's verbose_json made into what whisper-cli writes for the same decode: the ``-ojf`` document as
    ``verb_transcribe`` reads it (``result.language``, each segment's ``text`` and its tokens' ``text``, ``offsets`` and
    ``p``) and the exact SRT and VTT text. None when any part of the answer is not something the CLI would have
    written the same way; the caller then runs whisper-cli.

    The two programs print one decode differently, and each difference is undone here: the server leaves out the
    special tokens (``[_BEG_]``, ``[_TT_n]``: ids from end-of-text up, every one named ``[_…]``), which
    ``whisper_words`` drops from the CLI's list by that name; it gives times as ``t * 0.01`` seconds where the CLI
    writes ``offsets`` as ``t * 10`` ms, and only when both ends are known; probabilities in full where the CLI prints
    six significant digits; and the language's full name where the CLI writes its code. Both merge a character split
    across tokens into the first token, with that token's probability and start and the last end."""
    if not isinstance(answer, dict) or not isinstance(answer.get("segments"), list):
        return None
    code = _WHISPER_CODES.get(answer.get("language")) if isinstance(answer.get("language"), str) else None
    if code is None:
        return None
    segments, srt, vtt = [], [], ["WEBVTT\n\n"]
    for i, segment in enumerate(answer["segments"]):
        if not isinstance(segment, dict) or not _cli_text(segment.get("text")):
            return None
        t0, t1 = _centiseconds(segment.get("start")), _centiseconds(segment.get("end"))
        if t0 is None or t1 is None or t0 < 0 or t1 < 0:
            return None
        tokens = []
        for word in segment.get("words") or []:
            if not isinstance(word, dict) or not _cli_text(word.get("word")):
                return None
            p, w0, w1 = _float32_g6(word.get("probability")), _centiseconds(word.get("start")), _centiseconds(word.get("end"))
            if p is None or w0 is None or w1 is None:
                return None
            token: dict[str, Any] = {"text": word["word"], "p": p}
            if w0 > -1 and w1 > -1:
                token["offsets"] = {"from": w0 * 10, "to": w1 * 10}
            tokens.append(token)
        segments.append({"offsets": {"from": t0 * 10, "to": t1 * 10}, "text": segment["text"], "tokens": tokens})
        srt.append(f"{i + 1}\n{_cli_timestamp(t0, True)} --> {_cli_timestamp(t1, True)}\n{segment['text']}\n\n")
        vtt.append(f"{_cli_timestamp(t0)} --> {_cli_timestamp(t1)}\n{segment['text']}\n\n")
    return {"result": {"language": code}, "transcription": segments}, "".join(srt), "".join(vtt)


class WhisperServer:
    """One whisper-server on the loopback with the model loaded, started once by a session's ``PRELOAD`` and asked
    once per call. It runs the same whisper.cpp build as whisper-cli (both targets of one build, render_cpu.sh) with
    the same model and thread count, and each request names ``WHISPER_FIELDS``."""

    START_S = 300

    def __init__(self, proc: subprocess.Popen, port: int) -> None:
        self.proc, self.port = proc, port
        import urllib.request  # noqa: PLC0415

        self._urllib = urllib.request
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # the loopback, never a proxy

    @classmethod
    def start(cls) -> "WhisperServer":
        import urllib.error  # noqa: PLC0415

        last = "it did not start"
        for _ in range(3):   # a port taken between the probe and the bind: another port
            port = _free_port()
            argv = [WHISPER_SERVER, "-m", _whisper_model(), "-t", _whisper_threads(), "-bs", "5", "-bo", "5", "-nlp",
                    "--host", "127.0.0.1", "--port", str(port)]
            print("$ " + " ".join(argv), flush=True)
            proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, preexec_fn=_parent_death_signal())
            server = cls(proc, port)
            deadline = time.monotonic() + cls.START_S
            while time.monotonic() < deadline and proc.poll() is None:
                try:
                    with server.opener.open(f"http://127.0.0.1:{port}/health", timeout=5) as answer:
                        if answer.status == 200:
                            return server
                except urllib.error.HTTPError as error:   # 503 while the model loads
                    last = f"health {error.code}"
                except (urllib.error.URLError, OSError) as error:
                    last = str(error)
                time.sleep(0.1)
            code = proc.poll()
            last = f"exit {code}" if code is not None else f"not ready in {cls.START_S} s ({last})"
            server.stop()
        fail(f"whisper-server did not start: {last}")

    def alive(self) -> bool:
        return self.proc.poll() is None

    def stop(self) -> None:
        if self.alive():
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()

    def transcribe(self, wav: str, language: str, base: Path) -> str | None:
        """Write ``base``.json, .srt and .vtt as whisper-cli writes them for ``wav`` and ``language`` and answer None;
        or write no files and answer why whisper-cli must hear the call instead: the server did not answer, or
        answered something the CLI would not have written the same way."""
        if not self.alive():
            return "whisper-server is not running"
        if language != "auto" and language not in WHISPER_LANGUAGES and language not in _WHISPER_CODES:
            return f"unknown language {language[:40]}"   # whisper-cli's own refusal, by running it
        fields = {**WHISPER_FIELDS, "language": language}
        audio = Path(wav).read_bytes()
        boundary = "render-" + os.urandom(16).hex()
        while boundary.encode() in audio:
            boundary = "render-" + os.urandom(16).hex()
        body = b"".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
                        for k, v in fields.items())
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="audio.wav"\r\n'
                 "Content-Type: audio/wav\r\n\r\n").encode() + audio + f"\r\n--{boundary}--\r\n".encode()
        request = self._urllib.Request(f"http://127.0.0.1:{self.port}/inference", data=body, method="POST",
                                       headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        print(f"$ POST whisper-server /inference ({len(audio)} bytes, language {language})", flush=True)
        try:
            with self.opener.open(request, timeout=3700) as answer:   # past the op's 3600 s wall: the call's wall rules
                made = served_files(json.loads(answer.read()))
        except (OSError, ValueError) as error:   # an HTTP error status, a lost connection or an unreadable answer
            return f"whisper-server did not answer ({str(error)[:300]})"
        if made is None:
            return "whisper-server's answer holds what whisper-cli would write otherwise"
        doc, srt, vtt = made
        write_new(base.with_suffix(".json"), json.dumps(doc))
        write_new(base.with_suffix(".srt"), srt.encode("utf-8"))
        write_new(base.with_suffix(".vtt"), vtt.encode("utf-8"))
        return None


def whisper_server() -> WhisperServer | None:
    """A transcribe session's warm state: one whisper-server, kept for the life of the process. An image baked before
    whisper-server was built has none: the session then keeps only the machine, and each call runs whisper-cli."""
    if not os.access(WHISPER_SERVER, os.X_OK):
        print(f"no {WHISPER_SERVER} in this image: each call runs whisper-cli", file=sys.stderr, flush=True)
        return None
    server = loaded(WHISPER_SERVED, WhisperServer.start)
    import atexit  # noqa: PLC0415

    atexit.register(server.stop)
    return server


#: The Runtime's report print flags: headless, no GPU, no header or footer, 15 s of virtual time, and every request
#: but the page's own (``serve_page``, on the loopback address, which Chrome never sends to a proxy) sent to a proxy
#: that does not exist, so the page loads only the worker's own files: every image, font and stylesheet it loads is an
#: input beside it, read over the page's own http address, and its scripts read no ``file:`` address.
PDF_FLAGS = ("--headless", "--disable-gpu", "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
             "--virtual-time-budget=15000", "--proxy-server=http://127.0.0.1:9")
#: Chrome's own sandbox needs kernel features a container does not give its processes, so in a render image (and only
#: there: ``in_image``) Chrome runs without it; on a native host it keeps its sandbox.
IMAGE_CHROME_FLAGS = ("--no-sandbox",)


def in_image() -> bool:
    """Whether this op runs in a render image: its ``IMAGE.json`` is there and names no native ``tools`` (a native
    host's record always does, ``toolchain``)."""
    record = _record()
    return isinstance(record, Mapping) and not isinstance(record.get("tools"), Mapping)


def as_root() -> bool:
    """Whether this process is root, to whom Chrome refuses its own sandbox ("No usable sandbox"): a native builder's
    smoke row runs its ops so (the render farm, 14 Dec 2026)."""
    return hasattr(os, "geteuid") and os.geteuid() == 0


def pdf_flags() -> tuple[str, ...]:
    """``PDF_FLAGS``, and ``IMAGE_CHROME_FLAGS`` in a render image, where the driver already contained the op (it
    names that in ``RENDER_OP_CONTAINED``: a container or a dropped user leaves Chrome no sandbox of its own), or as
    root, where Chrome has none to give."""
    contained = in_image() or os.environ.get("RENDER_OP_CONTAINED") == "1" or as_root()
    return (*PDF_FLAGS, *(IMAGE_CHROME_FLAGS if contained else ()))


def serve_page(root: Path) -> Any:
    """``root`` served read-only on ``http://127.0.0.1:<free port>/`` from a thread for one print (the server's
    ``shutdown`` ends it): the page's own folder as one http origin, so its fonts, modules and fetches of files beside
    it load without any ``file:`` access. A path that leaves ``root`` (through a link) is not found."""
    import functools  # noqa: PLC0415
    import http.server  # noqa: PLC0415
    import threading  # noqa: PLC0415

    real = root.resolve()

    class Page(http.server.SimpleHTTPRequestHandler):
        def send_head(self) -> Any:
            try:
                Path(self.translate_path(self.path)).resolve().relative_to(real)
            except (OSError, ValueError):
                self.send_error(404)
                return None
            return super().send_head()

        def log_message(self, *_args: Any) -> None:
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Page, directory=str(real)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def verb_pdf(spec: Mapping[str, Any]) -> None:
    """The page printed to ``out/page.pdf`` by the image's Chrome, headless, from the worker's own files only: the
    working folder served on the loopback address (``serve_page``) and the page opened there."""
    import urllib.parse  # noqa: PLC0415

    page = Path(spec["params"]["page"]).resolve()
    copy_vendor(page.parent)
    chrome = os.environ.get("CHROME") or "chrome-headless-shell"
    out = (OUT / "page.pdf").resolve()
    root = Path.cwd().resolve()
    if not page.is_relative_to(root):
        root = page.parent
    server = serve_page(root)
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/{urllib.parse.quote(page.relative_to(root).as_posix())}"
        run([chrome, *pdf_flags(), f"--user-data-dir={Path('.chrome').resolve()}", f"--print-to-pdf={out}", url])
    finally:
        server.shutdown()
        server.server_close()
    if not out.is_file() or out.read_bytes()[:5] != b"%PDF-":
        fail("Chrome printed no PDF: out/page.pdf is missing or not a PDF")


# -- image and vector -------------------------------------------------------------------------------------------

#: The libvips save options a quality sets, per format.
VIPS_QUALITY = {"jpeg": "Q", "webp": "Q", "avif": "Q"}
VIPS_SUFFIX = {"png": "png", "jpeg": "jpg", "webp": "webp", "avif": "avif", "tiff": "tif", "gif": "gif"}


def vips_argv(p: Mapping[str, Any], target: str | None = None) -> list[str]:
    """``vips copy`` for a plain conversion, ``vipsthumbnail`` when a size is asked for (absolute output, which
    vipsthumbnail otherwise writes beside its input). ``target`` replaces the call's output (a blur's staged copy)."""
    if target is None:
        target = vips_target(p)
    width, height = p.get("width"), p.get("height")
    if width is None and height is None:
        return [VIPS, "copy", p["image"], target]
    size = f"{width or ''}x{height or ''}"
    fit = p.get("fit", "contain")
    argv = [VIPSTHUMBNAIL, p["image"], "--size", size + ("!" if fit == "fill" else "")]
    if fit == "cover":
        argv += ["--smartcrop", "attention"]
    return argv + ["-o", target]


def vips_target(p: Mapping[str, Any]) -> str:
    """The call's one output, absolute, with the save options its quality sets."""
    fmt = p["format"]
    options = f"[{VIPS_QUALITY[fmt]}={p['quality']}]" if p.get("quality") is not None and fmt in VIPS_QUALITY else ""
    return str((OUT / f"image.{VIPS_SUFFIX[fmt]}").resolve()) + options


def verb_convert(spec: Mapping[str, Any]) -> None:
    """Convert and resample; with ``blur_sigma`` the resampled picture is staged in libvips' own format and
    ``vips gaussblur`` (a Gaussian of that sigma, in output pixels) writes the one output."""
    p = spec["params"]
    if p.get("quality") is not None and p["format"] not in VIPS_QUALITY:
        fail(f"quality applies to jpeg, webp and avif, not {p['format']}")
    if p.get("blur_sigma") is None:
        run(vips_argv(p))
        return
    staged = Path(".convert")
    staged.mkdir(exist_ok=True)
    copy = str((staged / "image.v").resolve())
    run(vips_argv(p, copy))
    run([VIPS, "gaussblur", copy, vips_target(p), jsfloat(p["blur_sigma"])])


def verb_trace(spec: Mapping[str, Any]) -> None:
    import vtracer  # noqa: PLC0415 - the gfx interpreter's

    p = spec["params"]
    keys = ("colormode", "mode", "filter_speckle", "color_precision", "layer_difference", "corner_threshold",
            "length_threshold", "splice_threshold", "path_precision")
    vtracer.convert_image_to_svg_py(p["image"], str(OUT / "trace.svg"), hierarchical="stacked",
                                    **{k: p[k] for k in keys if p.get(k) is not None})


def verb_cutout(spec: Mapping[str, Any]) -> None:
    from PIL import Image, ImageChops, ImageFilter, ImageOps  # noqa: PLC0415 - the gfx interpreter's

    p = spec["params"]
    image = Image.open(p["image"]).convert("RGBA")
    mask = Image.open(p["mask"]).convert("L")
    if mask.size != image.size:
        mask = mask.resize(image.size, Image.Resampling.LANCZOS)
    if p.get("invert"):
        mask = ImageOps.invert(mask)
    if p.get("feather"):
        mask = mask.filter(ImageFilter.GaussianBlur(float(p["feather"])))
    image.putalpha(ImageChops.multiply(image.getchannel("A"), mask))
    image.save(OUT / "cutout.png")


# -- image.sheet ------------------------------------------------------------------------------------------------

#: The sheet's ground, the edge round each picture and the label ink.
SHEET_GROUND, SHEET_EDGE, SHEET_INK = (255, 255, 255), (200, 200, 200), (17, 17, 17)
#: A label with a character in these ranges (CJK ideographs and symbols, kana, hangul, full- and half-width forms) sets
#: every label of the sheet in Noto Sans CJK Bold; the caption font, DejaVu Sans Bold, has no such glyphs.
SHEET_CJK = ((0x2E80, 0x9FFF), (0xA960, 0xA97F), (0xAC00, 0xD7FF), (0xF900, 0xFAFF), (0xFE30, 0xFE4F), (0xFF00, 0xFFEF),
             (0x20000, 0x3FFFF))
#: Emoji and pictographs, which neither label font draws: the builder refuses a label with one by name.
SHEET_EMOJI = (0x1F000, 0x1FAFF)
#: The label faces' units per em and the advance widths, in font units, of the characters labels mostly use (Basic
#: Latin, Latin-1, Latin Extended-A, the dashes, quotes, bullet and ellipsis, the euro and trade mark signs), each run
#: keyed by its first code point, a code point the face lacks left out. Made once with fontTools from the font files,
#: ``TTFont(path)["hmtx"][cmap[code]][0]`` for each code point the face's cmap maps: ``dejavu`` from DejaVu Sans Bold
#: 2.35 (matplotlib's copy; the image installs 2.37 from fonts-dejavu-core), ``noto-cjk`` from Noto Sans SC 2.004 pinned
#: at wght 700 with ``fontTools.varLib.instancer`` (the Bold of Noto Sans CJK SC, the face fontconfig names). In
#: ``noto-cjk`` a character in ``SHEET_CJK`` is 1 em: none of Noto Sans SC's 29492 there is wider. Any other
#: character outside a table counts as wide as the table's widest glyph (1.17 em, 1.01 em), so a label with one can be
#: refused though it would fit.
SHEET_FACES: dict[str, tuple[int, dict[int, tuple[int, ...]]]] = {
    "dejavu": (2048, {
        0x0020: (713, 934, 1067, 1716, 1425, 2052, 1786, 627, 936, 936, 1071, 1716, 778, 850, 778, 748, 1425, 1425,
                 1425, 1425, 1425, 1425, 1425, 1425, 1425, 1425, 819, 819, 1716, 1716, 1716, 1188, 2048, 1585, 1561,
                 1503, 1700, 1399, 1399, 1681, 1714, 762, 762, 1587, 1305, 2038, 1714, 1741, 1501, 1741, 1577, 1475,
                 1397, 1663, 1585, 2259, 1579, 1483, 1485, 936, 748, 936, 1716, 1024, 1024, 1382, 1466, 1214, 1466,
                 1389, 891, 1466, 1458, 702, 702, 1362, 702, 2134, 1458, 1407, 1466, 1466, 1010, 1219, 979, 1458,
                 1335, 1892, 1321, 1335, 1192, 1458, 748, 1458, 1716),
        0x00A0: (713, 934, 1425, 1425, 1303, 1425, 748, 1024, 1024, 2048, 1155, 1323, 1716, 850, 2048, 1024, 1024,
                 1716, 897, 897, 1024, 1507, 1303, 778, 1024, 897, 1155, 1323, 2120, 2120, 2120, 1188, 1585, 1585,
                 1585, 1585, 1585, 1585, 2222, 1503, 1399, 1399, 1399, 1399, 762, 762, 762, 762, 1716, 1714, 1741,
                 1741, 1741, 1741, 1741, 1716, 1741, 1663, 1663, 1663, 1663, 1483, 1511, 1473, 1382, 1382, 1382, 1382,
                 1382, 1382, 2146, 1214, 1389, 1389, 1389, 1389, 702, 702, 702, 702, 1407, 1458, 1407, 1407, 1407,
                 1407, 1407, 1716, 1407, 1458, 1458, 1458, 1458, 1335, 1466, 1335, 1585, 1382, 1585, 1382, 1585, 1382,
                 1503, 1214, 1503, 1214, 1503, 1214, 1503, 1214, 1700, 1466, 1716, 1466, 1399, 1389, 1399, 1389, 1399,
                 1389, 1399, 1389, 1399, 1389, 1681, 1466, 1681, 1466, 1681, 1466, 1681, 1466, 1714, 1458, 1994, 1618,
                 762, 702, 762, 702, 762, 702, 762, 702, 762, 702, 1524, 1404, 762, 702, 1587, 1362, 1362, 1305, 702,
                 1305, 702, 1305, 982, 1305, 1140, 1315, 760, 1714, 1458, 1714, 1458, 1714, 1458, 2013, 1714, 1458,
                 1741, 1407, 1741, 1407, 1741, 1407, 2390, 2241, 1577, 1010, 1577, 1010, 1577, 1010, 1475, 1219, 1475,
                 1219, 1475, 1219, 1475, 1219, 1397, 979, 1397, 979, 1397, 979, 1663, 1458, 1663, 1458, 1663, 1458,
                 1663, 1458, 1663, 1458, 1663, 1458, 2259, 1892, 1483, 1335, 1483, 1485, 1192, 1485, 1192, 1485, 1192,
                 891),
        0x2010: (850, 850, 1425, 1024, 2048, 2048, 1024, 1024, 778, 778, 778, 778, 1346, 1346, 1346, 1346, 1024, 1024,
                 1309, 1309, 682, 1366, 2048, 713),
        0x20AC: (1425,),
        0x2122: (2048,),
    }),
    "noto-cjk": (1000, {
        0x0020: (227, 370, 574, 590, 590, 963, 740, 325, 378, 378, 507, 590, 325, 370, 325, 387, 590, 590, 590, 590,
                 590, 590, 590, 590, 590, 590, 325, 325, 590, 590, 590, 514, 1007, 641, 681, 656, 714, 615, 585, 717,
                 757, 330, 568, 686, 578, 853, 749, 770, 667, 770, 682, 624, 625, 748, 619, 915, 627, 580, 613, 378,
                 387, 378, 590, 567, 626, 591, 644, 527, 644, 581, 372, 597, 640, 304, 306, 604, 315, 964, 641, 626,
                 644, 644, 437, 495, 421, 637, 576, 863, 562, 574, 511, 378, 296, 378, 590),
        0x00A0: (227, 370, 590, 590, 590, 590, 296, 1000, 626, 849, 403, 529, 590, 370, 513, 626, 404, 1000, 424, 424,
                 626, 664, 1000, 1000, 626, 424, 420, 529, 909, 948, 921, 514, 641, 641, 641, 641, 641, 641, 951, 656,
                 615, 615, 615, 615, 330, 330, 330, 330, 742, 749, 770, 770, 770, 770, 770, 1000, 770, 748, 748, 748,
                 748, 580, 690, 700, 591, 591, 591, 591, 591, 591, 891, 527, 581, 581, 581, 581, 304, 304, 304, 304,
                 630, 641, 626, 626, 626, 626, 626, 1000, 626, 637, 637, 637, 637, 574, 644, 574, 641, 591, 641, 591),
        0x0110: (742, 644, 615, 581),
        0x011A: (615, 581),
        0x0128: (330, 304, 330, 304),
        0x0143: (749, 641),
        0x0147: (749, 641),
        0x014C: (770, 626, 770, 626),
        0x0152: (981, 938),
        0x0168: (748, 637, 748, 637, 748, 637),
        0x2010: (1000, 370, 544, 544, 908, 1000, 1000),
        0x2018: (1000, 1000, 325),
        0x201C: (1000, 1000, 574),
        0x2020: (1000, 1000, 1000),
        0x2025: (1000, 1000, 1000),
        0x20AC: (590,),
        0x2122: (760,),
    }),
}
#: A lowercase label the refusal counts against: how many of its characters two lines hold is "about" a label's room.
SHEET_SAMPLE = ("shot 12: the duck lands on the pond, looks up at the rain and sees a lighthouse far off in the fog, "
                "then swims to the reeds at dawn")


def sheet_label_cjk(text: str) -> bool:
    """Whether ``text`` has a character in ``SHEET_CJK``."""
    return any(low <= ord(ch) <= high for ch in text for low, high in SHEET_CJK)


def sheet_label_face(labels: Sequence[str]) -> str:
    """``noto-cjk`` when any label has a Chinese, Japanese or Korean character (every label is then set in it), else
    ``dejavu``."""
    return "noto-cjk" if any(sheet_label_cjk(label) for label in labels if label) else "dejavu"


def sheet_label_size(cell: int) -> int:
    """The labels' type size in px under a cell ``cell`` px wide."""
    return max(10, round(cell / 19.7))


def sheet_label_measure(face: str, size: int) -> Callable[[str], float]:
    """Text's width in px in ``face`` at ``size`` px from ``SHEET_FACES``, at least as wide as Pillow lays it out
    either way it may: FreeType scales each advance from font units to 1/64 px, and where it hints, rounds that to a
    whole pixel (hinted BASIC layout rounds; RAQM, which the runner uses, and the build machine do not). Each glyph counts the larger of the two, so
    the measure is never narrower than Pillow's and less than a pixel a glyph wider.
    Kerning is left out: in these faces it narrows most pairs it touches and widens a few by at most 0.07 em."""
    upem, runs = SHEET_FACES[face]
    units = {start + k: width for start, run in runs.items() for k, width in enumerate(run)}
    widest, cjk = max(units.values()), face == "noto-cjk"
    scale = (size * 64 * 65536 + upem // 2) // upem             # FreeType's 16.16 scale from font units to 1/64 px
    advances: dict[str, float] = {}

    def advance(ch: str) -> float:
        if ch not in advances:
            scaled = (upem if cjk and sheet_label_cjk(ch) else units.get(ord(ch), widest)) * scale
            frac = (scaled + 0x8000) >> 16                          # FreeType's 1/64-px advance (FT_MulFix rounds)
            advances[ch] = max(frac, (frac + 32) // 64 * 64) / 64   # or that advance hinted to a whole pixel
        return advances[ch]

    return lambda text: sum(advance(ch) for ch in text)


def sheet_label_lines(text: str, width: float, measure: Callable[[str], float], lines: int = 2) -> list[str]:
    """``text`` in at most ``lines`` lines no wider than ``width`` as ``measure`` reads them (``sheet_label_whole``),
    and when it cannot fit whole, the lines filled to the edge with the last one ending in an ellipsis."""
    whole = sheet_label_whole(text, width, measure, lines)
    if whole is not None:
        return whole
    out, rest = sheet_label_fill(text.split(), width, measure, lines - 1, True)
    last = " ".join(rest)
    return out + [last[:sheet_fit("", last, "…", width, measure)].rstrip() + "…"]


def sheet_label_whole(text: str, width: float, measure: Callable[[str], float], lines: int = 2) -> list[str] | None:
    """``text`` whole in at most ``lines`` lines, each filled before the next, or None when it cannot fit: wrapped at
    spaces, and a word wider than a line (a long name) or with Chinese, Japanese or Korean in it (which may break
    between any two characters) broken where the line is full. When that takes more lines than there are, every word
    breaks where the line is full, so a label that fits the lines by its characters is never cut."""
    words = text.split()
    for anywhere in (False, True):
        out, rest = sheet_label_fill(words, width, measure, lines - 1, anywhere)
        last = " ".join(rest)
        if measure(last) <= width:
            return (out + [last]) if last else out
    return None


def sheet_label_excess(text: str, width: float, measure: Callable[[str], float], lines: int = 2) -> int:
    """How many characters to cut from the end of ``text``, its spaces run together, for it to fit ``lines`` lines
    whole: 0 when it fits."""
    flat = " ".join(text.split())
    if sheet_label_whole(flat, width, measure, lines) is not None:
        return 0
    return len(flat) - sheet_most(len(flat), lambda k: sheet_label_whole(flat[:k], width, measure, lines) is not None)


def sheet_label_room(face: str, cell: int) -> tuple[int, int]:
    """About how many characters a label's two lines hold under a cell ``cell`` px wide in ``face``: of lowercase text
    (``SHEET_SAMPLE``), and Chinese, Japanese or Korean ones (each exactly the type size wide in ``noto-cjk``)."""
    size = sheet_label_size(cell)
    measure = sheet_label_measure(face, size)
    flat = " ".join(SHEET_SAMPLE.split())
    return len(flat) - sheet_label_excess(flat, cell, measure), 2 * (cell // size)


def sheet_label_fill(words: Sequence[str], width: float, measure: Callable[[str], float], count: int,
                     anywhere: bool) -> tuple[list[str], list[str]]:
    """At most ``count`` lines of ``words``, each filled before the next, and the words left over. A word that does not
    fit the rest of a line starts the next one, unless it breaks (``anywhere``, wider than a line, or with Chinese,
    Japanese or Korean in it): then the line takes as much of it as fits."""
    left, out = list(words), []
    while left and len(out) < count:
        line = ""
        while left:
            head, word = (f"{line} " if line else ""), left[0]
            if measure(head + word) <= width:
                line = head + word
                left.pop(0)
                continue
            if anywhere or measure(word) > width or sheet_label_cjk(word):
                keep = sheet_fit(head, word, "", width, measure)
                if keep:
                    line, left[0] = head + word[:keep], word[keep:]
            break
        out.append(line)
    return out, left


def sheet_fit(head: str, text: str, tail: str, width: float, measure: Callable[[str], float]) -> int:
    """The most characters of ``text`` that fit ``width`` between ``head`` and ``tail``."""
    return sheet_most(len(text), lambda k: measure(head + text[:k] + tail) <= width)


def sheet_most(count: int, fits: Callable[[int], bool]) -> int:
    """The largest ``k`` from 0 to ``count`` for which ``fits(k)``, ``fits`` holding up to some ``k`` and not after."""
    low, high = 0, count
    while low < high:
        middle = (low + high + 1) // 2
        if fits(middle):
            low = middle
        else:
            high = middle - 1
    return low


def sheet_label_font(face: str, size: int) -> Any:
    """The labels' font at ``size``: the caption font, or for ``noto-cjk`` Noto Sans CJK Bold where fontconfig names it
    (else the caption font still: a missing glyph draws as a box, never a failed sheet)."""
    from PIL import ImageFont  # noqa: PLC0415 - the gfx interpreter's

    path, index = TOOLS.get("caption-font"), 0
    if face == "noto-cjk":
        try:
            found = subprocess.run(["fc-match", "-f", "%{file}\n%{index}", "Noto Sans CJK SC:style=Bold"],
                                   capture_output=True, text=True, timeout=20, check=True).stdout.split("\n")
            if "NotoSansCJK" in found[0] or "NotoSerifCJK" in found[0]:
                path, index = found[0], int(found[1] or 0)
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            pass
    return ImageFont.truetype(path, size, index=index) if (path and Path(path).is_file()) else ImageFont.load_default(size)


def sheet_picture(name: str, cell: int) -> Any:
    """One picture for the sheet, upright and RGB, at most ``cell`` wide (each lands exactly ``cell`` wide, so
    nothing larger is kept in memory): transparency, a transparent colour key included, on the sheet's ground; a
    16-bit grey scaled to 8 bits rather than clipped, its colour key kept. A file Pillow cannot read, or one past its
    decompression-bomb limit, fails by name."""
    from PIL import Image, ImageChops, ImageOps, UnidentifiedImageError  # noqa: PLC0415 - the gfx interpreter's

    try:
        with Image.open(name) as opened:
            opened.draft("RGB", (cell * 2, cell * 8))       # JPEG decodes at a smaller scale when it can
            picture = ImageOps.exif_transpose(opened)
            if picture.mode in ("I", "I;16", "I;16B", "I;16L", "I;16N"):
                wide, key = picture.convert("I"), picture.info.get("transparency")
                picture = wide.point(lambda value: value * (1 / 256)).convert("L")
                picture.info.pop("transparency", None)      # a 16-bit key, read below: no 8-bit grey matches it
                if isinstance(key, int):                    # clear exactly where the 16-bit grey is the key
                    above = wide.point(lambda value: (value - key) * 255).convert("L")
                    below = wide.point(lambda value: (key - value) * 255).convert("L")
                    picture.putalpha(ImageChops.lighter(above, below))
            if picture.mode in ("RGBA", "LA", "P", "PA") or "transparency" in picture.info:
                picture = picture.convert("RGBA")
                picture = Image.alpha_composite(Image.new("RGBA", picture.size, SHEET_GROUND + (255,)), picture)
            picture = picture.convert("RGB")
            if picture.width > cell:
                picture.thumbnail((cell, max(1, round(cell * picture.height / picture.width))), Image.LANCZOS,
                                  reducing_gap=3.0)
            return picture
    except Image.DecompressionBombError:
        fail(f"params.images: {name} is past the {2 * (Image.MAX_IMAGE_PIXELS or 0)} pixels a picture this op reads: "
             f"scale it down first (image.convert)")
    except (UnidentifiedImageError, OSError, SyntaxError) as error:
        fail(f"params.images: {name} is not a picture this op reads (png, jpeg, webp, bmp, gif, tiff): "
             f"{type(error).__name__}")


def verb_sheet(spec: Mapping[str, Any]) -> None:
    """``image.sheet``: each picture fitted whole into one cell of the same box (the cell's width, the tallest
    picture's shape), centred, a thin grey edge round it, its label under it; in pairs mode each pair (before, after)
    side by side with a wider gap between pairs and rows. out/sheet.<png|jpg> and out/sheet.json with every cell's box
    and picture box, and ``label_cut`` true for a label that did not fit its two lines. The width and a label too long
    for its lines were refused before the run (``ops_tools.sheet_width``, ``ops_tools.refuse_sheet_labels`` laying the
    labels out with this file's ``sheet_label_whole`` on the font tables); the height fails here by name. A label is
    laid out here with the larger of the tables' width and the font's own, so a line never runs past its cell."""
    from PIL import Image, ImageDraw  # noqa: PLC0415 - the gfx interpreter's

    p = spec["params"]
    names, labels = list(p["images"]), list(p.get("labels") or [])
    pairs = p.get("mode") == "pairs"
    cell = int(p.get("cell", 256))
    columns = sheet_columns(len(names), p.get("columns"), pairs)
    gap = max(4, cell // 32)
    pair_gap = 2 * gap if pairs else 0
    row_gap = gap * 3 if pairs else gap
    pictures = [sheet_picture(name, cell) for name in names]
    tallest = max(picture.height / picture.width for picture in pictures)
    box_h = max(1, round(cell * tallest))
    size, face = sheet_label_size(cell), sheet_label_face(labels)
    font, tables = sheet_label_font(face, size), sheet_label_measure(face, size)

    def measure(text: str) -> float:
        return max(tables(text), font.getlength(text))

    line_h = round(size * 1.3)
    label_h = (2 * line_h + gap) if labels else 0
    rows = -(-len(pictures) // columns)
    width = columns * cell + (columns + 1) * gap + (columns // 2 - 1) * pair_gap
    height = 2 * gap + rows * (box_h + label_h) + (rows - 1) * row_gap
    if max(width, height) > int(spec["side_max"]):
        fail(f"the sheet would be {width} x {height} px, past {spec['side_max']} px a side: fewer pictures a sheet, "
             f"a smaller cell or more columns")
    sheet = Image.new("RGB", (width, height), SHEET_GROUND)
    draw = ImageDraw.Draw(sheet)
    cells = []
    for index, picture in enumerate(pictures):
        row, column = divmod(index, columns)
        x = gap + column * (cell + gap) + (column // 2) * pair_gap
        y = gap + row * (box_h + label_h + row_gap)
        scale = min(cell / picture.width, box_h / picture.height)
        fitted = (max(1, round(picture.width * scale)), max(1, round(picture.height * scale)))
        px, py = x + (cell - fitted[0]) // 2, y + (box_h - fitted[1]) // 2
        shown = picture if fitted == picture.size else picture.resize(fitted, Image.LANCZOS, reducing_gap=3.0)
        sheet.paste(shown, (px, py))
        draw.rectangle((px - 1, py - 1, px + fitted[0], py + fitted[1]), outline=SHEET_EDGE)
        label = labels[index] if labels else None
        whole = sheet_label_whole(label, cell, measure) if label else []
        for number, line in enumerate(whole if whole is not None else sheet_label_lines(label or "", cell, measure)):
            draw.text((x, y + box_h + gap // 2 + number * line_h), line, font=font, fill=SHEET_INK)
        cells.append({"index": index, "input": names[index], "label": label, "label_cut": whole is None,
                      "box": [x, y, cell, box_h + label_h], "picture": [px, py, fitted[0], fitted[1]]})
    jpeg = p.get("format") == "jpeg"
    sheet.save(OUT / ("sheet.jpg" if jpeg else "sheet.png"), **({"quality": 90} if jpeg else {"compress_level": 6}))
    (OUT / "sheet.json").write_text(json.dumps({
        "width": width, "height": height, "columns": columns, "rows": rows,
        "cell": {"width": cell, "height": box_h + label_h}, "cells": cells}, indent=1) + "\n")


def sheet_columns(count: int, asked: Any, pairs: bool) -> int:
    """The sheet's columns: as asked, else 8 (4 in pairs mode: two pairs a row), never more than the pictures."""
    return min(count, int(asked or (4 if pairs else 8)))


# -- frames -----------------------------------------------------------------------------------------------------

def duration_s(path: str) -> float:
    text = capture_output([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", path])
    try:
        value = float(json.loads(text)["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        fail(f"{path} has no readable duration")
    if not math.isfinite(value) or value <= 0:
        fail(f"{path} has no duration")
    return value


def frame_times(duration: float, count: int, start: float = 0.0, span: float | None = None) -> list[float]:
    """``count`` times spread evenly over ``[start, start + span)``, each in the middle of its share."""
    end = duration if span is None else min(duration, start + span)
    if end <= start:
        fail(f"the window starting at {start} s is past the video's {duration} s")
    step = (end - start) / count
    return [round(start + (k + 0.5) * step, 3) for k in range(count)]


def frame_shown_at(source: str, at: float, scale: list[str], quality: list[str], target: Path) -> None:
    """The picture on screen at ``at`` when no frame starts at or after it: the last frame, which began before ``at``
    and lasts past it. An exact seek drops every frame that starts before its time, so a time inside the last frame's
    span (0.5 s of a one-frame 1 fps capture, whose file lasts 1 s) read nothing (doors run 2, 11-21). Decoding from
    the keyframe at or before ``at`` to the end and keeping the last picture (``-update 1``) writes that frame."""
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-noaccurate_seek", "-ss", jsfloat(at),
         "-i", source, "-map", "0:v:0", *(["-vf", scale[0]] if scale else []), *quality, "-update", "1", str(target)])


def verb_frames(spec: Mapping[str, Any]) -> None:
    p = spec["params"]
    source, ext = spec["source"], "jpg" if p.get("format") == "jpeg" else "png"
    room = spec["room"] - (1 if p.get("sheet") else 0)
    scale = [f"scale={p['width']}:-2"] if p.get("width") else []
    quality = ["-q:v", "2"] if ext == "jpg" else []
    if p.get("count") is not None or p.get("times") is not None:
        wanted = int(p["count"]) if p.get("count") is not None else len(p["times"])
        if wanted > room:
            fail(f"{wanted} frames do not fit the call's {room} output slots")
        duration = duration_s(source)
        if p.get("times") is not None:
            times = [float(at) for at in p["times"]]
            if late := [at for at in times if at >= duration]:
                fail(f"the time {jsfloat(late[0])} s is past the video's {duration} s")
        else:
            times = frame_times(duration, wanted, float(p.get("start", 0)), p.get("duration"))
        for k, at in enumerate(times, start=1):
            target = OUT / f"frame_{k:04d}.{ext}"
            run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-ss", jsfloat(at), "-i", source,
                 "-frames:v", "1", *(["-vf", scale[0]] if scale else []), *quality, str(target)])
            if not target.is_file():
                frame_shown_at(source, at, scale, quality, target)
    else:
        window = [*(["-ss", jsfloat(p["start"])] if p.get("start") is not None else [])]
        limit = [*(["-t", jsfloat(p["duration"])] if p.get("duration") is not None else [])]
        run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *window, "-i", source, *limit,
             "-vf", ",".join([f"fps=1/{jsfloat(p['every_s'])}", *scale]), "-frames:v", str(room), *quality,
             str(OUT / f"frame_%04d.{ext}")])
    frames = sorted(OUT.glob(f"frame_*.{ext}"))
    if not frames:
        fail("no frame was read from the video")
    if p.get("sheet"):
        columns = int(p.get("columns", min(6, len(frames))))
        rows = -(-len(frames) // columns)
        run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-framerate", "1", "-i",
             str(OUT / f"frame_%04d.{ext}"), "-vf", f"tile={columns}x{rows}:padding=4:margin=4", "-frames:v", "1",
             *quality, str(OUT / f"sheet.{ext}")])


# -- media.evidence ---------------------------------------------------------------------------------------------

def media_measure():
    """``media_measure.py`` beside this file, loaded by path: ``-I`` keeps this file's folder off ``sys.path``."""
    import importlib.util  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("media_measure", Path(__file__).with_name("media_measure.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def media_verify():
    """``media_verify.py`` beside this file, loaded by path: it decides the verdict and reads no file itself."""
    import importlib.util  # noqa: PLC0415

    spec = importlib.util.spec_from_file_location("media_verify", Path(__file__).with_name("media_verify.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def evidence_probe(source: str) -> tuple[dict, float, list[str]]:
    """ffprobe's format and streams, the duration, and the stream types in order."""
    doc = json.loads(capture_output([FFPROBE, "-v", "error", "-show_format", "-show_streams", "-of", "json", source]))
    try:
        duration = float(doc["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        fail("MEDIA_SOURCE_DURATION_REQUIRED: the source has no readable duration")
    if not math.isfinite(duration) or duration <= 0:
        fail("MEDIA_SOURCE_DURATION_REQUIRED: the source has no duration")
    return doc, duration, [str(s.get("codec_type")) for s in doc.get("streams") or []]


def evidence_window(p: Mapping[str, Any], duration: float) -> tuple[float, float]:
    """The window the call reads, checked against the source: the Runtime's MEDIA_TIME_INVALID rules."""
    start = float(p.get("start", 0))
    if p.get("end") is not None and float(p["end"]) > duration + 0.05:
        fail(f"MEDIA_TIME_INVALID: the window ends at {p['end']} s, past the source's {duration} s")
    end = min(float(p["end"]), duration) if p.get("end") is not None else duration
    if start >= end:
        fail(f"MEDIA_TIME_INVALID: the window starts at {start} s, at or past its end {end} s")
    if p.get("max_seconds") is not None and end - start > float(p["max_seconds"]):
        fail(f"WINDOW_TOO_LONG: the window is {round(end - start, 3)} s, past params.max_seconds {p['max_seconds']}")
    for left, right in p.get("dense") or ():
        if right > end - start:
            fail(f"MEDIA_TIME_INVALID: the dense window [{left}, {right}] ends past the window's {round(end - start, 6)} s")
    return start, end


def evidence_frames(mm, p: Mapping[str, Any], source: str, start: float, end: float) -> tuple[dict, dict]:
    """One decode of the window's pictures; returns the cuts and measure documents and writes ``out/frames.tar``."""
    import tarfile  # noqa: PLC0415

    dense = [list(w) for w in p.get("dense") or ()]
    mode = p.get("mode", "video")
    if mode == "video" and mm.frame_budget(start, end, dense) > mm.MAX_FRAMES:
        fail(f"MEDIA_FRAME_CAPACITY_EXCEEDED: the window holds more than {mm.MAX_FRAMES} frames")
    graph, outputs, kinds = mm.video_recipe(start, end, dense) if mode == "video" else mm.dense_recipe(start, dense)
    Path(mm.PRINT_DIR).mkdir(exist_ok=True)
    for kind in kinds:
        Path("frames", kind).mkdir(parents=True, exist_ok=True)
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-copyts", "-start_at_zero", "-i", source,
         "-filter_complex", graph, *outputs])
    prints = {name: Path(mm.PRINT_DIR, f"{name}.txt").read_text()
              for name in (["video"] if mode == "video" else []) + kinds}
    try:
        groups = [(kind, mm.read_times(prints[kind]), sorted(Path("frames", kind).glob("*.png"))) for kind in kinds]
        if mode == "video":
            mm.read_times(prints["video"])
    except ValueError as error:
        fail(f"{error}: FFmpeg printed frame times the evidence cannot read")
    fresh(OUT / "frames.tar")
    with tarfile.open(OUT / "frames.tar", "w", format=tarfile.PAX_FORMAT) as tar:
        def add(name: str, data: bytes) -> None:
            info = tarfile.TarInfo(name)
            info.size, info.mtime, info.mode, info.uid, info.gid = len(data), 0, 0o644, 0, 0
            tar.addfile(info, io.BytesIO(data))

        try:
            measured = mm.measure_frames(groups, add)
        except ValueError as error:
            fail(str(error))
    times = {kind: group[1] for kind, group in zip(kinds, groups)}
    cuts = {"schema": "render.media_evidence.cuts.v1", "mode": mode,
            "window": {"start_seconds": start, "end_seconds": end}, "dense": dense,
            "scene_threshold": mm.SCENE_THRESHOLD, "regular_rate": mm.REGULAR_RATE, "dense_rate": mm.DENSE_RATE,
            "prints": {name: text for name, text in prints.items() if name != "measure"},
            **({"scene_seconds": times["scene"], "regular_seconds": times["regular"]} if mode == "video" else {})}
    measure = {"schema": "render.media_evidence.measure.v1", "jpeg_quality": mm.JPEG_QUALITY,
               "frame_max_side": mm.FRAME_MAX_SIDE, "thumb_width": mm.GRAY_THUMB_WIDTH, **measured}
    if mode == "video":
        measure["pairs_print"] = Path(mm.PRINT_DIR, "measure.txt").read_text()
    return cuts, measure


def evidence_audio(mm, p: Mapping[str, Any], source: str, start: float, end: float, streams: list[str],
                   room: int) -> dict:
    """The window's first audio stream as canonical WAV windows in ``out/audio/``, or why there is none."""
    folder = OUT / "audio"
    folder.mkdir(exist_ok=True)
    if "audio" not in streams:
        return {"schema": "render.media_evidence.audio.v1", "status": "absent",
                "reason": "the source has no audio stream", "streams": streams}
    Path(mm.PRINT_DIR).mkdir(exist_ok=True)
    Path(".evidence").mkdir(exist_ok=True)
    whole = Path(".evidence/audio.wav")
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-copyts", "-start_at_zero", "-i", source,
         "-filter_complex", mm.audio_recipe(start, end), "-map", "[window0]", "-map_metadata", "-1",
         "-c:a", "pcm_s16le", "-f", "wav", str(whole)])
    samples = int(p.get("audio_window_samples", mm.AUDIO_WINDOW_SAMPLES))
    try:
        windows = mm.split_audio(whole, folder, samples)
    except ValueError as error:
        fail(str(error))
    if len(windows) > min(mm.MAX_AUDIO_WINDOWS, room):
        fail(f"MEDIA_FILE_TOO_LARGE: {len(windows)} audio windows do not fit the call's {room} audio slots")
    whole.unlink()
    return {"schema": "render.media_evidence.audio.v1", "status": "measured", "sample_rate": mm.AUDIO_RATE,
            "channels": 1, "sample_width": 2, "total_samples": sum(w["end_sample"] - w["start_sample"] for w in windows),
            "print": Path(mm.PRINT_DIR, "audio.txt").read_text(), "windows": windows}


def verb_evidence(spec: Mapping[str, Any]) -> None:
    """``media.evidence``: probe, then the pictures (modes video and dense) and the sound (modes video and audio)."""
    mm = media_measure()
    p, source = spec["params"], spec["source"]
    mode = p.get("mode", "video")
    doc, duration, streams = evidence_probe(source)
    start, end = evidence_window(p, duration)
    write = lambda name, value: write_new(OUT / name, mm.dumps(value))  # noqa: E731
    write("probe.json", {"schema": "render.media_evidence.probe.v1", "ffprobe": doc, "duration_seconds": duration,
                         "video": "video" in streams, "audio": "audio" in streams})
    if mode != "audio":
        if "video" not in streams:
            fail("SOURCE_VIDEO_REQUIRED: the source has no video stream")
        cuts, measure = evidence_frames(mm, p, source, start, end)
        write("cuts.json", cuts)
        write("measure.json", measure)
    if mode != "dense":
        audio = evidence_audio(mm, p, source, start, end, streams, spec["room"] - len(outputs()) - 1)
        write("audio/audio.json", audio)
    check_room(spec["room"])


# -- media.concat -----------------------------------------------------------------------------------------------

#: The face every caption is drawn in (fonts-dejavu-core), and each text's size and place on the picture: the caption
#: low, above the platform's own furniture, and the call to action below it, last and largest.
CAPTION_FONT = TOOLS.get("caption-font")
CAPTION_TEXT = (("caption", 54, "h-text_h-260"), ("cta", 64, "h-text_h-140"))
CONCAT_AUDIO = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
#: An image without libx264 writes the cut as VP9 and Opus in WebM; Opus runs at 48 kHz, so the audio is made 48 kHz.
CONCAT_AUDIO_OPUS = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
#: VP9's CRF when the call names none (``ops_media.DEFAULT_CRF``); a named crf is the encoder's own scale.
CONCAT_VP9_CRF = 32


def stream_facts(source: str) -> tuple[float, list[str]]:
    doc = json.loads(capture_output([FFPROBE, "-v", "error", "-show_format", "-show_streams", "-of", "json", source]))
    try:
        duration = float(doc["format"]["duration"])
    except (KeyError, TypeError, ValueError):
        duration = math.nan
    return duration, [str(s.get("codec_type")) for s in doc.get("streams") or []]


def drawtext(index: int, key: str, text: str, size: int, y: str) -> str:
    """One text drawn from a file the runner writes, so no character of it reaches FFmpeg's three parsers;
    ``expansion=none`` keeps a percent sign data and a line feed starts a new line."""
    folder = Path(".concat")
    folder.mkdir(exist_ok=True)
    path = folder / f"{index:02d}-{key}.txt"
    write_new(path, text)
    return (f"drawtext=fontfile={CAPTION_FONT}:expansion=none:textfile={path.as_posix()}:fontcolor=white:"
            f"fontsize={size}:box=1:boxcolor=black@0.55:boxborderw=18:x=(w-text_w)/2:y={y}")


def verb_concat(spec: Mapping[str, Any]) -> None:
    """``media.concat``: each clip trimmed inside the graph, scaled only down and padded to the frame, its texts drawn,
    its audio made one layout (silence for a clip with none), then joined and encoded with x264 at ``crf``: on an image
    without libx264, VP9 at ``crf`` (default 32) and Opus at 48 kHz into ``out/output.webm``."""
    p = spec["params"]
    c = carries()
    x264 = has_x264(c)
    layout, rate = (CONCAT_AUDIO, 44100) if x264 else (CONCAT_AUDIO_OPUS, 48000)
    width, height = int(p.get("width", 1080)), int(p.get("height", 1920))
    facts = {clip["input"]: stream_facts(clip["input"]) for clip in p["clips"]}
    video, audio = [], []
    for index, clip in enumerate(p["clips"]):
        begin = max(0.0, float(clip.get("in_s") or 0.0))
        length = float(clip["out_s"]) - begin if clip.get("out_s") is not None else 0.0
        duration, streams = facts[clip["input"]]
        if "video" not in streams:
            fail(f"clip {index} ({clip['input']}) has no video stream")
        cut = f"trim=start={begin:.3f}" + (f":duration={length:.3f}" if length > 0 else "")
        keep = f"atrim=start={begin:.3f}" + (f":duration={length:.3f}" if length > 0 else "")
        texts = [drawtext(index, key, str(clip[key]).strip(), size, y) for key, size, y in CAPTION_TEXT
                 if str(clip.get(key) or "").strip()]
        video.append(f"[{index}:v]{cut},setpts=PTS-STARTPTS,"
                     f"scale=w='min({width},iw)':h='min({height},ih)':force_original_aspect_ratio=decrease,"
                     f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
                     + (f",fps={jsfloat(p['fps']).removesuffix('.0')}" if p.get("fps") is not None else "")
                     + "".join("," + t for t in texts) + f"[v{index}]")
        if "audio" in streams:
            audio.append(f"[{index}:a]{keep},asetpts=PTS-STARTPTS,{layout}[a{index}]")
        else:
            silent = length if length > 0 else duration - begin
            if not math.isfinite(silent) or silent <= 0:
                fail(f"clip {index} ({clip['input']}) has no audio and no readable length to fill with silence")
            audio.append(f"anullsrc=r={rate}:cl=stereo,atrim=duration={silent:.3f},{layout}[a{index}]")
    count = len(p["clips"])
    labels = "".join(f"[v{i}][a{i}]" for i in range(count))
    graph = ";".join(video) + ";" + ";".join(audio) + ";" + labels + f"concat=n={count}:v=1:a=1[outv][outa]"
    inputs = [arg for clip in p["clips"] for arg in ("-i", clip["input"])]
    if x264:
        NOTES["video_encoder"] = "libx264"
        run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph,
             "-map", "[outv]", "-map", "[outa]", "-c:v", "libx264", "-preset", "medium", "-crf", str(int(p.get("crf", 18))),
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "96k", "-ar", "44100",
             "out/output.mp4"])
        return
    NOTES["video_encoder"] = encoder_for("vp9", c)
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", graph,
         "-map", "[outv]", "-map", "[outa]", "-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", "2", "-row-mt", "1",
         "-crf", str(int(p.get("crf", CONCAT_VP9_CRF))), "-b:v", "0", "-pix_fmt", "yuv420p", "-c:a", "libopus",
         "-b:a", "96k", "-ar", "48000", "out/output.webm"])


# -- ML ---------------------------------------------------------------------------------------------------------

def offline_torch():
    """PyTorch on every core, the Hugging Face libraries offline, their caches in the worker's temp folder."""
    cache = Path(os.environ.get("TMPDIR", "/tmp")) / "hf"
    os.environ.update({"HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "HF_HOME": str(cache),
                       "TOKENIZERS_PARALLELISM": "false"})
    import torch  # noqa: PLC0415 - the ml interpreter's

    torch.set_num_threads(os.cpu_count() or 4)
    return torch


#: The models this process has loaded, by name: kept for the life of the process (``serve``'s whole session).
LOADED: dict[str, Any] = {}
#: What the current call's verb says about how it ran (``verb_transcribe``: which program heard it), emptied before
#: each session request and sent back as its answer's ``notes``; it never changes an output.
NOTES: dict[str, Any] = {}


def loaded(name: str, load: Callable[[], Any]) -> Any:
    """The model ``name``, loaded once per process."""
    if name not in LOADED:
        LOADED[name] = load()
    return LOADED[name]


def rembg_session(model: str) -> Any:
    os.environ["U2NET_HOME"] = str(REMBG_HOME)
    os.environ["OMP_NUM_THREADS"] = str(os.cpu_count() or 4)

    def load() -> Any:
        import onnxruntime as ort  # noqa: PLC0415 - the ml interpreter's
        from rembg import new_session  # noqa: PLC0415 - the ml interpreter's

        # Without the arena and memory patterns ONNX Runtime frees between nodes: full BiRefNet at 1024 px peaked
        # at 7.8 GiB with them and was killed on the XL worker (bake 11-12).
        opts = ort.SessionOptions()
        opts.enable_cpu_mem_arena = False
        opts.enable_mem_pattern = False
        return new_session(model, sess_opts=opts, providers=["CPUExecutionProvider"])

    return loaded(f"rembg:{model}", load)


def torch_device() -> str:
    """The GPU when this machine has one and this interpreter's PyTorch can use it, else the CPU."""
    return "cuda" if offline_torch().cuda.is_available() else "cpu"


def dino() -> tuple[Any, Any]:
    """Grounding DINO tiny: ``(processor, model)``."""
    offline_torch()

    def load() -> tuple[Any, Any]:
        from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor  # noqa: PLC0415

        model = AutoModelForZeroShotObjectDetection.from_pretrained(DINO_DIR).eval()
        return AutoProcessor.from_pretrained(DINO_DIR), model

    return loaded("grounding-dino-tiny", load)


def sam_image() -> tuple[Any, Any]:
    """SAM 2.1 small for images: ``(processor, model)``."""
    offline_torch()

    def load() -> tuple[Any, Any]:
        from transformers import Sam2Model, Sam2Processor  # noqa: PLC0415

        return Sam2Processor.from_pretrained(SAM_DIR), Sam2Model.from_pretrained(SAM_DIR).eval()

    return loaded("sam2.1-small", load)


def sam_video() -> tuple[Any, Any]:
    """SAM 2.1 small for video: ``(processor, model)``."""
    offline_torch()

    def load() -> tuple[Any, Any]:
        from transformers import Sam2VideoModel, Sam2VideoProcessor  # noqa: PLC0415

        return Sam2VideoProcessor.from_pretrained(SAM_DIR), Sam2VideoModel.from_pretrained(SAM_DIR).to(torch_device()).eval()

    return loaded("sam2.1-small-video", load)


def verb_rembg(spec: Mapping[str, Any]) -> None:
    from PIL import Image  # noqa: PLC0415
    from rembg import remove  # noqa: PLC0415 - the ml interpreter's

    p = spec["params"]
    session = rembg_session(p.get("model", "birefnet-general"))
    cutout = remove(Image.open(p["image"]).convert("RGB"), session=session, alpha_matting=bool(p.get("alpha_matting")),
                    post_process_mask=True)
    cutout.save(OUT / "cutout.png")
    cutout.getchannel("A").save(OUT / "mask.png")


def detect_boxes(image, labels: list[str], box_threshold: float, text_threshold: float) -> list[dict]:
    """Grounding DINO tiny: ``[{label, score, box}]``, best first, boxes in pixels ``[x1, y1, x2, y2]``."""
    torch = offline_torch()
    processor, model = dino()
    inputs = processor(images=image, text=[[label.strip() for label in labels]], return_tensors="pt")
    with torch.inference_mode():
        result = model(**inputs)
    found = processor.post_process_grounded_object_detection(
        result, inputs.input_ids, threshold=box_threshold, text_threshold=text_threshold,
        target_sizes=[image.size[::-1]])[0]
    rows = [{"label": str(label), "score": round(float(score), 4), "box": [round(float(v), 1) for v in box]}
            for box, score, label in zip(found["boxes"], found["scores"], found["text_labels"])]
    return sorted(rows, key=lambda row: -row["score"])


def thresholds(p: Mapping[str, Any]) -> tuple[float, float]:
    return float(p.get("box_threshold", 0.35)), float(p.get("text_threshold", 0.25))


def verb_detect(spec: Mapping[str, Any]) -> None:
    from PIL import Image, ImageDraw  # noqa: PLC0415

    p = spec["params"]
    image = Image.open(p["image"]).convert("RGB")
    rows = detect_boxes(image, p["labels"], *thresholds(p))
    write_new(OUT / "detections.json", json.dumps({"image": p["image"], "size": list(image.size),
                                                     "detections": rows}, indent=1))
    draw = ImageDraw.Draw(image)
    for row in rows:
        draw.rectangle(row["box"], outline=(255, 64, 32), width=max(2, image.width // 400))
        draw.text((row["box"][0] + 4, row["box"][1] + 4), f"{row['label']} {row['score']:.2f}", fill=(255, 64, 32))
    image.save(OUT / "annotated.png")


def prompt_objects(p: Mapping[str, Any], image, limit: int, scale: float = 1.0) -> list[dict]:
    """The objects to segment: from ``labels`` through Grounding DINO, or from the prompts file, at most ``limit``.
    Each is ``{label}`` with a ``box``, with ``points`` and ``point_labels``, or with both. The file's numbers are the
    source's pixels; ``scale`` is ``image``'s size over the source's."""
    if p.get("labels"):
        found = detect_boxes(image, p["labels"], *thresholds(p))[:limit]
        if not found:
            fail("Grounding DINO found none of the labels: lower box_threshold or name the objects differently")
        return [{"label": row["label"], "score": row["score"], "box": row["box"]} for row in found]
    try:
        objects = json.loads(Path(p["prompts"]).read_text())["objects"]
    except (OSError, ValueError, KeyError, TypeError):
        fail('the prompts file is {"objects": [{"box": [x1, y1, x2, y2]} or {"points": [[x, y]], "point_labels": [1]}]}')
    def numbers(values: Any, count: int) -> bool:
        return (isinstance(values, list) and len(values) == count
                and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values))

    chosen = []
    for k, obj in enumerate(objects[:limit]):
        obj = obj if isinstance(obj, dict) else {}
        box, points = obj.get("box"), obj.get("points")
        if box is None and points is None:
            fail(f"object {k + 1} has neither a box [x1, y1, x2, y2] nor points [[x, y], ...]")
        one: dict = {"label": str(obj.get("label", f"object {k + 1}"))}
        if box is not None:
            if not numbers(box, 4):
                fail(f"object {k + 1}: box is [x1, y1, x2, y2]")
            one["box"] = [float(v) * scale for v in box]
        if points is not None:
            if not (isinstance(points, list) and points and all(numbers(pt, 2) for pt in points)):
                fail(f"object {k + 1}: points is [[x, y], ...]")
            marks = obj.get("point_labels", [1] * len(points))
            if not (isinstance(marks, list) and len(marks) == len(points) and all(m in (0, 1) for m in marks)):
                fail(f"object {k + 1}: point_labels lists 1 (keep) or 0 (exclude) for each point")
            one.update(points=[[float(x) * scale, float(y) * scale] for x, y in points], point_labels=marks)
        chosen.append(one)
    if not chosen:
        fail("the prompts file lists no object")
    return chosen


def sam_inputs(obj: Mapping[str, Any]) -> dict:
    """One object's prompt in the SAM 2 processor's nesting: (image, object, point, xy) and (image, box, xyxy)."""
    told: dict = {"input_boxes": [[obj["box"]]]} if "box" in obj else {}
    if "points" in obj:
        told.update(input_points=[[obj["points"]]], input_labels=[[obj["point_labels"]]])
    return told


def verb_segment(spec: Mapping[str, Any]) -> None:
    from PIL import Image  # noqa: PLC0415

    p = spec["params"]
    image = Image.open(p["image"]).convert("RGB")
    objects = prompt_objects(p, image, int(p.get("max_objects", 8)))
    torch = offline_torch()
    processor, model = sam_image()
    rgba = image.convert("RGBA")
    rows = []
    for k, obj in enumerate(objects, start=1):
        inputs = processor(images=image, **sam_inputs(obj), return_tensors="pt")
        with torch.inference_mode():
            result = model(**inputs, multimask_output=False)
        mask = processor.post_process_masks(result.pred_masks.cpu(), inputs["original_sizes"])[0][0, 0]
        mask_image = Image.fromarray(mask.numpy().astype("uint8") * 255)   # a 2-D uint8 array is mode L
        mask_image.save(OUT / f"mask_{k:02d}.png")
        cut = rgba.copy()
        cut.putalpha(mask_image)
        cut.save(OUT / f"object_{k:02d}.png")
        rows.append({"index": k, **obj, "iou_score": round(float(result.iou_scores.flatten()[0]), 4),
                     "area_px": int(mask.sum()), "bbox": list(mask_image.getbbox() or ()),
                     "mask": f"out/mask_{k:02d}.png", "object": f"out/object_{k:02d}.png"})
    write_new(OUT / "objects.json", json.dumps({"image": p["image"], "size": list(image.size), "objects": rows},
                                                 indent=1))


def video_rate(path: str) -> str:
    text = capture_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                           "-of", "json", path])
    rate = (json.loads(text).get("streams") or [{}])[0].get("avg_frame_rate", "0/0")
    num, _, den = rate.partition("/")
    if not (num.isdigit() and den.isdigit() and int(num) > 0 and int(den) > 0):
        fail(f"{path} has no readable frame rate")
    return rate


def verb_video_segment(spec: Mapping[str, Any]) -> None:
    from PIL import Image  # noqa: PLC0415

    p = spec["params"]
    c = carries()
    source, work = p["video"], Path(".vseg")
    (work / "frames").mkdir(parents=True, exist_ok=True)
    rate, limit = video_rate(source), int(p.get("max_frames", 120))
    side = VIDEO_SEGMENT_SIDE
    run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", source, "-map", "0:v:0", "-fps_mode",
         "passthrough", "-frames:v", str(limit),
         "-vf", f"scale=w='min({side},iw)':h='min({side},ih)':force_original_aspect_ratio=decrease:force_divisible_by=2",
         str(work / "frames" / "%05d.png")])
    paths = sorted((work / "frames").glob("*.png"))
    if not paths:
        fail("no frame was read from the video")
    first = int(p.get("frame", 0))
    if first >= len(paths):
        fail(f"params.frame {first} is past the {len(paths)} frames read")
    frames = [Image.open(path).convert("RGB") for path in paths]
    shown = json.loads(capture_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "stream=width,height", "-of", "json", source]))["streams"][0]
    # the long side, because a turned phone clip is read upright; a box or a point is in the clip's own pixels
    scale = min(1.0, side / max(int(shown["width"]), int(shown["height"])))
    objects = prompt_objects(p, frames[first], int(p.get("max_objects", 4)), scale)
    torch = offline_torch()
    processor, model = sam_video()
    session = processor.init_video_session(video=frames, inference_device=torch_device(), dtype=torch.float32)
    height, width = frames[0].height, frames[0].width
    masks: dict[int, Any] = {}
    passes = [False, True] if first > 0 else [False]
    with torch.inference_mode():
        for k, obj in enumerate(objects, start=1):
            processor.add_inputs_to_inference_session(inference_session=session, frame_idx=first, obj_ids=k,
                                                      **sam_inputs(obj))
            # Each add sets the session's newly prompted objects to its own ids only (transformers 5.22,
            # obj_with_new_inputs = obj_ids), so the object is run on its frame now, before the next one is added: an
            # object left waiting is taken for a tracked one with no memory ("maskmem_features ... cannot be empty").
            model(inference_session=session, frame_idx=first)
        for reverse in passes:   # forward from the prompted frame, then back to frame 0 when it is not the first
            # The prompted frame is named: transformers finds it only from a frame already inferred, and none is
            # before the first pass ("Cannot determine the starting frame index").
            steps = model.propagate_in_video_iterator(session, start_frame_idx=first, reverse=reverse)
            for result in steps:
                found = processor.post_process_masks([result.pred_masks], original_sizes=[[height, width]],
                                                     binarize=False)[0]
                masks[int(result.frame_idx)] = (found[:, 0] > 0).cpu().numpy()
    rows = []
    for k, obj in enumerate(objects, start=1):
        folder = work / f"mask_{k:02d}"
        folder.mkdir(exist_ok=True)
        area = 0
        for index in range(len(paths)):
            plane = masks.get(index)
            data = (plane[k - 1].astype("uint8") * 255) if plane is not None else None
            image = Image.fromarray(data) if data is not None else Image.new("L", (width, height), 0)
            area += int((data > 0).sum()) if data is not None else 0
            image.save(folder / f"{index + 1:05d}.png")
        mask = f"mask_{k:02d}.{video_ext(c)}"
        run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-framerate", rate, "-i",
             str(folder / "%05d.png"), *(["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"] if has_x264(c) else
                                         ["-c:v", encoder_for("vp9", c), "-pix_fmt", "yuv420p", "-crf", "18", "-b:v", "0"]),
             str(OUT / mask)])
        run([FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-framerate", rate, "-i",
             str(work / "frames" / "%05d.png"), "-framerate", rate, "-i", str(folder / "%05d.png"), "-filter_complex",
             "[1:v]format=gray[m];[0:v][m]alphamerge,format=yuva420p", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
             "-b:v", "0", "-crf", "30", "-auto-alt-ref", "0", str(OUT / f"cutout_{k:02d}.webm")])
        rows.append({"index": k, **obj, "frames": len(paths), "mean_area_px": round(area / len(paths), 1),
                     "mask": f"out/{mask}", "cutout": f"out/cutout_{k:02d}.webm"})
    write_new(OUT / "objects.json", json.dumps({"video": source, "frame": first, "frames": len(paths),
                                                 "size": [width, height], "frame_rate": rate, "objects": rows}, indent=1))


# -- identity: video.face_replace, audio.voice_convert, audio.clean ------------------------------------------------
# Each verb runs one module beside this file (``face_replace.py``, ``voice_convert.py``, ``dialogue_clean.py``), which
# holds the op's whole method and its own contract test; the verb only names the image's tools and models, strips the
# ``media`` choice every call may carry, and turns the module's refusal into the verb's ``TOOL_FAILED`` line.

#: The modules loaded beside this file, by file name: once a process.
BESIDE: dict[str, Any] = {}


def _beside(path: Path) -> Any:
    """The module at ``path``, loaded by path once a process: ``-I`` keeps this file's folder off ``sys.path``."""
    import importlib.util  # noqa: PLC0415

    if path.name not in BESIDE:
        spec = importlib.util.spec_from_file_location(path.stem, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        BESIDE[path.name] = module
    return BESIDE[path.name]


def face_replace_module():
    return _beside(Path(__file__).with_name("face_replace.py"))


def voice_convert_module():
    """``voice_convert.py``, with this file's folder on ``sys.path`` for the model code it vendors (``openvoice_lite/``
    beside it), since ``-I`` puts no folder there."""
    folder = str(Path(__file__).resolve().parent)
    if folder not in sys.path:
        sys.path.append(folder)
    return _beside(Path(__file__).with_name("voice_convert.py"))


def dialogue_clean_module():
    return _beside(Path(__file__).with_name("dialogue_clean.py"))


def media_match_module():
    return _beside(Path(__file__).with_name("media_match.py"))


def verb_region_fix(verb: str) -> Callable[[Mapping[str, Any]], None]:
    """``video_region_fix.py``'s ``verb`` on the CPU image (``video.inpaint``): the shared whole-clip helper with a
    model the image already carries."""
    def go(spec: Mapping[str, Any]) -> None:
        fix = _beside(Path(__file__).with_name("video_region_fix.py"))
        if MODELS is None:
            refuse_in_image("this image names no models folder")
        try:
            fix.run(verb, {"params": own_params(spec), "ffmpeg": FFMPEG, "ffprobe": FFPROBE, "models": str(MODELS),
                           "codec": default_video(carries())})
        except fix.FixAbsent as absent:
            refuse_in_image(str(absent))
        except fix.FixFailure as failure:
            fail(str(failure))
    return go


def voice_direction_module():
    return _beside(Path(__file__).with_name("voice_direction.py"))


def verb_voice(name: str) -> Callable[[Mapping[str, Any]], None]:
    """``voice_direction.py``'s ``verb_<name>`` (``audio.line_check``, ``.dialogue_time``, ``.voice_consistency``,
    ``.adr``): its outputs and ``out/metrics.json``, whose score and verdict go in the notes."""
    def go(spec: Mapping[str, Any]) -> None:
        vd = voice_direction_module()
        if MODELS is None:
            refuse_in_image("this image names no models folder")
        tools = {"ffmpeg": FFMPEG, "ffprobe": FFPROBE, "whisper": WHISPER, "models": str(MODELS)}
        try:
            getattr(vd, f"verb_{name}")({"params": own_params(spec), "inputs": list(spec.get("inputs") or []),
                                         "tools": tools, "codec": default_video(carries())})
        except vd.DialogueAbsent as absent:
            refuse_in_image(str(absent))
        except vd.DialogueFailure as failure:
            fail(str(failure))
        doc = json.loads((OUT / "metrics.json").read_text())
        NOTES["score"] = doc["score"]
        NOTES["verdict"] = doc["verdict"]
    return go


def story_module():
    return _beside(Path(__file__).with_name("story.py"))


def play_module():
    return _beside(Path(__file__).with_name("play.py"))


def _story_tools() -> dict[str, Any]:
    return {name: TOOLS.get(name) for name in ("node", "inkjs", "godot", "hyperframes")}


def verb_story_compile(spec: Mapping[str, Any]) -> None:
    """``story.py``'s ``story.compile``: its files under ``out/`` and ``out/metrics.json``, whose score and verdict go
    in the notes."""
    sm = story_module()
    try:
        doc = sm.verb_story_compile({"params": own_params(spec), "inputs": list(spec.get("inputs") or []),
                                     "tools": _story_tools()})
    except sm.StoryFailure as failure:
        fail(str(failure))
    NOTES["score"] = doc["score"]
    NOTES["verdict"] = doc["verdict"]


#: interactive.play's engines whose drivers only an image's own bake proves: each is refused ``NOT_IN_IMAGE`` on an
#: image whose recipe smoke did not pass its case (``images/render_cpu.sh``'s smoke reads this list).
BAKE_PROVEN_ENGINES = ("web", "godot")


def play_engines_proven(record: Any, trial: bool = False) -> set[str]:
    """The engines of ``BAKE_PROVEN_ENGINES`` this image may run: each whose ``interactive.play`` case passed in the
    record's ``versions.tool_ops`` (the bake's smoke report). It fails closed: no record, an unreadable one, or one
    without that report allows none. ``trial`` (``RENDER_PLAY_TRIAL=1``, which only the bake's own smoke sets) allows
    them all: that run is the trial the report records."""
    if trial:
        return set(BAKE_PROVEN_ENGINES)
    if not isinstance(record, Mapping):
        return set()
    versions = record.get("versions") if isinstance(record.get("versions"), Mapping) else {}
    rows = versions.get("tool_ops") if isinstance(versions.get("tool_ops"), list) else []
    cases = [row for row in rows if isinstance(row, Mapping) and row.get("op") == "interactive.play"
             and isinstance(row.get("params"), Mapping) and row["params"].get("engine") in BAKE_PROVEN_ENGINES
             and not row.get("skipped")]
    ok = [row.get("exit") == 0 and not row.get("missing") and not row.get("first_run_failed")
          and row.get("verdict") == "pass" for row in cases]
    # An engine with several cases (the web game and the web page) is proven only when every one of them passed.
    return ({row["params"]["engine"] for row, good in zip(cases, ok) if good}
            - {row["params"]["engine"] for row, good in zip(cases, ok) if not good})


def material_module():
    return _beside(Path(__file__).with_name("material.py"))


def verb_material_synth(spec: Mapping[str, Any]) -> None:
    """``material.py``'s ``material.synth``: the maps, ``material.json``, the Blender helper and ``out/metrics.json``,
    whose score and verdict go in the notes."""
    mm = material_module()
    try:
        doc = mm.verb_material_synth({"params": own_params(spec), "inputs": list(spec.get("inputs") or [])})
    except mm.MaterialFailure as failure:
        fail(str(failure))
    NOTES["score"] = doc["score"]
    NOTES["verdict"] = doc["verdict"]


def verb_interactive_play(spec: Mapping[str, Any]) -> None:
    """``play.py``'s ``interactive.play``: ``out/play.json``, ``out/play_log.jsonl`` and ``out/metrics.json``, whose
    score and verdict go in the notes. An engine the image lacks, or a web or Godot engine its bake did not prove
    (``play_engines_proven``), refuses the call as not in the image."""
    pm = play_module()
    params = own_params(spec)
    try:
        engine = pm.engine_of(str(params.get("project") or ""), params.get("engine"))
    except pm.PlayFailure:
        engine = None
    if engine in BAKE_PROVEN_ENGINES and engine not in play_engines_proven(
            _record(), os.environ.get("RENDER_PLAY_TRIAL") == "1"):
        refuse_in_image(f"interactive.play's {engine} engine did not pass this image's bake: an image whose recipe "
                        f"smoke passes its {engine} case runs it")
    try:
        doc = pm.verb_interactive_play({"params": own_params(spec), "inputs": list(spec.get("inputs") or []),
                                        "tools": _story_tools()})
    except pm.PlayAbsent as absent:
        refuse_in_image(str(absent))
    except (pm.PlayFailure, pm.sm.StoryFailure) as failure:
        fail(str(failure))
    NOTES["score"] = doc["score"]
    NOTES["verdict"] = doc["verdict"]


def measure_module():
    return _beside(Path(__file__).with_name("measure.py"))


#: PE-Core S16-384 (Apache-2.0, open_clip's ``timm/PE-Core-S-16-384`` files), ``measure.text_match``'s model.
PE_CORE = "pe-core-s16-384"


def pe_core() -> Any:
    """PE-Core loaded once: ``(model, tokenizer, device)`` from the image's folder, offline, on the GPU when PyTorch
    sees one (the hosted ML set's machines) and the CPU otherwise."""
    def load() -> Any:
        torch = offline_torch()
        root = (MODELS or Path("/opt/tools/models")) / PE_CORE
        if not (root / "open_clip_model.safetensors").is_file():
            refuse_in_image(f"this image has no PE-Core weights ({PE_CORE}) for measure.text_match")
        try:
            import open_clip  # noqa: PLC0415 - the ml interpreter's
        except ImportError:
            refuse_in_image("this image has no open_clip for measure.text_match")
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model, _, _ = open_clip.create_model_and_transforms(f"local-dir:{root}")
        model.eval().to(device)
        return model, open_clip.get_tokenizer(f"local-dir:{root}"), device
    return loaded("pe-core", load)


class PeCoreEncoder:
    """``measure.text_match``'s encoder: unit image and text embeddings and the model's logit scale. Frames come as
    RGB bytes already squashed to ``size`` x ``size`` (PE-Core's own preprocessing), normalised here by mean and
    standard deviation 0.5."""
    model = "PE-Core-S-16-384"
    size = 384

    def __init__(self) -> None:
        self.net, self.tokenizer, self.device = pe_core()
        self.scale = float(self.net.logit_scale.exp())

    def images(self, frames: list[bytes], size: tuple[int, int]) -> list[list[float]]:
        torch = offline_torch()
        w, h = size
        x = torch.frombuffer(bytearray(b"".join(frames)), dtype=torch.uint8).view(len(frames), h, w, 3)
        x = (x.permute(0, 3, 1, 2).float() / 255.0 - 0.5) / 0.5
        with torch.inference_mode():
            return self.net.encode_image(x.to(self.device), normalize=True).float().cpu().tolist()

    def texts(self, texts: list[str]) -> list[list[float]]:
        torch = offline_torch()
        with torch.inference_mode():
            return self.net.encode_text(self.tokenizer(texts).to(self.device), normalize=True).float().cpu().tolist()


#: LAION CLAP larger_clap_general (Apache-2.0), its weights stripped to fp16 at bake time (``images/render_ml.sh``),
#: ``measure.audio_match``'s model.
CLAP = "clap-general-fp16"


def clap() -> Any:
    """CLAP loaded once: ``(model, processor, device, dtype)`` from the image's folder, offline, in fp16 on the GPU
    when PyTorch sees one (the hosted ML set's machines) and in fp32 on the CPU otherwise."""
    def load() -> Any:
        torch = offline_torch()
        root = (MODELS or Path("/opt/tools/models")) / CLAP
        if not (root / "model.safetensors").is_file():
            refuse_in_image(f"this image has no CLAP weights ({CLAP}) for measure.audio_match")
        try:
            from transformers import ClapModel, ClapProcessor  # noqa: PLC0415 - the ml interpreter's
        except ImportError:
            refuse_in_image("this image has no transformers CLAP for measure.audio_match")
        device = "cuda" if torch.cuda.is_available() else "cpu"
        dtype = torch.float16 if device == "cuda" else torch.float32
        model = ClapModel.from_pretrained(str(root)).to(device=device, dtype=dtype).eval()
        return model, ClapProcessor.from_pretrained(str(root)), device, dtype
    return loaded("clap", load)


def _features(out: Any) -> Any:
    """``get_*_features``' embeddings: a tensor (transformers 4) or the output's pooled projection (transformers 5)."""
    import torch  # noqa: PLC0415 - the ml interpreter's
    return out if isinstance(out, torch.Tensor) else out.pooler_output


class ClapEncoder:
    """``measure.audio_match``'s encoder: unit embeddings of 10 s windows of 48 kHz mono float samples (shorter ones
    repeat-padded by CLAP's own feature extractor) and of texts, and the model's logit scale."""
    model = "LAION CLAP larger_clap_general (fp16)"
    rate = 48000
    window_s = 10.0
    batch = 16

    def __init__(self) -> None:
        self.net, self.processor, self.device, self.dtype = clap()
        self.scale = float(self.net.logit_scale_a.exp())

    def audio(self, windows: list[bytes]) -> list[list[float]]:
        import numpy as np  # noqa: PLC0415 - the ml interpreter's
        torch = offline_torch()
        found: list[list[float]] = []
        for k in range(0, len(windows), self.batch):
            arrays = [np.frombuffer(w, dtype="<f4").astype(np.float32) if w else np.zeros(self.rate // 10, np.float32)
                      for w in windows[k:k + self.batch]]
            f = self.processor.feature_extractor(arrays, sampling_rate=self.rate, return_tensors="pt")
            extra = {"is_longer": f["is_longer"].to(self.device)} if "is_longer" in f else {}
            with torch.inference_mode():
                e = _features(self.net.get_audio_features(input_features=f["input_features"].to(self.device, self.dtype), **extra))
            found.extend(torch.nn.functional.normalize(e.float(), dim=-1).cpu().tolist())
        return found

    def texts(self, texts: list[str]) -> list[list[float]]:
        torch = offline_torch()
        tokens = self.processor.tokenizer(texts, padding=True, return_tensors="pt")
        with torch.inference_mode():
            e = _features(self.net.get_text_features(**{k: v.to(self.device) for k, v in tokens.items()}))
        return torch.nn.functional.normalize(e.float(), dim=-1).cpu().tolist()


#: ``measure.visual``'s learned lanes' weights, under the image's models folder (``images/render_cpu.sh``): LPIPS v0.1's
#: linear heads (BSD-2-Clause) on torchvision's AlexNet (BSD-3-Clause), and DINOv2 ViT-S/14 (Apache-2.0).
LPIPS_ALEX, LPIPS_LIN, DINOV2 = "lpips-alex/alexnet-owt-7be5be79.pth", "lpips-alex/alex.pth", "dinov2-small"
#: LPIPS v0.1's input scaling (``lpips.ScalingLayer``) and the AlexNet ReLUs it reads (``features`` indices).
LPIPS_SHIFT, LPIPS_SCALE, LPIPS_TAPS = (-0.030, -0.088, -0.188), (0.458, 0.448, 0.450), (1, 4, 7, 9, 11)
#: AlexNet's features shrink a side under this to nothing: a smaller frame is scaled up for LPIPS alone.
LPIPS_MIN_SIDE = 64


class PerceptualModels:
    """``measure.visual``'s ``lpips`` and ``dino`` lanes: each frame pair's reading, every pair in one batch, on the GPU
    when PyTorch sees one and the CPU otherwise. Nothing loads until a lane asks, so a call without them pays nothing.

    LPIPS is v0.1 on AlexNet (Zhang et al. 2018, richzhang/PerceptualSimilarity): frames in [-1, 1], shifted and scaled,
    five ReLU maps each unit-normalised over channels, their squared difference weighted by the learned linear head,
    averaged over the map and summed; 0 is the same picture. DINO is the cosine of DINOv2 ViT-S/14's pooled embedding
    (its layer-normed class token) of each frame at 224 x 224 with ImageNet's mean and deviation; 1 is the same look."""

    def lpips(self, reference: list[bytes], candidate: list[bytes], size: tuple[int, int]) -> list[float]:
        torch = offline_torch()
        net, lins, device = loaded("lpips-alex", self._lpips)
        shift = torch.tensor(LPIPS_SHIFT, device=device).view(1, 3, 1, 1)
        scale = torch.tensor(LPIPS_SCALE, device=device).view(1, 3, 1, 1)
        found: list[float] = []
        for k in range(0, len(reference), 16):
            a, b = (self._batch(torch, frames[k:k + 16], size, device) for frames in (reference, candidate))
            if min(a.shape[-2:]) < LPIPS_MIN_SIDE:
                grow = LPIPS_MIN_SIDE / min(a.shape[-2:])
                a, b = (torch.nn.functional.interpolate(x, scale_factor=grow, mode="bilinear", align_corners=False)
                        for x in (a, b))
            a, b = ((x * 2 - 1 - shift) / scale for x in (a, b))
            total = torch.zeros(a.shape[0], device=device)
            with torch.inference_mode():
                for k_tap, (fa, fb) in enumerate(zip(self._taps(net, a), self._taps(net, b))):
                    fa = fa / (fa.pow(2).sum(1, keepdim=True).sqrt() + 1e-10)
                    fb = fb / (fb.pow(2).sum(1, keepdim=True).sqrt() + 1e-10)
                    total += ((fa - fb).pow(2) * lins[k_tap]).sum(1).mean((1, 2))
            found.extend(float(v) for v in total.cpu())
        return found

    def dino(self, reference: list[bytes], candidate: list[bytes], size: tuple[int, int]) -> list[float]:
        torch = offline_torch()
        net, device = loaded("dinov2-small", self._dino)
        mean = torch.tensor((0.485, 0.456, 0.406), device=device).view(1, 3, 1, 1)
        std = torch.tensor((0.229, 0.224, 0.225), device=device).view(1, 3, 1, 1)
        found: list[float] = []
        for k in range(0, len(reference), 16):
            pair = []
            for frames in (reference, candidate):
                x = torch.nn.functional.interpolate(self._batch(torch, frames[k:k + 16], size, device), size=(224, 224),
                                                    mode="bicubic", align_corners=False).clamp(0, 1)
                with torch.inference_mode():
                    pair.append(net(pixel_values=(x - mean) / std).pooler_output.float())
            found.extend(float(v) for v in torch.nn.functional.cosine_similarity(pair[0], pair[1], dim=-1).cpu())
        return found

    @staticmethod
    def _batch(torch: Any, frames: list[bytes], size: tuple[int, int], device: str) -> Any:
        w, h = size
        x = torch.frombuffer(bytearray(b"".join(frames)), dtype=torch.uint8).view(len(frames), h, w, 3)
        return (x.permute(0, 3, 1, 2).float() / 255.0).to(device)

    @staticmethod
    def _taps(net: Any, x: Any) -> list[Any]:
        taps = []
        for k, layer in enumerate(net):
            x = layer(x)
            if k in LPIPS_TAPS:
                taps.append(x)
            if k == LPIPS_TAPS[-1]:
                break
        return taps

    @staticmethod
    def _lpips() -> Any:
        torch = offline_torch()
        root = MODELS or Path("/opt/tools/models")
        if not (root / LPIPS_ALEX).is_file() or not (root / LPIPS_LIN).is_file():
            refuse_in_image("this image has no LPIPS weights (lpips-alex) for measure.visual's lpips lane")
        from torchvision.models import alexnet  # noqa: PLC0415 - the ml interpreter's
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = alexnet()
        model.load_state_dict(torch.load(root / LPIPS_ALEX, map_location="cpu", weights_only=True))
        heads = torch.load(root / LPIPS_LIN, map_location="cpu", weights_only=True)
        lins = [heads[f"lin{k}.model.1.weight"].view(1, -1, 1, 1).to(device) for k in range(len(LPIPS_TAPS))]
        return model.features.eval().to(device), lins, device

    @staticmethod
    def _dino() -> Any:
        torch = offline_torch()
        root = (MODELS or Path("/opt/tools/models")) / DINOV2
        if not (root / "model.safetensors").is_file():
            refuse_in_image(f"this image has no DINOv2 weights ({DINOV2}) for measure.visual's dino lane")
        from transformers import Dinov2Model  # noqa: PLC0415 - the ml interpreter's
        device = "cuda" if torch.cuda.is_available() else "cpu"
        return Dinov2Model.from_pretrained(str(root), local_files_only=True).eval().to(device), device


def verb_measure(op: str) -> Callable[[Mapping[str, Any]], None]:
    """``measure.py``'s ``op`` (``measure.replay``, ``.motion``, ``.cuts``, ``.layout``, ``.visual``, ``.text_match``,
    ``.audio_match``): ``out/metrics.json``, and its copy and step events in the op's own folder (``RENDER_OP_RUN``) for
    the call's run record. ``measure.text_match`` also gets PE-Core (``PeCoreEncoder``), ``measure.audio_match`` CLAP
    (``ClapEncoder``), ``measure.visual`` LPIPS and DINOv2 (``PerceptualModels``, loaded only by a lane that asks)."""
    def go(spec: Mapping[str, Any]) -> None:
        mm = measure_module()
        tools: dict[str, Any] = {"ffmpeg": FFMPEG, "ffprobe": FFPROBE, "caption-font": TOOLS.get("caption-font")}
        if op == "measure.text_match":
            tools["text_encoder"] = PeCoreEncoder()
        if op == "measure.audio_match":
            tools["audio_encoder"] = ClapEncoder()
        if op == "measure.visual":
            tools["perceptual"] = PerceptualModels()
        try:
            doc = mm.run(op, spec, tools, os.environ.get("RENDER_OP_RUN"))
        except mm.MeasureFailure as failure:
            text = str(failure)
            if text.startswith("NOT_IN_IMAGE "):
                refuse_in_image(text.partition(" ")[2])
            fail(text)
        NOTES["score"] = doc["score"]
        NOTES["verdict"] = doc["verdict"]
    return go


def sound_music_module():
    return _beside(Path(__file__).with_name("sound_music.py"))


def verb_sound(verb: str) -> Callable[[Mapping[str, Any]], None]:
    """``sound_music.py``'s ``verb``: cues, MIDI regions, a render, a Pd patch, a resample or a measure, with the
    image's FFmpeg, FluidSynth, sfizz_render, Pd and instruments by their record names; a measure's score and verdict
    go in ``NOTES``, as the ``measure.*`` ops' do."""
    def go(spec: Mapping[str, Any]) -> None:
        sm = sound_music_module()
        try:
            report = sm.run_verb(verb, spec, {k: v for k, v in TOOLS.items() if v})
        except sm.SoundAbsent as absent:
            refuse_in_image(str(absent))
        except sm.SoundRefusal as refusal:
            raise ToolRefusal("BAD_REQUEST", str(refusal)[:500]) from None
        except (RuntimeError, subprocess.TimeoutExpired, OSError, ValueError) as failure:
            fail(f"{type(failure).__name__}: {str(failure)[:400]}")
        if verb in ("sound_measure", "sound_design", "foley_events", "mix_build", "sound_spatial", "score_from_cuts"):
            NOTES["score"] = report["score"]
            NOTES["verdict"] = report["verdict"]
    return go


def verb_beside(filename: str, function: str) -> Callable[[Mapping[str, Any]], None]:
    """A verb whose code is its own file beside this one (``music_read.py``): ``function(params, tools)`` writes under
    ``out/`` and returns the call's notes. The file's ``Absent`` is the image's lack (``NOT_IN_IMAGE``), its
    ``Refusal`` a call that cannot be run as asked, its ``Failure`` an input that gave no answer worth using."""
    def go(spec: Mapping[str, Any]) -> None:
        module = _beside(Path(__file__).with_name(filename))
        try:
            notes = getattr(module, function)(own_params(spec), {k: v for k, v in TOOLS.items() if v})
        except module.Absent as absent:
            refuse_in_image(str(absent))
        except module.Refusal as refusal:
            raise ToolRefusal("BAD_REQUEST", str(refusal)[:500]) from None
        except module.Failure as failure:
            fail(str(failure)[:500])
        NOTES.update(notes or {})
    return go


def verb_people(filename: str, function: str) -> Callable[[Mapping[str, Any]], None]:
    """A people verb whose weights are pulled on demand (``voice_clone.py``, ``portrait_speak.py``): as
    ``verb_beside``, and the file's ``WeightsMissing`` is the plain refusal ``WEIGHTS_NOT_MIRRORED:<set>``."""
    def go(spec: Mapping[str, Any]) -> None:
        module = _beside(Path(__file__).with_name(filename))
        try:
            notes = getattr(module, function)(own_params(spec), {k: v for k, v in TOOLS.items() if v})
        except module.Absent as absent:
            refuse_in_image(str(absent))
        except module.WeightsMissing as missing:
            raise ToolRefusal(f"WEIGHTS_NOT_MIRRORED:{missing}",
                              f"the weight set {missing} is not mirrored to this engine yet") from None
        except module.Refusal as refusal:
            raise ToolRefusal("BAD_REQUEST", str(refusal)[:500]) from None
        except module.Failure as failure:
            fail(str(failure)[:500])
        NOTES.update(notes or {})
    return go


def own_params(spec: Mapping[str, Any]) -> dict[str, Any]:
    """The call's params as the op's module reads them: ``media`` (the gemini or minimax choice every call may carry)
    means nothing to these ops, and each module refuses a key it does not know."""
    return {k: v for k, v in (spec.get("params") or {}).items() if k != "media"}


def verb_face_replace(spec: Mapping[str, Any]) -> None:
    """``video.face_replace``: track, matte, warp and composite one shot, or only its composite from a corrected matte.
    The matte and the composite are written in the image's default video (H.264 with libx264, else VP9 in WebM)."""
    fr = face_replace_module()
    c = carries()
    codec = default_video(c)
    if codec == "vp9" and "libvpx-vp9" not in c.get("encoders", ()):
        refuse_in_image("this image carries neither libx264 nor libvpx-vp9 for the matte and the composite")
    model = TOOLS.get("face-landmarker")
    if not model or not Path(model).is_file():
        refuse_in_image("this engine has no MediaPipe Face Landmarker model: run \"render setup --only python.vision\"")
    NOTES["video"] = codec
    try:
        report = fr.run({**spec, "params": own_params(spec), "tools": {"ffmpeg": FFMPEG, "ffprobe": FFPROBE},
                         "model": model, "codec": codec}, Path.cwd())
    except fr.FaceReplaceRefusal as refusal:   # the image's FFmpeg lacks an encoder or decoder, found before running
        refuse_in_image(str(refusal))
    except fr.FaceReplaceError as failure:
        fail(str(failure))
    except (subprocess.SubprocessError, OSError) as failure:   # a tool or the disk failed in a way the module did not name
        fail(f"face replacement stopped: {type(failure).__name__}: {str(failure)[:300]}")
    note_volatile(report, getattr(fr, "VOLATILE", ()))


def verb_voice_convert(spec: Mapping[str, Any]) -> None:
    """``audio.voice_convert``: one take converted to the reference voice, with the image's pinned converter weights."""
    if spec["params"].get("method") == "chatterbox":
        return verb_people("character_voice.py", "convert")(spec)
    vc = voice_convert_module()
    model_dir = TOOLS.get("openvoice") or (str(MODELS / "openvoice-v2-converter") if MODELS else None)
    if not model_dir or not Path(model_dir).is_dir():
        refuse_in_image("this engine has no OpenVoice V2 converter weights: run \"render setup --only openvoice\"")
    try:
        params = own_params(spec)
        if params.get("method") == "openvoice":
            params.pop("method")
        report = vc.run({**spec, "params": params, "model_dir": model_dir}, Path.cwd())
    except vc.VoiceRefusal as refusal:
        fail(f"{refusal.code} {refusal}")
    except (struct.error, ValueError, ZeroDivisionError, OSError) as failure:   # a malformed WAV the reader did not name
        fail(f"BAD_INPUT the audio could not be read: {type(failure).__name__}: {str(failure)[:300]}")
    note_volatile(report, getattr(vc, "VOLATILE", ()))


def verb_camera_move(spec: Mapping[str, Any]) -> None:
    """``still_move.py``: one still becomes a clip whose camera moves before it."""
    sm = _beside(Path(__file__).with_name("still_move.py"))
    if MODELS is None:
        refuse_in_image("this image names no models folder")
    try:
        sm.run({"params": own_params(spec), "ffmpeg": FFMPEG, "ffprobe": FFPROBE, "models": str(MODELS),
                "rembg": str(REMBG_HOME), "codec": default_video(carries())})
    except sm.MoveAbsent as absent:
        refuse_in_image(str(absent))
    except sm.MoveFailure as failure:
        fail(str(failure))


def verb_match(verb: str) -> Callable[[Mapping[str, Any]], None]:
    """``media_match.py``'s ``verb``: a face or a voice compared, a clip's depth, a hole filled."""
    def go(spec: Mapping[str, Any]) -> None:
        mm = media_match_module()
        if MODELS is None:
            refuse_in_image("this image names no models folder")
        try:
            mm.run(verb, {"params": own_params(spec), "ffmpeg": FFMPEG, "ffprobe": FFPROBE, "models": str(MODELS),
                          "codec": default_video(carries())})
        except mm.MatchAbsent as absent:
            refuse_in_image(str(absent))
        except mm.MatchFailure as failure:
            fail(str(failure))
    return go


def verb_clean(spec: Mapping[str, Any]) -> None:
    """``audio.clean``: one take denoised, the same rate, channels and samples back, with the image's FFmpeg and
    deep-filter."""
    dc = dialogue_clean_module()
    params = own_params(spec)
    binary = TOOLS.get("deep-filter")
    present = bool(binary) and os.path.isfile(binary) and os.access(binary, os.X_OK)
    if params.get("method", dc.DEFAULT_METHOD) == "deepfilternet3" and not present:
        refuse_in_image("this engine has no DeepFilterNet deep-filter for method deepfilternet3 (an arm64 image carries "
                        "none yet): use method ffmpeg_afftdn, or add it with render setup")
    if FFMPEG:
        params["ffmpeg"] = FFMPEG
    if present:
        params["deepfilter_bin"] = binary
    try:
        report = dc.run({"params": params}, Path.cwd())
    except dc.DialogueCleanRefusal as refusal:   # the image's FFmpeg lacks a filter or encoder, found before running
        refuse_in_image(str(refusal))
    except dc.DialogueCleanError as failure:
        fail(str(failure))
    except (struct.error, ValueError, ZeroDivisionError, OSError) as failure:   # a malformed WAV the reader did not name
        fail(f"the audio could not be cleaned: {type(failure).__name__}: {str(failure)[:300]}")
    note_volatile(report, getattr(dc, "VOLATILE", ()))


def note_volatile(report: Mapping[str, Any], keys: Sequence[str]) -> None:
    """An identity op's run-to-run figures (wall time an input second, peak memory) in the call's notes as
    ``run_<key>`` numbers, at most ``VOLATILE_NOTES`` of them: they are kept out of ``out/report.json`` so the op's
    declared outputs stay a function of its inputs and params (``OpSpec.cacheable``)."""
    leaves: list[tuple[str, float]] = []

    def flat(prefix: str, value: Any) -> None:
        if isinstance(value, Mapping):
            for key, inner in value.items():
                flat(f"{prefix}_{key}", inner)
        elif isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
            leaves.append((re.sub(r"[^A-Za-z0-9_-]", "_", prefix)[:64], value))
    for key in keys:
        if isinstance(report, Mapping) and key in report:
            flat(f"run_{key}", report[key])
    for name, value in leaves[:VOLATILE_NOTES]:
        NOTES[name] = value


#: How many run figures an identity op leaves in its notes (``protocol.NOTES_MAX_KEYS`` is 16 in all).
VOLATILE_NOTES = 6


def _parse_rgba(raw: Any, default: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """Parse ``#rgb``, ``#rrggbb``, ``#rrggbbaa`` or a Pillow color name into an RGBA tuple."""
    if raw is None:
        return default
    from PIL import ImageColor  # noqa: PLC0415

    if isinstance(raw, str):
        try:
            rgba = ImageColor.getcolor(raw, "RGBA")
            return (int(rgba[0]), int(rgba[1]), int(rgba[2]), int(rgba[3]))
        except ValueError as error:
            raise ToolRefusal("BAD_REQUEST", f"invalid color {raw!r}: {error}") from None
    raise ToolRefusal("BAD_REQUEST", f"color must be a string, not {type(raw).__name__}")


def verb_edit(spec: Mapping[str, Any]) -> None:
    """``image.edit``: apply 1 to 32 deterministic Pillow edits (crop, resize, rotate, flip, grade, rect,
    composite, text) in order and write ``out/edited.<ext>`` and ``out/edit.json``."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageOps  # noqa: PLC0415

    p = spec["params"]
    side_max = int(spec.get("side_max", 8192))
    steps = [json.loads(item) for item in p["ops"]]
    with Image.open(p["image"]) as src:
        canvas = ImageOps.exif_transpose(src).convert("RGBA")
    for step in steps:
        op = step["op"]
        if op == "crop":
            x, y, w, h = int(step["x"]), int(step["y"]), int(step["width"]), int(step["height"])
            x1, y1 = min(canvas.width, x + w), min(canvas.height, y + h)
            if x >= canvas.width or y >= canvas.height or x1 <= x or y1 <= y:
                raise ToolRefusal("BAD_REQUEST", f"crop box ({x},{y},{w},{h}) is outside {canvas.width}x{canvas.height}")
            canvas = canvas.crop((x, y, x1, y1))
        elif op == "resize":
            w, h, fit = int(step["width"]), int(step["height"]), step.get("fit") or "fill"
            if fit == "contain":
                canvas = ImageOps.contain(canvas, (w, h), method=Image.Resampling.LANCZOS)
            elif fit == "cover":
                canvas = ImageOps.fit(canvas, (w, h), method=Image.Resampling.LANCZOS)
            else:
                canvas = canvas.resize((w, h), resample=Image.Resampling.LANCZOS)
        elif op == "rotate":
            canvas = canvas.rotate(float(step["angle"]), resample=Image.Resampling.BICUBIC, expand=True)
        elif op == "flip":
            canvas = (ImageOps.mirror(canvas) if step["axis"] == "horizontal" else ImageOps.flip(canvas))
        elif op == "grade":
            rgb = canvas.convert("RGB")
            alpha = canvas.getchannel("A")
            for key, enhancer in (("brightness", ImageEnhance.Brightness), ("contrast", ImageEnhance.Contrast),
                                  ("saturation", ImageEnhance.Color), ("sharpness", ImageEnhance.Sharpness)):
                if step.get(key) is not None:
                    rgb = enhancer(rgb).enhance(float(step[key]))
            canvas = rgb.convert("RGBA")
            canvas.putalpha(alpha)
        elif op == "rect":
            overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            x, y, w, h = int(step["x"]), int(step["y"]), int(step["width"]), int(step["height"])
            box = (x, y, x + w, y + h)
            fill = _parse_rgba(step.get("fill"), (0, 0, 0, 0)) if step.get("fill") is not None else None
            stroke = _parse_rgba(step.get("stroke"), (255, 255, 255, 255)) if step.get("stroke") is not None else None
            sw = int(step.get("stroke_width", 2 if stroke else 0))
            radius = int(step.get("radius", 0))
            if radius > 0:
                draw.rounded_rectangle(box, radius=radius, fill=fill, outline=stroke, width=sw)
            else:
                draw.rectangle(box, fill=fill, outline=stroke, width=sw)
            canvas = Image.alpha_composite(canvas, overlay)
        elif op == "composite":
            with Image.open(step["image"]) as ov_src:
                ov = ImageOps.exif_transpose(ov_src).convert("RGBA")
            if step.get("width") is not None or step.get("height") is not None:
                ow = int(step.get("width") or ov.width)
                oh = int(step.get("height") or ov.height)
                ov = ov.resize((ow, oh), resample=Image.Resampling.LANCZOS)
            opacity = float(step.get("opacity", 1.0))
            if opacity < 1.0:
                a = ov.getchannel("A").point(lambda v: int(round(v * opacity)))
                ov.putalpha(a)
            layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            layer.paste(ov, (int(step["x"]), int(step["y"])), ov)
            canvas = Image.alpha_composite(canvas, layer)
        elif op == "text":
            txt = str(step["text"])
            size = int(step.get("size", 32))
            face = sheet_label_face([txt])
            font = sheet_label_font(face, size)
            overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            x, y = int(step["x"]), int(step["y"])
            color = _parse_rgba(step.get("color"), (255, 255, 255, 255))
            sw = int(step.get("stroke_width", 0))
            stroke = _parse_rgba(step.get("stroke_color"), (0, 0, 0, 255)) if sw > 0 else None
            align = str(step.get("align") or "left")
            if step.get("max_width") is not None:
                limit = float(step["max_width"])
                wrapped: list[str] = []
                for para in txt.split("\n"):
                    words = para.split(" ")
                    line = ""
                    for word in words:
                        candidate = f"{line} {word}".strip() if line else word
                        if line and draw.textbbox((0, 0), candidate, font=font, stroke_width=sw)[2] > limit:
                            wrapped.append(line)
                            line = word
                        else:
                            line = candidate
                    wrapped.append(line)
                txt = "\n".join(wrapped)
            if step.get("bg") is not None:
                pad = int(step.get("padding", 8))
                bbox = draw.multiline_textbbox((x, y), txt, font=font, align=align, stroke_width=sw)
                draw.rectangle((bbox[0] - pad, bbox[1] - pad, bbox[2] + pad, bbox[3] + pad),
                               fill=_parse_rgba(step["bg"], (0, 0, 0, 180)))
            draw.multiline_text((x, y), txt, font=font, fill=color, align=align, stroke_width=sw, stroke_fill=stroke)
            canvas = Image.alpha_composite(canvas, overlay)
        if canvas.width > side_max or canvas.height > side_max:
            raise ToolRefusal("BAD_REQUEST", f"edited picture {canvas.width}x{canvas.height} exceeds {side_max} px")
    fmt = str(p.get("format") or "png")
    ext = "jpg" if fmt == "jpeg" else fmt
    out_path = OUT / f"edited.{ext}"
    if fmt == "jpeg":
        bg = Image.new("RGB", canvas.size, (255, 255, 255))
        bg.paste(canvas, mask=canvas.getchannel("A"))
        bg.save(out_path, format="JPEG", quality=int(p.get("quality", 90)))
    elif fmt == "webp":
        canvas.save(out_path, format="WEBP", quality=int(p.get("quality", 90)))
    else:
        canvas.save(out_path, format="PNG")
    (OUT / "edit.json").write_text(json.dumps({
        "width": canvas.width, "height": canvas.height, "format": fmt, "steps_applied": len(steps),
    }, indent=2) + "\n")


def _decode_audio_mono_48k(path: str) -> tuple[Any, int]:
    """Decode ``path`` to mono float32 samples at 48 kHz via guarded FFmpeg, falling back to stdlib ``wave`` only
    when FFmpeg is absent."""
    import wave  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    ffmpeg = TOOLS.get("ffmpeg") or "ffmpeg"
    if Path(ffmpeg).is_file() or shutil.which(ffmpeg):
        cmd = [ffmpeg, "-nostdin", "-v", "error", *PROTOCOL_WHITELIST, "-i", path, "-map", "0:a:0",
               "-vn", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"]
        try:
            proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=180)
        except subprocess.TimeoutExpired:
            raise ToolFailure(f"audio decode timed out for {path}") from None
        if proc.returncode == 0 and proc.stdout:
            return np.frombuffer(proc.stdout, dtype="<f4"), 48000
        err = proc.stderr.decode("utf-8", "replace").strip()[:200]
        raise ToolRefusal("BAD_REQUEST", f"could not decode audio from {path}: {err or 'no audio stream'}")
    try:
        with wave.open(path, "rb") as wf:
            sr = wf.getframerate()
            ch = wf.getnchannels()
            sw = wf.getsampwidth()
            raw = wf.readframes(wf.getnframes())
        if sw == 2:
            arr = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
        elif sw == 4:
            arr = np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
        else:
            raise ToolRefusal("BAD_REQUEST", f"unsupported WAV sample width {sw}")
        if ch > 1:
            arr = arr.reshape(-1, ch).mean(axis=1)
        return arr, sr
    except ToolRefusal:
        raise
    except Exception as error:  # noqa: BLE001
        raise ToolRefusal("BAD_REQUEST", f"could not decode audio from {path}: {error}") from None


def verb_audio_measure(spec: dict[str, Any]) -> None:
    """Measure loudness (RMS dBFS, peak dBFS) and FFT frequency-band energy over [start_s, end_s]."""
    import numpy as np  # noqa: PLC0415

    p = spec["params"]
    samples, sr = _decode_audio_mono_48k(str(p["audio"]))
    total_s = len(samples) / float(sr) if sr > 0 else 0.0
    start_s = float(p.get("start_s") or 0.0)
    end_s = float(p["end_s"]) if p.get("end_s") is not None else total_s
    if start_s < 0 or end_s <= start_s:
        raise ToolRefusal("BAD_REQUEST", "window requires 0 <= start_s < end_s")
    i0 = min(len(samples), int(round(start_s * sr)))
    i1 = min(len(samples), int(round(end_s * sr)))
    seg = samples[i0:i1]
    if len(seg) == 0:
        raise ToolRefusal("BAD_REQUEST", f"window [{start_s}, {end_s}] is empty for {round(total_s, 3)}s audio")

    def _dbfs(val: float) -> float:
        return round(20.0 * math.log10(max(val, 1e-9)), 2)

    rms = float(np.sqrt(np.mean(seg.astype(np.float64) ** 2)))
    peak = float(np.max(np.abs(seg)))
    win = np.hanning(len(seg))
    spec_mag = np.fft.rfft(seg.astype(np.float64) * win)
    power = (np.abs(spec_mag) ** 2)
    freqs = np.fft.rfftfreq(len(seg), d=1.0 / sr)
    total_power = float(np.sum(power)) + 1e-18
    # Parseval normalization: band RMS relative to full-scale window power.
    norm_factor = (rms ** 2) / total_power if total_power > 0 else 0.0

    bands_spec = spec.get("parsed_bands") or [
        {"name": "sub_bass", "low_hz": 20.0, "high_hz": 80.0},
        {"name": "low", "low_hz": 80.0, "high_hz": 250.0},
        {"name": "mid", "low_hz": 250.0, "high_hz": 2000.0},
        {"name": "high", "low_hz": 2000.0, "high_hz": 8000.0},
        {"name": "air", "low_hz": 8000.0, "high_hz": 20000.0},
    ]
    bands_out = []
    for b in bands_spec:
        lo, hi = float(b["low_hz"]), float(b["high_hz"])
        mask = (freqs >= lo) & (freqs < hi)
        band_power = float(np.sum(power[mask])) if np.any(mask) else 0.0
        share = band_power / total_power
        band_rms = math.sqrt(max(0.0, band_power * norm_factor))
        bands_out.append({
            "name": str(b["name"]),
            "low_hz": lo,
            "high_hz": hi,
            "rms_dbfs": _dbfs(band_rms),
            "energy_share": round(share, 4),
        })
    # Where the energy sits (centroid), how tone-like or noise-like it is (flatness), and where 85 % of it lies below.
    audible = (freqs >= 20.0) & (freqs <= 20000.0)
    band_p, band_f = power[audible], freqs[audible]
    band_total = float(np.sum(band_p))
    if band_total > 1e-18 and len(band_p):
        centroid = float(np.sum(band_f * band_p) / band_total)
        flatness = float(np.exp(np.mean(np.log(band_p + 1e-18))) / (np.mean(band_p) + 1e-18))
        rolloff = float(band_f[min(len(band_f) - 1, int(np.searchsorted(np.cumsum(band_p), 0.85 * band_total)))])
        spectrum = {"centroid_hz": round(centroid, 1), "flatness": round(min(1.0, flatness), 6), "rolloff_85_hz": round(rolloff, 1)}
    else:
        spectrum = {"centroid_hz": None, "flatness": None, "rolloff_85_hz": None}
    result = {
        "duration_s": round(total_s, 4),
        "sample_rate": int(sr),
        "window": {"start_s": round(i0 / sr, 4), "end_s": round(i1 / sr, 4), "duration_s": round(len(seg) / sr, 4)},
        "loudness": {"rms_dbfs": _dbfs(rms), "peak_dbfs": _dbfs(peak), "silent": peak == 0.0, "floor_dbfs": -180.0},
        "bands": bands_out,
        "spectrum": spectrum,
    }
    (OUT / "audio_measure.json").write_text(json.dumps(result, indent=2) + "\n")


# -- audio.loudness: loudnorm in two passes ------------------------------------------------------------------------

def _loudnorm_report(stderr: str) -> dict[str, Any]:
    """The JSON block loudnorm prints last in FFmpeg's log (``print_format=json``)."""
    found = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, flags=re.S)
    if not found:
        raise ToolFailure("FFmpeg's loudnorm printed no measurement: " + stderr.strip()[-300:])
    return json.loads(found[-1])


def verb_loudness(spec: Mapping[str, Any]) -> None:
    """Pass one measures the whole file; pass two gives loudnorm those numbers so it applies one linear gain."""
    p = spec["params"]
    ffmpeg = TOOLS.get("ffmpeg") or "ffmpeg"
    target, peak, spread = float(p.get("target", -16)), float(p.get("true_peak", -1.5)), float(p.get("range_lu", 11))
    fmt = p.get("format", "wav")
    base = f"loudnorm=I={target}:TP={peak}:LRA={spread}"
    head = [ffmpeg, "-nostdin", "-hide_banner", "-y", *PROTOCOL_WHITELIST, "-i", str(p["audio"]), "-map", "0:a:0", "-vn"]
    first = subprocess.run([*head, "-af", base + ":print_format=json", "-f", "null", "-"],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if first.returncode != 0:
        raise ToolRefusal("BAD_REQUEST", f"could not read audio from {p['audio']}: {first.stderr.strip()[-200:]}")
    seen = _loudnorm_report(first.stderr)
    if not math.isfinite(float(seen["input_i"])):
        raise ToolRefusal("BAD_REQUEST", f"{p['audio']} is silent: there is no loudness to set")
    second = (base + f":measured_I={seen['input_i']}:measured_TP={seen['input_tp']}:measured_LRA={seen['input_lra']}"
              f":measured_thresh={seen['input_thresh']}:offset={seen['target_offset']}:linear=true:print_format=json"
              f",aresample={int(p.get('sample_rate', 48000))}:resampler=soxr")
    codec = {"wav": ["-c:a", "pcm_s24le"], "flac": ["-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24"],
             # a delivery: the picture copied untouched, the same audio track (its own layout) at the target
             "mp4": ["-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart"]}[fmt]
    picture = ["-map", "0:v:0?"] if fmt == "mp4" else []
    target_file = OUT / f"loudness.{fmt}"
    fresh(target_file)
    done = subprocess.run([*head[:-1], *picture, *(["-vn"] if fmt != "mp4" else []), "-af", second, *codec,
                           str(target_file)], stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if done.returncode != 0:
        raise ToolFailure("FFmpeg's second loudness pass failed: " + done.stderr.strip()[-300:])
    out = _loudnorm_report(done.stderr)
    # The delivered file measured again as it is (its own layout, after any encode): what a viewer hears.
    check = subprocess.run([ffmpeg, "-nostdin", "-hide_banner", *PROTOCOL_WHITELIST, "-i", str(target_file), "-map",
                            "0:a:0", "-af", base + ":print_format=json", "-f", "null", "-"],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True)
    heard = _loudnorm_report(check.stderr) if check.returncode == 0 else None
    channels = subprocess.run([TOOLS.get("ffprobe") or "ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                               "stream=channels", "-of", "csv=p=0", str(target_file)],
                              stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.strip()
    report = {"target_lufs": target, "true_peak_dbtp": peak, "range_lu": spread,
              "input": {"lufs": float(seen["input_i"]), "true_peak_dbtp": float(seen["input_tp"]), "range_lu": float(seen["input_lra"])},
              "output": {"lufs": float(out["output_i"]), "true_peak_dbtp": float(out["output_tp"]), "range_lu": float(out["output_lra"])},
              "delivered": ({"lufs": float(heard["input_i"]), "true_peak_dbtp": float(heard["input_tp"]),
                             "channels": int(channels) if channels.isdigit() else None} if heard else None),
              "normalization": out.get("normalization_type"), "file": f"out/loudness.{fmt}"}
    write_new(OUT / "loudness.json", json.dumps(report, indent=2) + "\n")


# -- color.ocio_lut: one OpenColorIO transform baked to a .cube -------------------------------------------------------

def verb_ocio_lut(spec: Mapping[str, Any]) -> None:
    import numpy as np  # noqa: PLC0415

    try:
        import PyOpenColorIO as ocio  # noqa: PLC0415
    except ImportError:
        raise ToolRefusal("NOT_IN_IMAGE", "this image's graphics Python carries no OpenColorIO") from None
    p = spec["params"]
    source, target = p["transform"]
    name = p.get("config") or "ocio://" + p.get("builtin", "cg-config-latest")
    try:
        config = ocio.Config.CreateFromFile(str(name))
    except Exception as error:  # noqa: BLE001 - OpenColorIO raises its own exception types
        raise ToolRefusal("BAD_REQUEST", f"OpenColorIO could not load {name}: {str(error)[:200]}") from None
    spaces = sorted(config.getColorSpaceNames())
    missing = [n for n in (source, target) if n not in spaces]
    if missing:
        raise ToolRefusal("BAD_REQUEST", f"{name} has no colour space {missing[0]!r}; it holds: {', '.join(spaces)[:1500]}")
    size = int(p.get("size", 33))
    axis = np.linspace(0.0, 1.0, size, dtype=np.float32)
    blue, green, red = np.meshgrid(axis, axis, axis, indexing="ij")     # .cube order: red changes fastest
    lattice = np.ascontiguousarray(np.stack([red, green, blue], axis=-1).reshape(-1, 3))
    config.getProcessor(source, target).getDefaultCPUProcessor().applyRGB(lattice)
    if not np.isfinite(lattice).all():
        raise ToolFailure(f"the transform {source} to {target} gave values that are not numbers")
    lines = [f'TITLE "{source} to {target}"', f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    lines += [f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in lattice.tolist()]
    write_new(OUT / "ocio.cube", "\n".join(lines) + "\n")
    write_new(OUT / "ocio.json", json.dumps({"config": str(name), "from": source, "to": target, "size": size,
                                             "min": round(float(lattice.min()), 6), "max": round(float(lattice.max()), 6),
                                             "color_spaces": spaces}, indent=2) + "\n")


# -- human.build: an open human figure in the image's Blender (MPFB2 and the MakeHuman CC0 assets) ---------------

#: Where ``mpfb`` (``IMAGE_TOOLS``) holds MPFB2's extension code and the MakeHuman assets with the faceunits01 targets.
MOTION_ABSENT = ("this image carries no motion library yet (motion.match and strips need /opt/tools/motion: "
                 "index.json and library.npz, built when the image is made)")
MPFB_CODE, MPFB_ASSETS = "mpfb", "assets"
MPFB_ABSENT = ("this image carries no MPFB2 and MakeHuman assets yet (human.build needs MPFB2's extension at "
               "/opt/tools/mpfb/mpfb and the CC0 system assets with the faceunits01 targets at /opt/tools/mpfb/assets)")


def verb_human_build(spec: Mapping[str, Any]) -> None:
    """``worker/human_build.py`` in Blender, with the image's MPFB2 linked in as the call's own ``user_default``
    extension (``BLENDER_USER_RESOURCES`` is a scratch folder, since MPFB writes its config, cache and logs there)."""
    root = _folder("mpfb")
    if (root is None or not (root / MPFB_CODE / "blender_manifest.toml").is_file()
            or not (root / MPFB_ASSETS / "targets" / "faceunits").is_dir()):
        refuse_in_image(MPFB_ABSENT)
    script = Path(__file__).resolve().parent / "human_build.py"
    if not script.is_file() or not blender_here():
        refuse_in_image("this engine has no Blender or no human_build.py (render setup --only blender fetches both)")
    resources = Path(".blender-user").resolve()
    extensions = resources / "extensions" / "user_default"
    extensions.mkdir(parents=True, exist_ok=True)
    link = extensions / "mpfb"
    if not link.exists():
        link.symlink_to(root / MPFB_CODE, target_is_directory=True)
    OUT.mkdir(exist_ok=True)
    run([TOOLS["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", "--python-exit-code", "3", "--python", str(script),
         "--", spec["params"]["cast"], str(root / MPFB_ASSETS), str(OUT)],
        env={**os.environ, "BLENDER_USER_RESOURCES": str(resources)})
    report = OUT / "report.json"
    if not report.is_file():
        fail("human_build.py wrote no out/report.json")


# -- rig.auto, face.shapes_from_template, cloth.drape: one Blender script each, judged by the report it leaves ----

def _blender_report(script_name: str, before: list[str], after: list[str], report: str = "report.json") -> None:
    """``worker/<script_name>`` in the image's Blender. The script always writes its report: the facts, or the
    blocker that stopped it, which fails the call under the blocker's own name."""
    script = Path(__file__).resolve().parent / script_name
    if not script.is_file() or not blender_here():
        refuse_in_image(f"this engine has no Blender or no {script_name} (render setup --only blender fetches both)")
    OUT.mkdir(exist_ok=True)
    run([TOOLS["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", *before,
         "--python-exit-code", "3", "--python", str(script), "--", *after, str(OUT.resolve())])
    written = OUT / report
    if not written.is_file():
        fail(f"{script_name} wrote no out/{report}")
    blocker = json.loads(written.read_text()).get("blocker")
    if blocker:
        fail(f"{blocker['code']}: {blocker['reason']}")


def verb_rig_auto(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    _blender_report("blender_rig.py", [], [str(Path(params["mesh"]).resolve()), params.get("template") or "human",
                                           params.get("bind") or "auto"])


def verb_model_bake(spec: Mapping[str, Any]) -> None:
    """``worker/blender_bake.py`` on a recipe of the call's params: the maps asked for, in a fixed order."""
    params = own_params(spec)
    maps = [m for m, d in (("normal", True), ("ao", True), ("diffuse", False)) if params.get(m, d)]
    recipe = Path(".bake-recipe.json").resolve()
    recipe.write_text(json.dumps({"high": str(Path(params["high"]).resolve()), "maps": maps,
                                  "low": str(Path(params["low"]).resolve()) if params.get("low") else None,
                                  **{k: params[k] for k in ("target_faces", "size", "samples", "cage_extrusion", "margin")
                                     if params.get(k) is not None}}))
    _blender_report("blender_bake.py", [], [str(recipe)])


def verb_lineart_svg(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    frame = params.get("frame")
    _blender_report("blender_lineart.py", [str(Path(params["blend"]).resolve())],
                    ["-1" if frame is None else str(int(frame)), str(float(params.get("crease_deg", 140)))])


def verb_rigid_drop(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    _blender_report("blender_rigid_drop.py", [], [str(int(params.get("frames", 96))), str(int(params.get("fps", 24))),
                                                 *(str(float(params.get(k, d))) for k, d in
                                                   (("drop", 0.5), ("friction", 0.5), ("bounce", 0.1), ("density", 2400))),
                                                 *(str(Path(p).resolve()) for p in params["pieces"])])


def verb_volume_vdb(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    _blender_report("blender_volume.py", [], [str(Path(params["grids"]).resolve()), str(float(params["voxel_m"])),
                                              *(str(float(v)) for v in params.get("origin", (0, 0, 0))),
                                              str(int(params.get("fps", 24))), str(float(params.get("floor", 0)))])


def verb_face_shapes(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    strength = params.get("strength")
    _blender_report("blender_face_shapes.py", [], [str(Path(params["target"]).resolve()),
                                                   str(Path(params["template"]).resolve()),
                                                   str(1.0 if strength is None else float(strength))])


def verb_cloth_drape(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    recipe = Path(".cloth-recipe.json").resolve()
    recipe.write_text(json.dumps({key: params[key] for key in ("cloth", "colliders", "pin_group", "preset", "quality",
                                                              "self_collision", "frame_start", "frame_end", "pin_top",
                                                              "pin_stiffness", "collider_thickness", "collider_friction",
                                                              "solver", "loop", "loop_warm", "fit_to", "fit",
                                                              "fit_offset", "make", "skirt_length", "skirt_flare", "ease", "sleeve", "hem_below_hip")
                                  if params.get(key) is not None}))
    _blender_report("blender_cloth.py", [str(Path(params["blend"]).resolve())], [str(recipe)], report="measures.json")


# -- model.sprite_sheet, kit.isometric, rig.build, nodes.build (14 Dec 2026): one Blender script each, judged by its
# report like the three above

def _sprites(params: Mapping[str, Any], mode: str) -> None:
    recipe = Path(".sprite-recipe.json").resolve()
    keys = ("ppm", "projection", "padding", "samples", "angles", "frame_start", "frame_end", "frame_step", "unit",
            "wall_height")
    doc = {"mode": mode, **{key: params[key] for key in keys if params.get(key) is not None}}
    if mode == "model":
        doc["mesh"] = str(Path(params["mesh"]).resolve())
    recipe.write_text(json.dumps(doc))
    _blender_report("blender_sprites.py", [], [str(recipe)])


def verb_model_sprite_sheet(spec: Mapping[str, Any]) -> None:
    _sprites(own_params(spec), "model")


def verb_kit_isometric(spec: Mapping[str, Any]) -> None:
    _sprites(own_params(spec), "kit")


def verb_rig_build(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    _blender_report("blender_rig_build.py", [], [str(Path(params["mesh"]).resolve()),
                                                 str(Path(params["spec"]).resolve())])


def verb_rig_spring(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    _blender_report("blender_spring_bones.py", [], [str(Path(params["blend"]).resolve()),
                                                    str(Path(params["chains"]).resolve()),
                                                    str(params.get("frame_start", -1)), str(params.get("frame_end", -1))])


def verb_nodes_build(spec: Mapping[str, Any]) -> None:
    params = own_params(spec)
    blend = [str(Path(params["blend"]).resolve())] if params.get("blend") else []
    _blender_report("blender_nodes.py", blend, [str(Path(params["spec"]).resolve()) if params.get("spec") else "-"])


#: Rhubarb Lip Sync (MIT; its PocketSphinx BSD-2-Clause), where the image adds it (``images/render_cpu.sh``).
RHUBARB = Path("/opt/tools/rhubarb/rhubarb")


def rhubarb_cues(vis: Any, params: Mapping[str, Any], words: list, fps: int, min_hold: int, shapes: int) -> list[dict]:
    """The mouth shapes Rhubarb hears in ``params.audio`` (a .wav; the transcript's words, when given, guide it):
    English recognition by default, ``recognizer: phonetic`` for any language."""
    if not RHUBARB.is_file():
        refuse_in_image("this engine has no Rhubarb Lip Sync (the image adds it at /opt/tools/rhubarb)")
    argv = [str(RHUBARB), "-q", "-f", "json", "-r", "phonetic" if params.get("recognizer") == "phonetic" else "pocketSphinx",
            "-o", str(OUT / "rhubarb.json")]
    OUT.mkdir(exist_ok=True)
    if words:
        text = " ".join(str(w.get("word") or w.get("text") or "").strip() for w in words if isinstance(w, Mapping))
        (OUT / "dialog.txt").write_text(text + "\n")
        argv += ["-d", str(OUT / "dialog.txt")]
    run([*argv, str(Path(params["audio"]).resolve())])
    try:
        doc = json.loads((OUT / "rhubarb.json").read_text())
    except (OSError, ValueError):
        fail("Rhubarb wrote no readable out/rhubarb.json")
    for name in ("rhubarb.json", "dialog.txt"):
        (OUT / name).unlink(missing_ok=True)
    try:
        return vis.from_rhubarb(doc, fps=fps, min_hold=min_hold, shapes=shapes)
    except vis.VisemeError as error:
        fail(f"VISEMES_NO_WORDS: {error}")


def placed_sounds(vis: Any, audio: str, words: list) -> list[list[Any]]:
    """The sounds of a voice that brings none (a hosted voice, a recording), from its transcript's words: said by the
    ``espeak-ng`` program where the image has it, else by spelling, and placed on the voice. Empty where the .wav cannot be read so."""
    said = [dict(w) for w in words if isinstance(w, Mapping)]
    program = shutil.which("espeak-ng")
    if program:
        ks = _beside(Path(__file__).with_name("kokoro_speak.py"))
        for w in said:
            text = re.sub(r"[^A-Za-z0-9']", "", str(w.get("word") or w.get("text") or ""))
            done = subprocess.run([program, "-q", "--ipa", "--tie=^", "-v", "en-us", "--stdin"], input=text + "\n", capture_output=True,
                                  text=True, timeout=30) if text else None
            if done is not None and done.returncode == 0:
                w["phones"] = ks.kokoro_phones(done.stdout, False)
    try:
        return vis.place_sounds(said, vis.wav_level(audio), vis.wav_hiss(audio))
    except vis.VisemeError:
        return []


#: Kokoro-82M's venv and pinned model folder, where the image adds them (``images/render_cpu.sh``).
KOKORO_PYTHON = Path("/opt/tools/kokoro/bin/python")
KOKORO_MODEL = Path("/opt/tools/kokoro/model")


def verb_speak_kokoro(spec: Mapping[str, Any]) -> None:
    """``audio.speak.cpu``: ``worker/kokoro_speak.py`` in the Kokoro venv, on CPU."""
    if not KOKORO_PYTHON.is_file() or not (KOKORO_MODEL / "config.json").is_file():
        refuse_in_image("this engine has no Kokoro-82M (the image adds it at /opt/tools/kokoro)")
    params = own_params(spec)
    OUT.mkdir(exist_ok=True)
    (OUT / ".kokoro_params.json").write_text(json.dumps(params))
    run([str(KOKORO_PYTHON), "-I", str(Path(__file__).with_name("kokoro_speak.py")), str(OUT / ".kokoro_params.json"),
         str(KOKORO_MODEL)])
    (OUT / ".kokoro_params.json").unlink(missing_ok=True)


def verb_face_visemes(spec: Mapping[str, Any]) -> None:
    """``worker/visemes.py`` on the call's transcript: cues, the frame table, the face curves and a report."""
    vis = _beside(Path(__file__).with_name("visemes.py"))
    params = own_params(spec)
    fps, shapes = int(params.get("fps") or 30), int(params.get("shapes") or 9)
    min_hold = int(params.get("min_hold") or 2)
    words, sounds = [], None
    if params.get("transcript"):
        try:
            said = json.loads(Path(params["transcript"]).read_text())
            words, sounds = said.get("words"), said.get("sounds")
        except (ValueError, AttributeError):
            fail("the transcript is not a JSON object")
        if not isinstance(words, list):
            fail("the transcript has no words list (audio.transcribe writes one in out/transcript.json)")
    by_sound = bool(sounds)            # audio.speak.cpu's transcript carries the voice's own sounds and their times
    placed = [] if by_sound or not words or not params.get("audio") or params.get("recognizer") == "phonetic" else \
        placed_sounds(vis, params["audio"], words)
    if params.get("audio") and not by_sound and (RHUBARB.is_file() or not placed):
        found = rhubarb_cues(vis, params, words, fps, min_hold, shapes)
    else:
        try:
            found = vis.cues(words, fps=fps, min_hold=min_hold, shapes=shapes)
        except vis.VisemeError as error:
            fail(f"VISEMES_NO_WORDS: {error}")
    table = vis.frames(found, fps)
    try:                    # with the voice beside them the mouth shuts where it stops and opens as it is loud
        level = vis.wav_level(params["audio"]) if (by_sound or placed) and params.get("audio") else None
        curves = vis.sounds_face(sounds if by_sound else placed, fps, level=level) if by_sound or placed else vis.face(table, fps)
    except vis.VisemeError as error:
        fail(f"VISEMES_NO_WORDS: {error}")
    OUT.mkdir(exist_ok=True)
    for name, doc in (("cues.json", {"schema": vis.SCHEMA, "fps": fps, "shapes": shapes, "cues": found}),
                      ("frames.json", {"schema": vis.SCHEMA, "fps": fps, "frames": table}),
                      ("face.json", curves), ("report.json", vis.report(found, table, len(words), fps))):
        if placed and name == "face.json":
            doc["model"] = "face.visemes: the transcript's sounds placed by the voice's loudness and hiss"
        elif params.get("audio") and not by_sound and name == "face.json":
            doc["model"] = "face.visemes from sound (Rhubarb Lip Sync)"
        if by_sound and name == "report.json":
            doc["method"] = "face.json by the voice's own sounds" + (" and its loudness" if params.get("audio") else "") + "; the cues by spelling"
        elif placed and name == "report.json":
            doc["method"] = ("face.json by each word's sounds, placed where the voice dips, hisses and is loud; the cues by "
                             + ("Rhubarb Lip Sync" if RHUBARB.is_file() else "spelling"))
            doc["sounds"] = placed
        elif params.get("audio") and name == "report.json":
            doc["method"] = "Rhubarb Lip Sync heard the audio" + (", guided by the transcript's words" if words else "")
        (OUT / name).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")


# -- blender.check: a .blend's facts, judged --------------------------------------------------------------------

def verb_blender_check(spec: Mapping[str, Any]) -> None:
    """``worker/blender_facts.py`` in Blender on the call's file, then ``scene_facts.metrics`` on what it wrote:
    ``out/facts.json`` and ``out/metrics.json`` (and its copy in the op's own folder)."""
    script = Path(__file__).resolve().parent / "blender_facts.py"
    if not script.is_file() or not blender_here():
        refuse_in_image("this engine has no Blender or no blender_facts.py (render setup --only blender fetches both)")
    params = own_params(spec)
    OUT.mkdir(exist_ok=True)
    frame = ["--frame", str(int(params["frame"]))] if params.get("frame") is not None else []
    run([TOOLS["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", str(Path(params["blend"]).resolve()),
         "--python-exit-code", "3", "--python", str(script), "--", "--out", str(OUT.resolve()), *frame])
    facts_file = OUT / "facts.json"
    if not facts_file.is_file():
        fail("blender_facts.py wrote no out/facts.json")
    sf = _beside(Path(__file__).with_name("scene_facts.py"))
    rr = _beside(Path(__file__).resolve().parents[1] / "run_record.py")
    blend = Path(params["blend"])
    try:
        doc = sf.metrics("blender.check", json.loads(facts_file.read_text()), rr,
                         inputs={params["blend"]: hashlib.sha256(blend.read_bytes()).hexdigest()},
                         code_digest=hashlib.sha256(Path(sf.__file__).read_bytes() + script.read_bytes()).hexdigest())
    except (sf.FactsError, ValueError) as error:
        fail(f"the facts do not read: {error}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    NOTES["score"], NOTES["verdict"] = doc["score"], doc["verdict"]


# -- cad.build and model.preview: a build123d part measured, exported and drawn, then judged -------------------

CAD_ABSENT = ("this image has no CAD interpreter (build123d on OCCT, and F3D, at /opt/tools/cad): it arrives with the "
              "next image bake; on a native host, render setup --only python.cad fetches it")


def _cad(verb: str, source: str, params: Mapping[str, Any]) -> None:
    """``worker/cad_build.py <verb> <source> out`` in the CAD interpreter, refused ``NOT_IN_IMAGE`` without one."""
    script = Path(__file__).resolve().parent / "cad_build.py"
    python = _folder("python.cad")
    if python is None or not python.is_file() or not script.is_file():
        refuse_in_image(CAD_ABSENT)
    OUT.mkdir(exist_ok=True)
    run([str(python), "-I", str(script), verb, source, str(OUT.resolve()), "--view", params.get("view", "iso"),
         "--size", str(int(params.get("width", 1024))), str(int(params.get("height", 768)))],
        env={**os.environ, "EGL_PLATFORM": os.environ.get("EGL_PLATFORM", "surfaceless")})


def verb_cad_build(spec: Mapping[str, Any]) -> None:
    """The call's CAD script built and measured (``cad_build.py build``), then ``cad_check.metrics`` against the
    spec in its params: ``out/metrics.json`` (and its copy in the op's own folder)."""
    params = own_params(spec)
    _cad("build", params["script"], params)
    facts_file = OUT / "facts.json"
    if not facts_file.is_file():
        fail("cad_build.py wrote no out/facts.json")
    cc = _beside(Path(__file__).with_name("cad_check.py"))
    rr = _beside(Path(__file__).resolve().parents[1] / "run_record.py")
    script = Path(params["script"])
    try:
        doc = cc.metrics("cad.build", json.loads(facts_file.read_text()), params, rr,
                         inputs={params["script"]: hashlib.sha256(script.read_bytes()).hexdigest()},
                         code_digest=hashlib.sha256(Path(cc.__file__).read_bytes()
                                                    + Path(__file__).with_name("cad_build.py").read_bytes()).hexdigest())
    except (cc.CadFactsError, ValueError) as error:
        fail(f"the part's facts do not read: {error}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    NOTES["score"], NOTES["verdict"] = doc["score"], doc["verdict"]
    NOTES["blockers_failed"] = doc["blockers_failed"]


def verb_model_preview(spec: Mapping[str, Any]) -> None:
    """One model file drawn by F3D (``cad_build.py preview``) to ``out/preview.png``."""
    params = own_params(spec)
    _cad("preview", params["model"], params)
    if not (OUT / "preview.png").is_file():
        fail("F3D drew no out/preview.png")


# -- mesh.collision: a mesh repaired, split into convex hulls and dropped in MuJoCo, then judged --------------------

MESH_ABSENT = ("this image's graphics interpreter has no mesh preparation set (CoACD, manifold3d, rtree, SciPy and "
               "NetworkX beside trimesh and MuJoCo in /opt/tools/gfx): it arrives with the next image bake")


def verb_tokens_build(spec: Mapping[str, Any]) -> None:
    """One token file to one file a platform with Style Dictionary (``node`` and its CLI), then ``tokens_check.judge``:
    ``out/tokens-report.json``. A file that misses a token or writes one twice fails the call; the native-platform
    warnings (a px size read as rem, a value with no native literal) are reported, not failed."""
    import tempfile  # noqa: PLC0415

    tc = _beside(Path(__file__).with_name("tokens_check.py"))
    params = own_params(spec)
    node, cli = _folder("node"), _folder("style-dictionary")
    if node is None or cli is None or not cli.is_file():
        refuse_in_image("tokens.build needs Style Dictionary, which this image does not carry")
    platforms = list(params.get("platforms") or ["css", "js", "ios-swift", "android"])
    try:
        doc = json.loads(Path(params["tokens"]).read_text())
    except ValueError as error:
        fail(f"the token file is not JSON: {error}")
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        cfg = Path(folder) / "config.json"
        cfg.write_text(json.dumps(tc.config(params["tokens"], platforms)))
        run([str(node), str(cli), "build", "--config", str(cfg)])
    written = {}
    for name in platforms:
        path = Path(tc.PLATFORMS[name][1])
        if not path.is_file():
            fail(f"Style Dictionary wrote no {path}")
        written[name] = path.read_text()
    report = tc.judge(doc, written)
    (OUT / "tokens-report.json").write_text(json.dumps(report, sort_keys=True, indent=1) + "\n")
    missed = {name: p for name, p in report["platforms"].items() if not p["ok"]}
    if missed:
        fail("not every token appears once in each output: " + "; ".join(
            f"{p['file']} declares {p['declared']} of {report['tokens']}" + (f", twice: {', '.join(p['twice'])}" if p["twice"] else "")
            for p in missed.values()))


def verb_mesh_collision(spec: Mapping[str, Any]) -> None:
    """The call's mesh made collision geometry and measured (``worker/mesh_collision.py`` in the graphics
    interpreter), then ``collision_check.metrics``: ``out/metrics.json`` (and its copy in the op's own folder). A mesh
    the script refused by name fails the call with that name (``NOT_IN_IMAGE`` as a refusal)."""
    params = own_params(spec)
    script = Path(__file__).resolve().parent / "mesh_collision.py"
    python = _folder("python.gfx")
    if python is None or not python.is_file() or not script.is_file():
        refuse_in_image(MESH_ABSENT)
    OUT.mkdir(exist_ok=True)
    run([str(python), "-I", str(script), params["mesh"], str(OUT.resolve()),
         json.dumps({k: params[k] for k in ("scale", "threshold", "max_hulls", "density", "primitives") if k in params})])
    facts_file = OUT / "facts.json"
    if not facts_file.is_file():
        fail("mesh_collision.py wrote no out/facts.json")
    facts = json.loads(facts_file.read_text())
    refused_by = facts.get("refused") if isinstance(facts, Mapping) else None
    if isinstance(refused_by, Mapping):
        if refused_by.get("code") == "NOT_IN_IMAGE":
            refuse_in_image(f"{MESH_ABSENT} ({refused_by.get('reason')})")
        fail(f"{refused_by.get('code')}: {refused_by.get('reason')}")
    check = _beside(Path(__file__).with_name("collision_check.py"))
    rr = _beside(Path(__file__).resolve().parents[1] / "run_record.py")
    try:
        doc = check.metrics("mesh.collision", facts, params, rr,
                            inputs={params["mesh"]: hashlib.sha256(Path(params["mesh"]).read_bytes()).hexdigest()},
                            code_digest=hashlib.sha256(Path(check.__file__).read_bytes() + script.read_bytes()).hexdigest())
    except (check.CollisionFactsError, ValueError) as error:
        fail(f"the collision facts do not read: {error}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    NOTES["score"], NOTES["verdict"] = doc["score"], doc["verdict"]
    NOTES["blockers_failed"] = doc["blockers_failed"]


# -- measure.mesh_match: a candidate mesh against a reference, six silhouettes and Chamfer, then judged ------------------

MATCH_ABSENT = ("this image's graphics interpreter has no mesh measuring set (trimesh, SciPy and Pillow in "
                "/opt/tools/gfx): it arrives with the next image bake")


def verb_mesh_match(spec: Mapping[str, Any]) -> None:
    """The call's candidate measured against its reference (``worker/mesh_match.py`` in the graphics interpreter),
    then ``mesh_match_check.metrics``: ``out/metrics.json`` (and its copy in the op's own folder). A mesh the script
    refused by name fails the call with that name (``NOT_IN_IMAGE`` as a refusal)."""
    params = own_params(spec)
    script = Path(__file__).resolve().parent / "mesh_match.py"
    python = _folder("python.gfx")
    if python is None or not python.is_file() or not script.is_file():
        refuse_in_image(MATCH_ABSENT)
    OUT.mkdir(exist_ok=True)
    run([str(python), "-I", str(script), params["candidate"], params["reference"], str(OUT.resolve()),
         json.dumps({k: params[k] for k in ("align", "candidate_scale", "view_size", "samples") if k in params})])
    facts_file = OUT / "facts.json"
    if not facts_file.is_file():
        fail("mesh_match.py wrote no out/facts.json")
    facts = json.loads(facts_file.read_text())
    refused_by = facts.get("refused") if isinstance(facts, Mapping) else None
    if isinstance(refused_by, Mapping):
        if refused_by.get("code") == "NOT_IN_IMAGE":
            refuse_in_image(f"{MATCH_ABSENT} ({refused_by.get('reason')})")
        fail(f"{refused_by.get('code')}: {refused_by.get('reason')}")
    check = _beside(Path(__file__).with_name("mesh_match_check.py"))
    rr = _beside(Path(__file__).resolve().parents[1] / "run_record.py")
    names = (params["candidate"], params["reference"])
    try:
        doc = check.metrics("measure.mesh_match", facts, params, rr,
                            inputs={n: hashlib.sha256(Path(n).read_bytes()).hexdigest() for n in names},
                            code_digest=hashlib.sha256(Path(check.__file__).read_bytes() + script.read_bytes()).hexdigest())
    except (check.MeshMatchFactsError, ValueError) as error:
        fail(f"the mesh match facts do not read: {error}")
    text = json.dumps(doc, sort_keys=True, indent=1) + "\n"
    (OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    NOTES["score"], NOTES["verdict"] = doc["score"], doc["verdict"]
    NOTES["blockers_failed"] = doc["blockers_failed"]


# -- chem.run and chem.measure: RDKit, ASE, tblite, PySCF, Cantera and pymatgen in the chemistry interpreter ----------

CHEM_ABSENT = ("this image has no chemistry interpreter (RDKit, ASE, tblite, PySCF, Cantera, pymatgen, PoseBusters, "
               "spyrmsd and MDAnalysis at /opt/tools/chem): it arrives with the next image bake")


def _chem(verb: str, spec: Mapping[str, Any]) -> None:
    """``worker/chem_run.py <verb> <spec>`` in the chemistry interpreter, refused ``NOT_IN_IMAGE`` without one."""
    script = Path(__file__).resolve().parent / "chem_run.py"
    python = _folder("python.chem")
    if python is None or not python.is_file() or not script.is_file():
        refuse_in_image(CHEM_ABSENT)
    OUT.mkdir(exist_ok=True)
    run([str(python), "-I", str(script), verb, json.dumps({**spec, "params": own_params(spec)}, sort_keys=True)],
        env={**os.environ, "MPLBACKEND": "Agg"})


def verb_chem_run(spec: Mapping[str, Any]) -> None:
    """``chem.run``: molecules built, relaxed and moved, or the call's script: ``out/result.json`` and
    ``out/report.json``."""
    _chem("make", spec)
    for name in ("result.json", "report.json"):
        if not (OUT / name).is_file():
            fail(f"chem_run.py wrote no out/{name}")


def verb_chem_measure(spec: Mapping[str, Any]) -> None:
    """``chem.measure``: the run graded, ``out/metrics.json`` and its copy in the op's own folder."""
    _chem("measure", spec)
    metrics = OUT / "metrics.json"
    if not metrics.is_file():
        fail("chem_run.py wrote no out/metrics.json")
    text = metrics.read_text()
    doc = json.loads(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    NOTES["score"], NOTES["verdict"] = doc.get("score"), doc.get("verdict")
    NOTES["blockers_failed"] = doc.get("blockers_failed")


# -- previs.render, matte.render and board.from_previs: a scene text built in Blender, rendered and checked ---------

def previs_module():
    return _beside(Path(__file__).with_name("previs.py"))


def board_module():
    return _beside(Path(__file__).with_name("board.py"))


#: The longest the comparison with approved pictures may take (s): two shots took 41 s (22 Dec 2026).
COMPARE_S = 180


def compare_pictures(scene: Path) -> None:
    """``set_match.py`` on the rendered frames. It only warns, so its end never costs the caller the render: whatever goes
    wrong stands in the log, no ``match.json`` stays, and the report says that the pictures were not read."""
    kept = OUT / "match.json"
    kept.unlink(missing_ok=True)
    argv = [TOOLS["python.vision"], "-I", str(Path(__file__).resolve().with_name("set_match.py")), str(scene), str(OUT),
            str(MODELS or "/opt/tools/models")]
    print("$ " + " ".join(argv)[:2000], flush=True)
    try:
        code = subprocess.run(argv, stdin=subprocess.DEVNULL, timeout=COMPARE_S).returncode
        why = f"it ended with {code}" if code else ""
    except (OSError, subprocess.TimeoutExpired) as error:
        why = str(error)
    if why:
        kept.unlink(missing_ok=True)
        print(f"the approved pictures were not compared: {why[:400]}", flush=True)


def verb_previs(op: str) -> Callable[[Mapping[str, Any]], None]:
    """``worker/previs_build.py`` in Blender on the call's validated scene (``previs.prepare``), then the checks on
    what it dumped and rendered (``previs.score``): ``out/metrics.json`` and its copy in the op's own folder."""
    def go(spec: Mapping[str, Any]) -> None:
        pv = previs_module()
        params = own_params(spec)
        script = Path(__file__).resolve().parent / "previs_build.py"
        if not script.is_file() or not blender_here():
            refuse_in_image("this engine has no Blender or no previs_build.py (render setup --only blender fetches both)")
        try:
            prepared = pv.prepare(op, params, spec.get("inputs") or [])
        except pv.PrevisFailure as failure:
            fail(str(failure))
        work = Path(".previs")
        work.mkdir(exist_ok=True)
        (work / "scene.json").write_text(json.dumps(prepared["doc"], sort_keys=True))
        OUT.mkdir(exist_ok=True)
        run([TOOLS["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", "--python-exit-code", "3", "--python", str(script),
             "--", "matte" if op == "matte.render" else "previs", str(work / "scene.json"), str(OUT),
             prepared["tier"], prepared["render"], str(prepared["samples"]),
             ",".join(str(f) for f in prepared["frames"]) or "-", TOOLS["ffmpeg"] if prepared.get("guides") else "-"])
        if any(s.get("picture") for s in prepared["doc"].get("shots") or []):   # the approved pictures are read beside it
            compare_pictures(work / "scene.json")
        try:
            doc = pv.score(op, prepared, str(OUT), params["scene"], os.environ.get("RENDER_OP_RUN"))
        except pv.PrevisFailure as failure:
            fail(str(failure))
        NOTES["score"] = doc["score"]
        NOTES["verdict"] = doc["verdict"]
    return go


def verb_board(spec: Mapping[str, Any]) -> None:
    """``board.from_previs``: the panel sheet, page and animatic timeline from previs frames (``worker/board.py``)."""
    bd = board_module()
    try:
        doc = bd.run(own_params(spec), spec.get("inputs") or [], TOOLS.get("caption-font"),
                     os.environ.get("RENDER_OP_RUN"))
    except bd.BoardFailure as failure:
        fail(str(failure))
    NOTES["score"] = doc["score"]
    NOTES["verdict"] = doc["verdict"]


def motion_folder() -> Path:
    root = _folder("motion")
    if root is None or not (root / "index.json").is_file() or not (root / "library.npz").is_file():
        refuse_in_image(MOTION_ABSENT)
    return root


def verb_motion_match(spec: Mapping[str, Any]) -> None:
    """``motion.match``: ``worker/motion_library.py`` over the image's motion library, in this process (numpy)."""
    root = motion_folder()
    ml = _beside(Path(__file__).with_name("motion_library.py"))
    params = own_params(spec)
    try:
        report = ml.run(params, root, OUT)
    except (ml.LibraryError, ml.mc.MotionError) as error:
        fail(str(error))
    NOTES["strips"] = report["strips"]
    NOTES["point_miss_max_m"] = report["point_miss_max_m"]


def verb_motion_retarget(spec: Mapping[str, Any]) -> None:
    """``worker/motion_build.py`` in Blender, with the call's spec written beside it (the options file read here)."""
    script = Path(__file__).resolve().parent / "motion_build.py"
    if not script.is_file() or not blender_here():
        refuse_in_image("this engine has no Blender or no motion_build.py (render setup --only blender fetches both)")
    params = own_params(spec)
    options = {}
    if params.get("options"):
        try:
            options = json.loads(Path(params["options"]).read_text())
        except (OSError, ValueError) as error:
            fail(f"options is not a JSON file: {error}")
        if not isinstance(options, dict):
            fail("options is a JSON object {schema?, bone_map?, cleanup?}")
    build = {"figure": str(Path(params["figure"]).resolve()), "options": options, "name": params.get("name", "motion"),
             "animation": params.get("animation"), "fps": params.get("fps"), "out": str(OUT.resolve())}
    if params.get("strips"):
        build.update(strips=str(Path(params["strips"]).resolve()), library=str(motion_folder()))
    else:
        build["source"] = str(Path(params["source"]).resolve())
    Path(".motion_build.json").write_text(json.dumps(build))
    OUT.mkdir(exist_ok=True)
    run([TOOLS["blender"], "-b", "--factory-startup", "--disable-autoexec", "-noaudio", "--python-exit-code", "3", "--python", str(script),
         "--", str(Path(".motion_build.json").resolve())])
    if not (OUT / "report.json").is_file():
        fail("motion_build.py wrote no out/report.json")


#: ``media.fetch``: the default and the longest video it takes, and yt-dlp's words for a video it may not fetch
#: signed out (``VIDEO_UNAVAILABLE``) and for a refusal of this machine (``VIDEO_REFUSED``, the caller falls back).
FETCH_MAX_HEIGHT, FETCH_MAX_SECONDS = 720, 1200
FETCH_UNAVAILABLE = ("private video", "video unavailable", "members-only", "join this channel", "age-restricted",
                     "inappropriate for some users", "has been removed", "this live event", "premieres in")
FETCH_REFUSED = ("sign in to confirm", "not a bot", "http error 403", "http error 429", "too many requests")
FETCH_INFO_KEYS = ("id", "title", "channel", "channel_id", "uploader_id", "duration", "upload_date", "view_count",
                   "like_count", "comment_count", "width", "height", "fps", "vcodec", "acodec")


def _fetch_reason(text: str) -> str:
    low = text.lower()
    if any(word in low for word in FETCH_REFUSED):
        return "VIDEO_REFUSED"
    if any(word in low for word in FETCH_UNAVAILABLE):
        return "VIDEO_UNAVAILABLE"
    return "VIDEO_FAILED"


def verb_media_fetch(spec: Mapping[str, Any]) -> None:
    """``media.fetch``: one public YouTube video by id with yt-dlp, in this process (the tool venv carries it), signed
    out, no cookie, no proxy: ``out/video.mp4`` (the best MP4 video at most ``max_height`` merged with its best M4A
    audio by the image's FFmpeg, else the best single MP4) and ``out/info.json`` (``FETCH_INFO_KEYS``). The machine
    reaches only YouTube's hosts (``ops.PUBLIC_VIDEO``). A failure's message starts with its reason
    (``_fetch_reason``)."""
    try:
        import yt_dlp  # noqa: PLC0415 - only this verb needs it, and only the tool venv carries it
    except ImportError:
        refuse_in_image("this image carries no yt-dlp (render_cpu.sh's tool venv, 14 Dec 2026)")
    params = own_params(spec)
    video_id = str(params["video_id"])
    height = int(params.get("max_height") or FETCH_MAX_HEIGHT)
    longest = int(params.get("max_seconds") or FETCH_MAX_SECONDS)
    url = f"https://www.youtube.com/watch?v={video_id}"
    fresh(OUT / "video.mp4", OUT / "info.json")
    options = {
        "quiet": True, "no_warnings": False, "noprogress": True, "noplaylist": True, "cachedir": False,
        "outtmpl": {"default": str(OUT / "video.%(ext)s")}, "merge_output_format": "mp4",
        "format": (f"bv*[ext=mp4][height<={height}]+ba[ext=m4a]/b[ext=mp4][height<={height}]"
                   f"/bv*[height<={height}]+ba/b[height<={height}]/b"),
        "ffmpeg_location": FFMPEG, "js_runtimes": {"node": {"path": shutil.which("node") or "/usr/local/bin/node"}},
        "remote_components": [], "socket_timeout": 30, "retries": 3, "fragment_retries": 3,
        # The machine's own trust store, which holds its network's certificate authority; certifi's list does not.
        "compat_opts": {"no-certifi"},
        "match_filter": yt_dlp.utils.match_filter_func(f"duration <= {longest} & !is_live"),
    }
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
    except Exception as error:  # noqa: BLE001 - yt-dlp's own errors are many classes; the reason is in the words
        text = str(error)
        fail(f"{_fetch_reason(text)}: {video_id}: {text[-300:]}")
    if not info:
        fail(f"VIDEO_UNAVAILABLE: {video_id}: longer than {longest} s, or live")
    made = sorted(p for p in OUT.glob("video.*") if p.is_file())
    if not made:
        fail(f"VIDEO_FAILED: {video_id}: yt-dlp wrote no file")
    if made[0].name != "video.mp4":   # a stream with no MP4 form: rewrapped by the image's FFmpeg, never re-encoded
        run([FFMPEG, "-nostdin", "-hide_banner", "-y", "-i", str(made[0]), "-c", "copy", "-movflags", "+faststart",
             str(OUT / "video.mp4")])
        for extra in made:
            if extra.name != "video.mp4":
                extra.unlink()
    kept = {key: info.get(key) for key in FETCH_INFO_KEYS}
    write_new(OUT / "info.json", json.dumps(kept, indent=1, sort_keys=True))
    NOTES["video_id"] = video_id
    NOTES["duration"] = info.get("duration")
    NOTES["height"] = info.get("height")


def verb_character_reference(spec: Mapping[str, Any]) -> None:
    """Keep the people checks in the same isolated interpreter as the frame picker."""
    module = _beside(Path(__file__).with_name("reference_footage.py"))
    consent = _beside(Path(__file__).with_name("consent_record.py"))
    speech = _beside(Path(__file__).with_name("character_speech.py"))
    try:
        report = module.run(own_params(spec), TOOLS, consent, speech, carries())
    except consent.ConsentRefusal as refusal:
        raise ToolRefusal("BAD_REQUEST", str(refusal)) from None
    except module.Absent as absent:
        refuse_in_image(str(absent))
    except module.Failure as failure:
        fail(str(failure))
    NOTES.update({"mode": report["mode"], "passed": report["passed"]})


def verb_pose_track(spec: Mapping[str, Any]) -> None:
    """``video.pose_track``: ``worker/pose_track.py`` with the image's models folder and FFmpeg, in this process."""
    pt = _beside(Path(__file__).with_name("pose_track.py"))
    if MODELS is None:
        refuse_in_image("this image names no models folder")
    try:
        report = pt.run({"params": own_params(spec), "ffmpeg": FFMPEG, "ffprobe": FFPROBE, "models": str(MODELS)})
    except pt.TrackAbsent as absent:
        refuse_in_image(str(absent))
    except pt.TrackFailure as failure:
        fail(str(failure))
    NOTES["frames"] = report["frames"]
    NOTES["frames_with_body"] = report.get("frames_with_body")
    NOTES["frames_with_face"] = report.get("frames_with_face")


def verb_head_fit(spec: Mapping[str, Any]) -> None:
    """``face.head_fit``: ``worker/head_fit.py`` with the image's models folder and FFmpeg, in this process."""
    hf = _beside(Path(__file__).with_name("head_fit.py"))
    if MODELS is None:
        refuse_in_image("this image names no models folder")
    try:
        doc = hf.run({"params": own_params(spec), "ffmpeg": FFMPEG, "ffprobe": FFPROBE, "models": str(MODELS)})
    except hf.FitAbsent as absent:
        refuse_in_image(str(absent))
    except hf.FitFailure as failure:
        fail(str(failure))
    NOTES["frames"] = doc["frames"]
    NOTES["frames_with_face"] = doc["frames_with_face"]


def verb_camera_solve(spec: Mapping[str, Any]) -> None:
    """``video.camera_solve``: ``worker/camera_solve.py`` with the image's AliceVision, FFmpeg and Blender (which runs
    ``camera_solve_blend.py``), in this
    process. An unreliable solve writes its outputs and fails ``CAMERA_SOLVE_UNRELIABLE`` by name."""
    cs = _beside(Path(__file__).with_name("camera_solve.py"))
    rr = _beside(Path(__file__).resolve().parents[1] / "run_record.py")
    root = _folder("alicevision")
    if root is None or not (root / "bin" / "aliceVision_globalSfM").is_file():
        refuse_in_image("this image has no AliceVision (/opt/tools/alicevision): it arrives with the next image bake")
    script = Path(__file__).resolve().parent / "camera_solve_blend.py"
    if not script.is_file() or not blender_here():
        refuse_in_image("this engine has no Blender or no camera_solve_blend.py (render setup --only blender fetches both)")
    params = own_params(spec)
    named = [params["video"]] if "video" in params else list(params.get("frames") or ())
    try:
        report = cs.run({"params": params, "ffmpeg": FFMPEG, "ffprobe": FFPROBE, "alicevision": str(root),
                         "blender": TOOLS["blender"], "blend_script": str(script), "rr": rr, "execute": run, "capture": capture_output, "out": str(OUT),
                         "work": ".camera_solve",
                         "inputs": {name: hashlib.sha256(Path(name).read_bytes()).hexdigest() for name in named},
                         "code_digest": hashlib.sha256(Path(cs.__file__).read_bytes()).hexdigest()})
    except cs.SolveUnreliable as unreliable:
        raise ToolRefusal(cs.UNRELIABLE, str(unreliable)) from None
    except cs.SolveFailure as failure:
        fail(str(failure))
    finally:
        metrics = OUT / "metrics.json"
        folder = os.environ.get("RENDER_OP_RUN")
        if metrics.is_file() and folder and Path(folder).is_dir():
            (Path(folder) / "metrics.json").write_text(metrics.read_text())
    NOTES["frames"], NOTES["solved"], NOTES["points"] = report["frames"], report["solved"], report["points"]
    NOTES["score"], NOTES["verdict"] = report["metrics"]["score"], report["metrics"]["verdict"]


def verb_puppet_render(spec: Mapping[str, Any]) -> None:
    """``puppet.render``: ``worker/puppet.py`` with the call's files and the image's FFmpeg and default codec."""
    pu = _beside(Path(__file__).with_name("puppet.py"))
    try:
        report = pu.run({"params": own_params(spec), "ffmpeg": FFMPEG, "codec": default_video(carries()),
                         "files": list(spec.get("inputs") or ())})
    except pu.PuppetFailure as failure:
        fail(str(failure))
    NOTES["frames"] = report["frames"]
    NOTES["video"] = report["video"]


#: ``image.pixel_clean``'s preview: the first cleaned frame scaled up by a whole number to about this many px a side.
PIXEL_PREVIEW_SIDE = 512


def verb_pixel_clean(spec: Mapping[str, Any]) -> None:
    """``image.pixel_clean``: ``worker/pixel_clean.mjs`` (``@xprite/pixelate``) on the call's pictures, all one size.
    ``recover`` finds the pixel grid an image generator drew on and gives its art at 1x; ``convert`` pixelates any
    picture at ``cells`` columns. Every frame shares one grid and one palette. One frame writes ``out/pixel.png``, more
    write ``out/frames/0001.png``...; ``out/preview.png`` is the first frame scaled up whole, and ``out/pixel.json`` holds
    the size, the grid, the palette and each frame's own reading. A grid the frames do not agree on refuses the call
    ``PIXEL_GRID_UNRELIABLE``."""
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    xprite = TOOLS.get("xprite")
    if not xprite or not Path(xprite).is_dir():
        refuse_in_image("this image carries no @xprite/pixelate")
    p = own_params(spec)
    names = [str(name) for name in p["frames"]]
    pictures = []
    for name in names:
        try:
            with Image.open(name) as picture:
                pictures.append(picture.convert("RGBA"))
        except (OSError, ValueError) as error:
            fail(f"{name} is not a picture this image reads: {error}")
    sizes = sorted({picture.size for picture in pictures})
    if len(sizes) > 1:
        fail(f"the frames are not one size ({', '.join(f'{w}x{h}' for w, h in sizes[:4])}): give frames of one size")
    work = Path("pixel_clean")
    work.mkdir(exist_ok=True)
    frames = []
    for index, picture in enumerate(pictures):
        source = work / f"{index:04d}.rgba"
        source.write_bytes(picture.tobytes())
        frames.append({"in": str(source), "out": str(work / f"{index:04d}.out"), "width": picture.width,
                       "height": picture.height})
    mode = str(p.get("mode") or "recover")
    job: dict[str, Any] = {"xprite": xprite, "mode": mode, "frames": frames, "cells": int(p.get("cells") or 64)}
    if p.get("colors") is not None:
        job["colors"] = int(p["colors"])
    if p.get("palette"):
        job["palette"] = [[int(str(c).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)] for c in p["palette"]]
    (work / "job.json").write_text(json.dumps(job))
    said = capture_output([TOOLS["node"], str(Path(__file__).with_name("pixel_clean.mjs")), str(work / "job.json")])
    doc = json.loads(said.strip().splitlines()[-1])
    if not doc.get("ok"):
        if doc.get("code") == "PIXEL_GRID_UNRELIABLE":
            NOTES["frames"] = doc.get("frames")
            raise ToolRefusal("PIXEL_GRID_UNRELIABLE", str(doc.get("message")))
        fail(f"pixel_clean.mjs: {doc.get('message')}")
    cols, rows = int(doc["cols"]), int(doc["rows"])
    OUT.mkdir(exist_ok=True)
    arts = [Image.frombytes("RGBA", (cols, rows), Path(frame["out"]).read_bytes()) for frame in frames]
    if len(arts) == 1:
        arts[0].save(OUT / "pixel.png")
    else:
        (OUT / "frames").mkdir(exist_ok=True)
        for index, art in enumerate(arts, 1):
            art.save(OUT / "frames" / f"{index:04d}.png")
    scale = max(1, PIXEL_PREVIEW_SIDE // max(cols, rows))
    arts[0].resize((cols * scale, rows * scale), Image.NEAREST).save(OUT / "preview.png")
    palette = ["#%02x%02x%02x" % tuple(c[:3]) for c in doc["palette"]]
    (OUT / "pixel.json").write_text(json.dumps({"mode": mode, "cols": cols, "rows": rows, "frames": len(arts),
                                                "palette": palette, "grid": doc.get("grid"),
                                                "readings": doc.get("frames")}, indent=1))
    NOTES["cols"], NOTES["rows"], NOTES["colors"] = cols, rows, len(palette)


VERBS = {"capture": verb_capture, "capture_gpu": verb_capture_gpu, "capture_join": verb_capture_join, "snapshot": verb_snapshot, "glsl": verb_glsl, "lottie": verb_lottie,
         "manim": verb_manim, "probe": verb_probe, "join": verb_join, "transcribe": verb_transcribe,
         "pdf": verb_pdf, "convert": verb_convert, "trace": verb_trace, "cutout": verb_cutout, "sheet": verb_sheet,
         "edit": verb_edit, "audio_measure": verb_audio_measure, "loudness": verb_loudness, "ocio_lut": verb_ocio_lut,
         "frames": verb_frames, "evidence": verb_evidence, "concat": verb_concat, "rembg": verb_rembg, "detect": verb_detect, "segment": verb_segment,
         "video_segment": verb_video_segment, "verify": verb_verify, "face_replace": verb_face_replace,
         "voice_convert": verb_voice_convert, "clean": verb_clean, "face_match": verb_match("face_match"), "reframe": verb_match("reframe"), "hand_check": verb_match("hand_check"),
         "speaker_match": verb_match("speaker_match"), "depth": verb_match("depth"), "inpaint": verb_match("inpaint"), "depth_layers": verb_match("depth_layers"), "camera_move": verb_camera_move, "inpaint_clip": verb_region_fix("inpaint"), "remove_background_clip": verb_region_fix("remove_background"),
         **{f"measure_{name}": verb_measure(f"measure.{name}") for name in ("replay", "motion", "cuts", "layout", "visual",
                                                                             "text_match", "audio_match", "trace")},
         "measure_remake": verb_beside("remake.py", "rank"),
         "face_readback": verb_match("face_readback"), "human_build": verb_human_build,
         "character_reference": verb_character_reference, "pose_track": verb_pose_track, "head_fit": verb_head_fit, "media_fetch": verb_media_fetch, "puppet_render": verb_puppet_render, "pixel_clean": verb_pixel_clean,
         "video_camera_solve": verb_camera_solve,
         "blender_check": verb_blender_check, "rig_auto": verb_rig_auto, "face_shapes": verb_face_shapes,
         "cloth_drape": verb_cloth_drape, "model_sprite_sheet": verb_model_sprite_sheet,
         "kit_isometric": verb_kit_isometric, "rig_build": verb_rig_build, "rig_spring": verb_rig_spring, "nodes_build": verb_nodes_build, "face_visemes": verb_face_visemes, "motion_layer": verb_beside("people.py", "layer"), "motion_gesture": verb_beside("people.py", "gesture"), "measure_gesture": verb_beside("people.py", "measure"), "face_expression": verb_beside("people.py", "expression"), "speak_kokoro": verb_speak_kokoro, "cad_build": verb_cad_build, "model_preview": verb_model_preview,
         "tokens_build": verb_tokens_build, "mesh_collision": verb_mesh_collision, "mesh_match": verb_mesh_match, "chem_run": verb_chem_run, "chem_measure": verb_chem_measure,
         **{verb: verb_sound(verb) for verb in ("sound_cues", "music_midi", "music_render", "sound_patch",
                                                "sound_resample", "sound_measure", "sound_design", "foley_events",
                                                "mix_build", "sound_spatial", "score_from_cuts")},
         **{name: verb_voice(name) for name in ("line_check", "dialogue_time", "voice_consistency", "adr")},
         "story_compile": verb_story_compile, "interactive_play": verb_interactive_play,
         "material_synth": verb_material_synth,
         "previs_render": verb_previs("previs.render"), "matte_render": verb_previs("matte.render"),
         "board_from_previs": verb_board,
         "motion_match": verb_motion_match, "motion_retarget": verb_motion_retarget,
         "music_beats": verb_beside("music_read.py", "beats"), "music_sections": verb_beside("music_read.py", "sections"),
         "planar_track": verb_beside("planar_track.py", "track"),
         "words_align": verb_beside("words_align.py", "align"),
         "match": verb_people("match.py", "match"), "voice_clone": verb_people("voice_clone.py", "clone"), "portrait_speak": verb_people("portrait_speak.py", "speak"),
         "watermark": verb_people("watermark.py", "embed"), "watermark_read": verb_people("watermark.py", "read_mark"),
         "people_track": verb_beside("people_track.py", "track"),
         "corner_pin": verb_beside("planar_track.py", "pin"),
         "env_rollout": verb_beside("env_rollout.py", "rollout"),
         "policy_train": verb_beside("policy_train.py", "train"),
         "sensor_simulate": verb_beside("sensor_sim.py", "simulate"),
         "dataset_labels": verb_beside("dataset_labels.py", "labels"),

         "demo_generate": verb_beside("demo_generate.py", "generate"),
         "log_read": verb_beside("robot_logs.py", "read"), "log_write": verb_beside("robot_logs.py", "write"),
         "dataset_read": verb_beside("robot_logs.py", "dataset"),
         "data_read": verb_beside("data_read.py", "read"),
         "rl_train": verb_beside("policy_rl.py", "train"), "dataset_render": verb_beside("robot_pictures.py", "render"),
         "policy_chunks": verb_beside("robot_pictures.py", "chunks"), "labels_points": verb_beside("robot_tools.py", "labels"),
         "filter_state": verb_beside("robot_tools.py", "filter_state"), "export_fmu": verb_beside("robot_tools.py", "export_fmu"),
         "edit_export": verb_beside("edit_export.py", "export"),
         "sprite_pack": verb_beside("picture_tools.py", "pack"),
         "printability": verb_beside("print_check.py", "printability"),
         "cad_drawing": verb_beside("cad_drawing.py", "drawing"), "flipbook": verb_beside("flipbook.py", "flipbook"),
         "robot_fetch": verb_beside("robot_model.py", "fetch"), "robot_check": verb_beside("robot_model.py", "check"),
         "robot_convert": verb_beside("robot_model.py", "convert"), "ros2_export": verb_beside("robot_model.py", "ros2"),
         "mechanism": verb_beside("robot_model.py", "mechanism"),
         "font_bitmap": verb_beside("game_assets.py", "bitmap_font"),
         "font_msdf": verb_beside("game_assets.py", "msdf_font"),
         "sprite_tilemap": verb_beside("game_assets.py", "tilemap"), "sprite_slices": verb_beside("game_assets.py", "slices"),
         "model_bake": verb_model_bake, "lineart_svg": verb_lineart_svg, "rigid_drop": verb_rigid_drop, "volume_vdb": verb_volume_vdb,
         "scene_room": verb_beside("procgen.py", "room"), "scene_terrain": verb_beside("procgen.py", "terrain"),
         "scene_blocks": verb_beside("procgen.py", "blocks"), "measure_grain": verb_beside("look_tools.py", "grain"),
         "image_streamlines": verb_beside("look_tools.py", "streamlines"),
         "image_torn_edge": verb_beside("look_tools.py", "torn_edge"),
         "image_qrcode": verb_beside("qr_code.py", "make"),
         "film_lut": verb_beside("film_lut.py", "film_lut"),
         "puppet_export": verb_beside("puppet_export.py", "export"),
         "svg_morph": verb_beside("svg_morph.py", "morph"),
         "mesh_skin_transfer": verb_beside("skin_transfer.py", "transfer"),
         "liquid_surface": verb_beside("liquid_surface.py", "surface"),
         "chart_truth": verb_beside("chart_truth.py", "chart_truth"), "playtest": verb_beside("play_report.py", "playtest"),
         "tokens": verb_beside("token_check.py", "tokens"), "slides": verb_beside("slide_check.py", "slides"),
         "palette_lock": verb_beside("palette_lock.py", "lock"), "splat_path": verb_beside("splat_path.py", "camera_path"), "splat_animate": verb_beside("splat_path.py", "animate"), "splat_proxy": verb_beside("splat_path.py", "proxy"), "paint": verb_beside("paint.py", "paint"),
         "shadow_threshold": verb_beside("drawn_tools.py", "shadow"), "motion_step": verb_beside("drawn_tools.py", "step"),
         "point_track": verb_beside("drawn_tools.py", "track"), "svg_strokes": verb_beside("drawn_tools.py", "strokes"),
         "svg_simplify": verb_beside("svg_simplify.py", "simplify"), "camera_pose": verb_beside("camera_pose.py", "pose"), "png_shrink": verb_beside("png_shrink.py", "shrink"),
         "steady_style": verb_beside("drawn_tools.py", "steady"),
         "ink_flow": verb_beside("drawn_tools.py", "ink"), "anime_fx": verb_beside("drawn_tools.py", "fx"),
         "bots": verb_beside("play_bots.py", "bots"), "slides_write": verb_beside("slide_write.py", "write"),
         "marp": verb_beside("marp_deck.py", "render"), "vhs": verb_beside("vhs_tape.py", "record"), "tonemap": verb_beside("tonemap.py", "tonemap"),
         "mypaint": verb_beside("mypaint_paint.py", "paint"), "flow_raft": verb_beside("sea_raft_flow.py", "flow"), "master_match": verb_beside("master_match.py", "master"),
         "film_look": verb_beside("film_look.py", "film_look"),
         "credentials": verb_beside("media_credentials.py", "credentials"),
         "stretch": verb_beside("audio_stretch.py", "stretch"),
         "calibrate": verb_people("calibrate.py", "calibrate"),
         "image_hatch": verb_beside("style_frames.py", "hatch"), "image_boil": verb_beside("style_frames.py", "boil"),
         "image_datamosh": verb_beside("style_frames.py", "mosh"), "grade_measure": verb_beside("grade_scopes.py", "measure"),
         "report_build": verb_beside("report_build.py", "build"),
         "notebook_grade": verb_beside("notebook_grade.py", "grade"),
         "scene_compose": verb_beside("scene_compose.py", "compose"),
         "task_check": verb_beside("task_check.py", "check"),
         "robot_place": verb_beside("robot_arm.py", "place"), "robot_move": verb_beside("robot_arm.py", "move"),
         "robot_walk": verb_beside("robot_walk.py", "walk"), "robot_pose": verb_beside("robot_pose.py", "pose"),
         "contact_drake": verb_beside("contact_drake.py", "check"),
         "physics_assemble": verb_beside("assemble.py", "assemble"), "odometry": verb_beside("odometry_fit.py", "fit"),
         "fmu_run": verb_beside("fmu_run.py", "simulate"), "physics_keys": verb_beside("physics_keys.py", "keys"),
         "separate": verb_beside("stem_split.py", "split"),
         "isolate_voice": verb_people("voice_isolate.py", "isolate"),
         "audio_watermark": verb_people("audio_watermark.py", "mark"),
         "restore": verb_beside("speech_restore.py", "restore"),
         "image_dither": verb_beside("picture_tools.py", "dither"),
         "palette_lut": verb_beside("picture_tools.py", "palette_lut"),
         "print_export": verb_beside("print_export.py", "export"),
         "print_sheet": verb_beside("print_sheet.py", "impose"),
         "die_cut": verb_beside("die_cut.py", "cut"),
         "comic_balloons": verb_beside("comic_balloons.py", "place"), "watercolour": verb_beside("watercolour.py", "watercolour"),
         "cel_ink": verb_beside("cel_ink.py", "cel_ink"),
         "perspective": verb_beside("perspective.py", "perspective"),
         "spring": verb_beside("spring_motion.py", "spring"), "puppet_layers": verb_beside("puppet_layers.py", "build"),
         "video_transition": verb_beside("transition.py", "join")}


#: What a model session loads before its first call, per verb: the default BiRefNet for ``rembg``, Grounding DINO
#: for ``detect``, Grounding DINO with SAM 2.1 for the segment verbs (labels go through DINO first), and one
#: whisper-server holding the whisper model for ``transcribe``.
PRELOAD: dict[str, Callable[[], Any]] = {
    "rembg": lambda: rembg_session("birefnet-general"),
    "detect": dino,
    "segment": lambda: (dino(), sam_image()),
    "video_segment": lambda: (dino(), sam_video()),
    "transcribe": lambda: whisper_server(),
    "speaker_match": lambda: loaded("spkrec-ecapa-voxceleb", lambda: media_match_module().voice_ear(str(MODELS / "spkrec-ecapa-voxceleb"))),
}


def answer_request(verb: str, request: Any) -> dict[str, Any]:
    """One session request run in its folder on the loaded models: ``{seq, exit_code, error}``, with ``notes`` when
    the verb left any (``NOTES``)."""
    seq = request.get("seq") if isinstance(request, dict) else None
    if not isinstance(request, dict) or request.get("verb") != verb or not isinstance(request.get("spec"), dict) \
            or not isinstance(request.get("cwd"), str):
        return {"seq": seq, "exit_code": 2, "error": f"this session runs {verb}: a request is {{seq, verb, spec, cwd}}"}
    code, error = 0, None
    NOTES.clear()
    try:
        os.chdir(request["cwd"])
        OUT.mkdir(exist_ok=True)
        VERBS[verb](request["spec"])
    except ToolFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        code, error = 1, str(failure)[:500]
        refused(failure)
    except SystemExit as stop:
        code = stop.code if isinstance(stop.code, int) and stop.code else 1
        error = f"a tool exited {code}"
    except Exception as failure:  # noqa: BLE001 - one call's failure; the models stay loaded for the next
        traceback.print_exc(file=sys.stderr)
        code, error = 1, f"{type(failure).__name__}: {failure}"[:500]
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
    answer: dict[str, Any] = {"seq": seq, "exit_code": code, "error": error}
    if NOTES:
        answer["notes"] = dict(NOTES)
    return answer


def mark_answered(answer: dict) -> None:
    """Said on the log stream just before a call's answer: everything the call printed is before this line, and the
    server closes the call's log once it has read it (``session_server.ANSWERED``)."""
    if isinstance(answer.get("seq"), int):
        sys.stdout.flush()
        sys.stderr.flush()
        os.write(2, b"render_session: answered %d\n" % answer["seq"])


def serve(verb: str) -> int:
    """A model session's resident process (see the module docstring)."""
    if verb not in VERBS:
        print(f"usage: tool_run.py serve <{'|'.join(VERBS)}>", file=sys.stderr)
        return 2
    answers = os.fdopen(os.dup(1), "w", buffering=1)
    os.dup2(2, 1)   # a verb's prints go to the log stream, never into the answers
    started = time.monotonic()
    try:
        if verb in PRELOAD:
            PRELOAD[verb]()
    except Exception as failure:  # noqa: BLE001 - the session fails to load, by name
        traceback.print_exc(file=sys.stderr)
        answers.write(json.dumps({"hello": False, "error": f"{type(failure).__name__}: {failure}"[:500]}) + "\n")
        return 1
    answers.write(json.dumps({"hello": True, "verb": verb, "load_s": round(time.monotonic() - started, 3),
                              "models": sorted(LOADED)}) + "\n")
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except ValueError:
            request = None
        if isinstance(request, dict) and request.get("quit"):
            break
        answer = answer_request(verb, request)
        mark_answered(answer)
        answers.write(json.dumps(answer) + "\n")
    return 0


def refused(failure: ToolFailure) -> None:
    """A refusal by name goes in the notes as ``refused`` and ``message``, which the worker answers with."""
    if isinstance(failure, ToolRefusal):
        NOTES["refused"] = failure.code
        NOTES["message"] = str(failure)[:300]


def write_notes() -> None:
    """A one-shot run's ``NOTES`` to ``<RENDER_OP_RUN>/notes.json``, the op's own folder the worker reads after it."""
    folder = os.environ.get("RENDER_OP_RUN")
    if NOTES and folder and Path(folder).is_dir():
        (Path(folder) / "notes.json").write_text(json.dumps(NOTES, sort_keys=True))


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[0] == "serve":
        return serve(argv[1])
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: tool_run.py <{'|'.join(VERBS)}> <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    OUT.mkdir(exist_ok=True)
    try:
        VERBS[argv[0]](spec)
    except ToolFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        refused(failure)
        return 1
    finally:
        write_notes()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
