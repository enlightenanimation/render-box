"""Build the map an agent reads first: ``index.json`` (schema ``render.index.v1``) and ``llms.txt``.

    python3 docs/index/build_index.py            # rebuild the knowledge graph, then rewrite both files beside this script
    python3 docs/index/build_index.py --out DIR  # write the two files into DIR instead (the graph is left as it is)
    python3 docs/index/build_index.py --check    # exit 1 when the committed graph or files are stale

It is the one command after any change to a doc, skill, op, tool or example: it runs ``build_graph.py`` first, since
the index states the graph's counts (``build_graph.py`` alone still builds a private graph with ``--records``,
``--private`` and ``--out``).

It also sets the counts the guides state (the operations and skills in ``README.md``, the operations and areas in
``docs/ml-models.md``) from the same tree, so no count is written by hand; ``--check`` fails when one is stale.

Everything comes from the source tree, so the map never says more than the files do: the documents under ``docs/``,
the skills under ``skills/`` (their front matter, the stage line each stage skill carries, and the kit commands,
check ids, operations and tools their text names), the engine's offered and open operations (``ops.py``, the rows
``GET /render/ops`` shows, excluding internal and unoffered legacy rows), the tools of the open image (``images/open/MANIFEST.json``)
and the examples under ``examples/``. The output is deterministic: sorted, no clock, no host details, so a stale file
shows up as a diff. In a git checkout only tracked files count (``git ls-files``), so a local leftover never changes
the index; elsewhere, as in an exported copy with no history, the folders are walked.

Paths in both files are relative to the engine folder. The public repository keeps ``docs/``, ``skills/``,
``examples/`` and the top-level guides at its top and every other engine file under ``render/``; this script runs in
either layout and writes the same bytes. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import functools
import hashlib
import importlib
import importlib.util
import json
import re
import subprocess
import sys
import types
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

SCHEMA = "render.index.v1"
HERE = Path(__file__).resolve().parent
#: Folder and file names that are local leftovers, never part of the tree the index describes.
SKIP_NAMES = ("__pycache__", ".DS_Store")
INDEX_DIR = "docs/index"
#: The knowledge graph ``build_graph.py`` writes: ``graph.json`` and a page per node, listed by the graph itself.
GRAPH_DIR = "docs/graph"
#: One file a style; each is a node of the graph (``build_graph.py``), not a document of this index.
STYLES_DIR = "docs/styles"
#: The source decisions the graph was built from (``build_graph.py``): one per bookmark, post, project, repository and
#: file read inside them, and the public node each included one names. Served beside the graph (``guides.py``).
GRAPH_SOURCES = "docs/index/graph-sources.json"
#: Words shaped like a check id (two capitals and two digits) that are not one: ``RT60`` is a reverb time.
NOT_CHECK_IDS = frozenset({"RT60"})
OUTPUTS = ("index.json", "llms.txt", "llms-map.txt")
#: The retrieval benchmark's current scores (``graph_bench.py`` on ``graph-probes.json``), rewritten with the graph.
BENCH = "graph-bench.json"
#: Where an agent begins, in reading order, with the reason to read each.
START_HERE = (
    ("README.md", "What the engine does, shown in pictures, and where to begin."),
    ("docs/loop.md", "The eight steps every project follows: look first, look up, source only, one trigger, judge, climb."),
    ("docs/grid-list.md", "Every project type, style, simulation task type and physical system on one page, to pick from."),
    ("docs/agents.md", "Connecting an agent over MCP, the skills, worlds and sessions, and the studio kit."),
    ("skills/render-box-planning/SKILL.md", "Define the creative goal, find the method and style, and judge the result."),
    ("skills/render-box-worlds/SKILL.md", "Reopen or branch a project, render a numbered source version and compare results."),
    ("skills/render-box/SKILL.md", "The call flow every render uses: ops, inputs, calls, outputs, errors."),
    ("docs/first-render.md", "Installing the engine, one verified render, the usual snags and what it runs on."),
    ("skills/render-studio/SKILL.md", "The router for a staged film: picks the next stage, its route and skill."),
    ("skills/render-studio-frames-are-film/SKILL.md", "The owner rule every picture stage follows."),
    ("skills/render-studio-gates/SKILL.md", "How a gate decides: numbers first, then a batch of votes."),
)
#: Studio stages each tutorial exercises. The tutorials predate the staged pipeline and name no stage ids, so this
#: is a reviewed reading of what each one builds; change it with the tutorial.
#: A tutorial is an example folder with a ``build.py``; one not named here has no reviewed stage reading yet.
EXAMPLE_STAGES: Mapping[str, tuple[str, ...]] = {
    "one-day-of-tides": (),
    "the-last-train": (),
    "storm-front": (),
}
#: One sentence per example: what the film is and what it teaches. The docs list of the hosted Render Box shows it as
#: the example's description, so it is a reviewed reading of the example's README; change it with the example. An
#: example folder without one, or a sentence for a folder that is gone, stops the build.
EXAMPLE_SUMMARIES: Mapping[str, str] = {
    "the-iris": "A 26.7 s photoreal film: an old camera on a market stall wants somebody to look at it, and a lost balloon "
                "finally does; it teaches one mechanism driven by one number, the frame the iris closes.",
    "one-day-of-tides": "A 26 s photoreal film: a rowing boat left on a San Francisco mud bank at dawn, and a day's real "
                        "tide that stops ten centimetres short of floating it until a passing ship's wake does; it teaches "
                        "real data that decides, where one number takes the ship away and leaves the boat on the mud.",
    "weather-in-a-jar": "A 25 s photoreal film: a mouse on a hot windowsill wants a drink, and the only water is a storm "
                        "shut in a jar; it teaches one angle that decides where the rain falls, the way the glass cracks.",
    "the-last-train": "A 26 s photoreal film: a street rat on a rainy night platform wants the last train, and it brakes "
                      "in on the wet rails to stop with a door in front of it; it teaches a stop worked out once, where one "
                      "number for the rail's grip slides the door past the rat.",
    "the-last-train-nyc": "An 84 s photoreal companion to The Last Train: three rats and a night porter in an invented New "
                          "York station at 1:09 in the morning, each wanting something before the last train goes; it shows "
                          "24 shots and three plot lines that cross, all on one train schedule, made by Render Box calls its "
                          "README lists.",
    "cinematic-short": "A 10 s template, not yet a film: two people at a night bus shelter and two lines, planned as eight "
                       "stages that a coordinator runs as a world group (figures, voice, faces, motion, previs, board, "
                       "sound, mix); its plan.py checks the plan against the engine and prices it in machine time.",
    "courtyard-portal": "A 26.7 s photoreal film: a stone cat on a winter step wants the warm light, and a door in the wall "
                        "opens on summer; it teaches one number that moves a whole set, with a consequence decided by geometry.",
    "hover-rally": "A 26 s photoreal film: two toy hovercraft race up a dune at sundown, and the old one's fan dies "
                   "halfway; it teaches a game that decides and a film that draws, where one word of the input log moves "
                   "the craft, the cameras and the sound.",
    "smoke-and-silk": "A 26.7 s photoreal film: a moth wants a candle flame and a silk curtain reaches it first; it teaches "
                      "one clock for picture and sound, a forty-times slow motion whose wing sound slows on the same curve.",
    "chain-reaction": "A 26.8 s photoreal film: a mouse sends a lime into a run of dominoes to spring a cheese trap, and a "
                      "second mouse finishes the job; it teaches one physics bake as the source of every movement and every "
                      "knock.",
    "rain": "A 25 s photoreal film: a rubber duck wants rain, the storm carries it to a drain, and two yellow boots land "
            "first; it teaches one frame number that decides the ending, with the water and the splash made by code.",
    "seed-world": "A 26 s photoreal film: a dandelion seed blown towards a puddle after rain, a gust that puts it down in "
                  "a crack of soil instead, and the plant that grows there; it teaches a flight worked out once, where one "
                  "number leaves the seed stuck in the water and nothing grows.",
    "storm-front": "A 26 s photoreal film: an old weathercock on a barn has been rusted fast to east for years, and the "
                   "gust behind a storm front breaks it free; it teaches stick and slip worked out once, where one number "
                   "for the rust's hold leaves the cock pointing the wrong way.",
    "common": "The helpers every example driver shares, standard library only: the engine client, the scheduler, the "
              "report, and readers for PNG, WAV and PDF.",
}
#: What the map calls a machine-learning row that has run, and one that has not.
HAS_RUN, NOT_RUN = "has run", "not run yet"
#: Machine-learning work by what a person wants, the part wanted most first: the want, the operations that do it, the
#: skill to load (empty when there is none), what it needs, whether it has run, and what to know. This is a reviewed
#: reading. The flag is True only when that work has completed and passed a check, in the open image or, where the note
#: says so, on the hosted service; a model that only loads or is only timed has not run. Change a row with its proof.
ML_WORKFLOWS: tuple[tuple[str, tuple[str, ...], str, str, bool, str], ...] = (
    ("put a consented face on a shot", ("video.face_replace",), "render-box-identity", "CPU", True,
     "From an approved face plate. A still plate cannot move its mouth or eyes, and past 45 degrees of head turn only "
     "part of the face is replaced. In one dark shot the result did not match its donor by video.face_match (-0.11)."),
    ("give a take a consented voice", ("audio.voice_convert",), "render-box-identity", "CPU", True,
     "Same words, timing and number of samples. The model works below 11 kHz."),
    ("clean a noisy line, same length", ("audio.clean",), "render-box-identity", "CPU", True,
     "Steady noise, hum and room tone."),
    ("time the mouth shapes of a drawn or 3D character", (), "render-box-speech", "CPU, amd64 only", True,
     "Rhubarb's mouth cues. No finished film uses them yet."),
    ("animate a 3D face from a line (ARKit curves)", ("face.from_audio",), "render-studio-animation", "GPU", True,
     "Hosted service, Audio2Face-3D on L4. A line produces facial curves, jaw, tongue and eye motion. Check lip timing with face.readback."),
    ("build an open 3D person with an ARKit face", ("human.build",), "render-studio-animation", "CPU", True,
     "MPFB2 and MakeHuman assets build a Blender figure from a cast file. Check the exported face keys before animation."),
    ("put mocap or a library walk on a 3D figure", ("motion.retarget",), "render-studio-animation", "CPU", True,
     "Retarget BVH, FBX or glTF motion to a figure. Check foot locking, jitter, drift and joint limits."),
    ("walk a figure along a path from words", ("motion.match",), "render-studio-animation", "CPU", True,
     "Choose and join motion clips by intent and speed, then compare the result to the requested path."),
    ("capture a filmed person's body and face motion", ("video.pose_track",), "render-studio-animation", "CPU", True,
     "Read pose and facial landmarks. Check the exported motion with measure.motion."),
    ("solve a filmed plate's camera to lay CG on it", ("video.camera_solve",), "render-box-detect-track-depth", "CPU, amd64 only", True,
     "AliceVision produces camera poses, points and reprojection errors. Check CAMERA_SOLVE_UNRELIABLE before compositing."),
    ("animate a 2D cut-out puppet from curves, mocap or a voice", ("puppet.render",), "render-studio-animation", "CPU", True,
     "Drive layers and pivots with curves or motion. Inspect mouth swaps and check the motion trace."),
    ("check a rendered face moves with its line", ("face.readback",), "render-box-speech", "CPU", True,
     "Read the rendered landmarks and compare mouth motion to the soundtrack."),
    ("make a filmed face say a new line (lip sync)", ("video.lip_sync",), "render-box-identity", "GPU", True,
     "Hosted service, 1 Dec 2026: 81 frames of 720p in 65 s; before the encode nothing outside the lower face changed, and the mouth "
     "followed the line at 0.62 (-0.03 before), one frame early, on an invented face that was lit and front on. On a dark "
     "face in three-quarter view a spoken line gave 0.73 at no lag, where its own mouth already scored 0.79 three frames "
     "early, and its teeth were soft. A whispered line gave 0.26 on the lit face and 0.32 on the dark one: the whisper "
     "measured low, not the face. Not judged by a person yet."),
    ("perform a line to a direction (voice acting)", ("audio.speak",), "render-studio-voice", "GPU", True,
     "Hosted service, 1 Dec 2026. A GPU produced 9.5 s of speech in 94 s and 7.7 s in "
     "92 s; a transcript read back every word. Invented voices only; a voice described in words differs a little from "
     "run to run. Not listened to by a person yet."),
    ("direct a line word by word and check it back", ("audio.direct", "audio.line_check", "audio.dialogue_time",
     "audio.voice_consistency", "audio.adr"), "render-studio-voice", "CPU, GPU", True,
     "Hosted service, audio.direct speaks each phrase, then stretches, shifts and lifts each word to its direction; only pauses, pace and "
     "the spoken direction are real controls, and pitch, energy and stress are applied afterwards. audio.line_check, "
     "audio.dialogue_time, audio.voice_consistency and audio.adr read the result back (word error rate, word timing, "
     "turn gaps, same voice, a replaced line's fit)."),
    ("relight filmed footage", ("video.relight",), "render-studio-lighting", "GPU", True,
     "Hosted service, 1 Dec 2026: 48 frames of 720p in 38 s and in 40 s. It adds one light from estimated depth: no cast "
     "shadows, and the light in the shot stays, so on a very dark wide shot it changes little. A 3D scene of your own "
     "can be rendered again under other lamps."),
    ("grade from a reference picture with a learned model", ("video.grade_match",), "render-studio-grade-deliver", "GPU",
     True, "Hosted service, 1 Dec 2026: 4 s of 720p in 19 s. Colour only. The result's mean is held to the share of the "
     "way that strength asks for: a dark shot of lightness 27.4 came out at 22.2 for a reference of 22.9 at strength 1, "
     "where the first image's model alone went to 17.8, darker than both. Check skin."),
    ("speech to text with word times", ("audio.transcribe",), "render-box-speech", "CPU", True, "Captions come too."),
    ("find things by words and cut them out", ("image.detect", "image.segment"), "render-box-detect-track-depth",
     "CPU", True, "One picture."),
    ("follow things through a clip", ("video.segment",), "render-box-detect-track-depth", "CPU", True,
     "A matte and a cut-out for each thing. A person half hidden in the dark came back from a label as the head and a "
     "strip of coat, and from a box round all of him, or a point on each part that shows, as the head and the coat."),
    ("remove a background", ("image.remove_background",), "render-box-cutout-inpaint", "CPU", True, "Four models."),
    ("remove a thing and fill the hole", ("image.inpaint",), "render-box-cutout-inpaint", "CPU", True,
     "One picture. Hosted service, 1 Dec 2026: a seated figure removed from a 720p frame in 15 s, every pixel outside "
     "the mask, grown by four, unchanged. The fill is invented."),
    ("depth of a clip", ("video.depth",), "render-box-detect-track-depth", "CPU", True,
     "Hosted service, 1 Dec 2026: two shots, 24 frames of 720p each, in 25 s and 28 s. Relative depth, never metres."),
    ("pose and hands", (), "render-box-detect-track-depth", "CPU", True, "Checked on synthetic frames."),
    ("read the text in a picture", (), "render-box-read-text", "CPU", True, "A frame, a sign or a whole page."),
    ("check two faces are the same person", ("video.face_match",), "render-box-vision-measure", "CPU", True,
     "Hosted service, 1 Dec 2026: a clip against its own invented person 0.96, against two other invented people -0.13 "
     "and -0.01 (the same person is 0.363 and above). A measure, never proof of who someone is; no two real consented faces have been compared."),
    ("check two takes are the same speaker", ("audio.speaker_match",), "render-box-speech-recognition-detail", "CPU", True,
     "Hosted service, 1 Dec 2026: one invented voice in two moods 0.52, different voices 0.11 and 0.06 (the same speaker "
     "is 0.25 and above); in the image's own test a converted voice against its target 0.47. No two real consented voices have been compared."),
    ("upscale a clip", ("video.upscale",), "render-studio-grade-deliver", "GPU", True,
     "Hosted service, 1 Dec 2026: two shots, 25 frames of 720p to 1080p each, in 174 s and 171 s. Detail is invented: never evidence of what a "
     "camera saw."),
    ("make a clip's motion smoother", ("video.interpolate",), "render-studio-grade-deliver", "GPU", True,
     "Hosted service, 1 Dec 2026: two shots, 48 frames at 24 a second to 95 at 48, in 38 s and 40 s. Cut at shot changes first."),
    ("replace the light of filmed footage", (), "", "GPU", False,
     "No model and no operation: video.relight adds a light and cannot take the old one away."),
    ("put a consented face on a speaking close-up", (), "render-box-identity", "GPU", False,
     "No model and no operation: video.face_replace's plate cannot move its mouth or eyes."),
)
#: How text names a tool of the open image when its manifest name is not what people write. A pattern in backticks
#: matches only as code, for names that are also plain words.
TOOL_NAMES: Mapping[str, tuple[str, ...]] = {
    "aiohttp": ("aiohttp",), "av": ("PyAV",), "babylonjs": ("Babylon.js", "babylonjs"), "blender": ("Blender",),
    "chrome-headless-shell": ("Chrome", "Chromium", "chrome-headless-shell"), "d3": ("d3", "D3.js"),
    "deep-filter": ("DeepFilterNet", "deep-filter"), "openvoice-lite": ("OpenVoice",), "ffmpeg": ("ffmpeg", "ffprobe"),
    "glslang": ("glslang", "glslangValidator"), "graphviz": ("Graphviz",), "hyperframes": ("HyperFrames",),
    "librsvg": ("librsvg", "rsvg-convert"), "libvips": ("libvips", "`vips`"), "lottie-web": ("lottie-web", "Lottie"),
    "manim": ("Manim",), "manimpango": ("ManimPango",), "matplotlib": ("matplotlib",), "mediapipe": ("MediaPipe",),
    "mermaid-cli": ("Mermaid", "mermaid-cli"), "node": ("Node.js", "`node`"), "numpy": ("numpy",),
    "onnxruntime": ("onnxruntime", "ONNX Runtime"), "opencv-contrib-python": ("OpenCV", "cv2"),
    "openh264": ("OpenH264",), "p5": ("p5.js",), "pillow": ("Pillow", "PIL"), "pycairo": ("pycairo",),
    "python": ("python3", "`python`"), "rembg": ("rembg",), "resvg": ("resvg",), "tesseract-ocr": ("Tesseract",),
    "texlive": ("TeX Live", "LaTeX"), "three": ("three.js",), "torch": ("PyTorch", "`torch`"),
    "torchvision": ("torchvision",), "transformers": ("transformers",), "typst": ("Typst",),
    "util-linux-setpriv": ("setpriv",), "uv": ("`uv`", "uv run"), "vtracer": ("vtracer",),
    "whisper.cpp": ("whisper.cpp",), "whisper.cpp-server": ("whisper.cpp server", "whisper-server"),
    "thorvg-python": ("ThorVG", "thorvg"), "trimesh": ("trimesh",), "openimageio": ("OpenImageIO", "oiiotool"),
    "opencolorio": ("OpenColorIO", "OCIO"), "colour-science": ("colour-science",),
    "scenedetect": ("PySceneDetect", "scenedetect"), "mido": ("mido",), "pysubs2": ("pysubs2",),
    "opentimelineio": ("OpenTimelineIO", "OTIO"), "librosa": ("librosa",), "scikit-learn": ("scikit-learn", "sklearn"),
    "soundfile": ("soundfile",), "soxr": ("soxr",), "beat-this": ("beat_this", "beat-this"),
    "torchaudio": ("torchaudio",), "trackers": ("`trackers`",), "supervision": ("`supervision`",),
    "gltf-transform": ("glTF Transform", "gltf-transform"), "meshoptimizer": ("meshoptimizer",),
    "draco3dgltf": ("Draco", "draco3dgltf"), "gltf-validator": ("glTF Validator", "gltf-validator"),
    "sharp": ("`sharp`",), "sharp-libvips": ("sharp-libvips",), "rhubarb": ("Rhubarb",), "vmaf": ("vmaf", "libvmaf"),
    "fluidsynth": ("FluidSynth",), "musescore-general-soundfont": ("MuseScore General", "SoundFont"),
    "face_landmarker.task": ("Face Landmarker", "face_landmarker"),
    "ggml-small.bin": ("ggml-small",), "rembg-u2net": ("u2net", "U2-Net"), "rembg-isnet-general-use": ("isnet-general-use", "IS-Net"),
    "birefnet-general": ("birefnet-general", "BiRefNet general"),
    "birefnet-general-lite": ("birefnet-general-lite", "BiRefNet lite"),
    "sam2.1-hiera-small": ("SAM 2.1", "SAM 2", "sam2"), "grounding-dino-tiny": ("Grounding DINO", "grounding-dino"),
    "openvoice-v2-converter": ("OpenVoice V2", "OpenVoice"),
    "pose_landmarker_lite.task": ("Pose Landmarker", "pose_landmarker"),
    "pose_landmarker_full.task": ("Pose Landmarker", "pose_landmarker"),
    "hand_landmarker.task": ("Hand Landmarker", "hand_landmarker"),
    "depth-anything-v2-small": ("Depth Anything V2 Small", "depth-anything-v2-small"),
    "video-depth-anything-small": ("Video Depth Anything Small", "video-depth-anything-small"),
    "tone": ("Tone.js", "npm:tone", "`tone`"),
    "yunet-2023mar": ("YuNet",), "sface-2021dec": ("SFace",),
    "beat_this-final0": ("beat_this",), "beat_this-small0": ("beat_this",),
    "antv-infographic": ("AntV",), "inworld-voice-isolation": ("Inworld",), "pmtiles-js": ("PMTiles",),
    "sea-raft-code": ("SEA-RAFT",), "sea-raft-m-spring": ("SEA-RAFT",),
    "lavasr-v2-enhancer": ("LavaSR",), "lavasr-denoiser": ("LavaSR",),
}


# -- the tree, in either layout ---------------------------------------------------------------------------------------

def find_base(start: Path) -> tuple[Path, bool]:
    """The folder two levels above this script and whether it is the engine folder itself (the source tree) rather
    than the top of the public repository, where the engine sits in ``render/``."""
    base = start.parents[1]
    if (base / "ops.py").is_file():
        return base, True
    if (base / "render" / "ops.py").is_file():
        return base, False
    raise SystemExit(f"build_index: no engine beside {start}")


class Tree:
    """Engine-relative paths resolved to files in whichever layout this runs, so the output never depends on it."""

    def __init__(self, base: Path, source: bool, tracked: frozenset[str] | None = None) -> None:
        self.base, self.source = base, source
        self.engine = base if source else base / "render"
        self.tracked = tracked

    @functools.cached_property
    def top(self) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """The folders and files the public repository keeps at its top (``guides.TOP_FOLDERS``, ``TOP_FILES``)."""
        guides = load_engine_module(self, "guides")
        return guides.TOP_FOLDERS, guides.TOP_FILES

    def file(self, rel: str) -> Path:
        """The file at engine-relative ``rel``."""
        if self.source:
            return self.base / rel
        folders, files = self.top
        return self.base / rel if rel.split("/", 1)[0] in folders or rel in files else self.engine / rel

    def read(self, rel: str) -> str:
        """The text at ``rel``, or an empty string for a file that is not UTF-8 text."""
        try:
            return self.file(rel).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return ""

    def walk(self, rel: str) -> list[str]:
        """Every file under the folder ``rel``, engine-relative and sorted, minus hidden and cache files: the
        tracked ones when the tree is a git checkout, else every file on disk."""
        root = self.file(rel)
        found = []
        for path in root.rglob("*"):
            parts = path.relative_to(root).parts
            if path.is_file() and not any(p.startswith(".") or p in SKIP_NAMES for p in parts):
                found.append(f"{rel}/{'/'.join(parts)}")
        if self.tracked is not None:
            found = [f for f in found if self.file(f).relative_to(self.base).as_posix() in self.tracked]
        return sorted(found)

    @functools.cached_property
    def companion(self) -> dict[str, dict[str, list[str]]]:
        """Public exports keep names and catalogue references for the separately licensed Blender scripts.
        No network or installed copy of the scripts is needed to reproduce their index entries.
        """
        pin = self.engine / "blender_files.json"
        if self.source or not pin.is_file():
            return {}
        manifest = json.loads(pin.read_text(encoding="utf-8"))
        paths = {p for p in manifest["files"] if p.startswith(("examples/", "skills/"))}
        refs = manifest["guide_refs"]
        if set(refs) != paths or any(".." in Path(p).parts or not p.endswith(".py") for p in paths):
            raise ValueError("Blender guide references differ from the pinned companion files")
        return refs

    def guide_files(self, folder: str) -> tuple[list[str], list[str]]:
        """Only the core files supply local text, even after Blender setup has installed its scripts."""
        external = sorted(f for f in self.companion if f.startswith(folder + "/"))
        return [f for f in self.walk(folder) if f not in self.companion], external

    def children(self, rel: str, leaf: str) -> list[str]:
        """The names of the folders directly under ``rel`` that hold a listed file ``leaf`` (``SKILL.md``), sorted."""
        return sorted({f.split("/")[-2] for f in self.walk(rel) if f.count("/") == rel.count("/") + 2
                       and f.endswith("/" + leaf)})


def tracked_files(base: Path) -> frozenset[str] | None:
    """The files git tracks under ``base``, relative to it, or None when ``base`` is not a git checkout of the engine
    (no git, no repository, or a copy whose files git does not track), so the caller walks the folders instead."""
    try:
        done = subprocess.run(["git", "-C", str(base), "ls-files", "-z"], capture_output=True, check=False)
    except OSError:
        return None
    names = frozenset(n for n in done.stdout.decode("utf-8", "replace").split("\0") if n)
    marker = "ops.py" if (base / "ops.py").is_file() else "render/ops.py"
    return names if done.returncode == 0 and marker in names else None


# -- small text readers -----------------------------------------------------------------------------------------------

def first_sentence(text: str, limit: int = 240) -> str:
    """The first sentence of ``text`` on one line, cut at a word under ``limit`` characters, so a summary stays short."""
    flat = " ".join(text.split())
    match = re.search(r"(?<=[A-Za-z0-9)`\]])[.!?](?=\s|$)", flat)
    sentence = flat[: match.end()] if match else flat
    if len(sentence) <= limit:
        return sentence
    return sentence[: sentence.rfind(" ", 0, limit - 3)] + "..."


def title_of(text: str) -> str:
    """The first ``# `` heading of a Markdown text, or an empty string."""
    match = re.search(r"^# (.+)$", text, re.M)
    return match.group(1).strip() if match else ""


def headings_of(text: str) -> list[str]:
    """The ``## `` headings of a Markdown text outside code fences, the sections an agent can jump to."""
    found, fenced = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("## "):
            found.append(line[3:].strip())
    return found


def lead_paragraph(text: str) -> str:
    """The first plain paragraph after the title: what a document says it is for."""
    lines, started = [], False
    for line in text.splitlines():
        plain = line.strip()
        if not started:
            started = bool(plain) and not plain.startswith(("#", "---", "|", "```", "-", ">", "!["))
        if started:
            if not plain or plain.startswith(("#", "|", "```")):
                break
            lines.append(plain)
    return " ".join(lines)


def front_matter(text: str) -> dict[str, str]:
    """The ``key: value`` lines between a SKILL.md's opening ``---`` fences."""
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    pairs = (line.split(":", 1) for line in match.group(1).splitlines() if ":" in line)
    return {k.strip(): v.strip() for k, v in pairs}


def table_rows(text: str, columns: int) -> list[list[str]]:
    """The body rows of every Markdown table in ``text`` with exactly ``columns`` cells."""
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == columns and not set("".join(cells)) <= set("-: "):
            rows.append(cells)
    return rows


def unquote(cell: str) -> str:
    """A table cell without its code backticks."""
    return cell.replace("`", "").strip()


def named(text: str, pattern: str) -> bool:
    """Whether ``text`` names ``pattern``: a backticked pattern as code only, any other as a whole word. A name with
    capitals (``FFmpeg``, ``Rhubarb``) matches only as written, so a plain word such as "chrome" in "web-page chrome"
    is not the tool; an all-lower-case name matches in any case."""
    if pattern.startswith("`"):
        return pattern in text or ("`" + pattern.strip("`") + " ") in text
    flags = re.I if pattern == pattern.lower() else 0
    return re.search(rf"(?<![\w.-]){re.escape(pattern)}(?![\w-]|\.\w)", text, flags) is not None


# -- the engine's tables ----------------------------------------------------------------------------------------------

def load_engine_module(tree: Tree, dotted: str) -> types.ModuleType:
    """Import an engine module (``ops``, ``studio.cli``) as part of a private package rooted at the engine folder,
    so its relative imports work in either layout without touching ``sys.path``."""
    package = "_render_index_engine"
    if package not in sys.modules:
        root = types.ModuleType(package)
        root.__path__ = [str(tree.engine)]
        sys.modules[package] = root
    return importlib.import_module(f"{package}.{dotted}")


#: The records of the last proven image of each kind (``images/preflight.py --proven``), with the model labels its
#: bake wrote. Our deployment's files: an open checkout has none.
PROVEN_DIR = "images/proven"


def proven_labels(tree: Tree) -> dict[str, dict[str, str]] | None:
    """``{kind: {label: value}}`` from the proven image records, or None in a tree that has none."""
    if not tree.file(PROVEN_DIR).is_dir():
        return None
    records = (json.loads(tree.read(rel)) for rel in tree.walk(PROVEN_DIR) if rel.endswith(".json"))
    return {doc["kind"]: dict(doc.get("labels") or {}) for doc in records}


def carried(spec: Any, labels: Mapping[str, Mapping[str, str]] | None) -> bool:
    """Whether a proven image carries the op, by the gateway's own rule (``tiers/gce.py``, ``image_gate``): an op with
    an ``image_label`` is listed only where the image of the first machine its row asks for (the GPU image for a GPU
    row, the CPU image otherwise) carries that label, and only where a machine type its row names is offered
    (``gce.unoffered``): the CPU always, a GPU type where the proven GPU image is labelled ``gpu-<type>=proved``, the
    deploy's own condition for offering it (10 Dec 2026: ``chem.batch`` became G4-only while no G4 is proved). With no
    proven records (an open checkout) every op counts."""
    if labels is None:
        return True
    gpu = labels.get("gpu") or {}
    if not any(m == "cpu" or gpu.get(f"gpu-{m}") == "proved" for m in spec.machines):
        return False
    if not spec.image_label:
        return True
    key, value = spec.image_label
    return (labels.get("cpu" if spec.machines[0] == "cpu" else "gpu") or {}).get(key) == value


def worker_guidance(spec: Any) -> str:
    """CPU processing inside a GPU image does not make the CPU image eligible."""
    if not spec.machines or "cpu" in spec.machines:
        return spec.guidance
    if spec.name == "video.grade_match":
        return spec.guidance.replace("on CPU,", "using the CPU on a required GPU worker,", 1)
    if spec.name == "video.relight":
        return spec.guidance.replace("on CPU.", "on a GPU worker.", 1)
    return spec.guidance


def public_ops(tree: Tree) -> list[dict[str, Any]]:
    """Offered public rows with the legacy cpu selector. The machines field describes worker eligibility.
    The carried flag records image proof where available."""
    ops = load_engine_module(tree, "ops")
    labels = proven_labels(tree)
    rows = []
    for name in ops.OPEN_OPS:
        spec = ops.OPS[name]
        if not spec.offered or spec.compute != "cpu":
            continue
        rows.append({"name": name, "version": spec.version, "family": spec.family, "state": spec.state,
                     "summary": first_sentence(worker_guidance(spec)), "params": sorted(spec.params),
                     "machines": list(spec.machines), "carried": carried(spec, labels)})
    return rows


def kit_commands(tree: Tree) -> list[dict[str, str]]:
    """The studio kit's commands, as its command line lists them, each with the first line of its module docstring."""
    cli = load_engine_module(tree, "studio.cli")
    rows = []
    for command in cli.commands():
        rel = f"studio/{command.replace('-', '_')}.py"
        doc = ast.get_docstring(ast.parse(tree.read(rel))) or ""
        rows.append({"name": command, "path": rel, "summary": first_sentence(doc)})
    return rows


def literal_tuple(source: str, name: str) -> tuple[str, ...]:
    """The value of a module-level ``NAME = ("a", "b")`` in ``source``, read without importing the module."""
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return tuple(ast.literal_eval(node.value))
    return ()


def kit_checks(tree: Tree) -> list[dict[str, str]]:
    """Every check id the kit reports: the mix gate's blockers and warnings, not-slide's lint and pixel ids, and the
    named checks of ``picture`` and ``lipsync`` (a ``:<shot>`` or ``:<id>`` suffix is left off)."""
    rows: list[dict[str, str]] = []
    mix = tree.read("studio/mix_gate.py")
    rows += [{"id": i, "owner": "mix-gate", "path": "studio/mix_gate.py"}
             for i in sorted(set(re.findall(r"\"([BW]\d{2})\"", mix)))]
    slide = tree.read("studio/not_slide.py")
    for group, name in (("lint", "LINTS"), ("pixel", "PIXEL_CHECKS")):
        rows += [{"id": f"{group}.{c}", "owner": "not-slide", "path": "studio/not_slide.py"}
                 for c in literal_tuple(slide, name)]
    for command in ("picture", "lipsync"):
        rel = f"studio/{command}.py"
        text = tree.read(rel)
        ids = set(re.findall(r"check\(\"([a-z_]+)\"", text))
        ids |= set(re.findall(r"^- ``([a-z0-9_]+)(?::<[a-z]+>)?``", ast.get_docstring(ast.parse(text)) or "", re.M))
        ids |= set(re.findall(r"``([a-z0-9_]+):<[a-z]+>``", text))
        rows += [{"id": i, "owner": command, "path": rel} for i in sorted(ids)]
    return rows


def manifest_tools(tree: Tree) -> list[dict[str, Any]]:
    """The tools of the open image: every binary and model weight its manifest pins."""
    manifest = json.loads(tree.read("images/open/MANIFEST.json"))
    rows = []
    for kind, key in (("binary", "binaries"), ("weights", "weights")):
        for row in manifest[key]:
            rows.append({"name": row["name"], "kind": kind, "version": row.get("version"),
                         "licence": row.get("spdx"), "images": sorted(row.get("images") or []),
                         "source": row.get("source")})
    return rows


# -- what each piece of text names ------------------------------------------------------------------------------------

def ops_named(text: str, ops: Sequence[str]) -> list[str]:
    """The operations ``text`` names; ``blender.render`` is not counted inside ``blender.render.gpu``."""
    return sorted(o for o in ops if re.search(rf"(?<![\w.]){re.escape(o)}(?![\w]|\.\w)", text))


def commands_named(text: str, commands: Sequence[str]) -> list[str]:
    """The kit commands ``text`` names as code or as a sandbox argument."""
    return sorted(c for c in commands
                  if re.search(rf"(?:`|\"|studio_main\.py ){re.escape(c)}(?=[`\" ])", text))


def checks_named(text: str, checks: Iterable[str]) -> list[str]:
    """The check ids ``text`` names: a mix id or a lint or pixel id anywhere, any other id only as code."""
    found = []
    for check in checks:
        if re.fullmatch(r"[A-Z]{1,2}\d{2}|(?:lint|pixel)\.[a-z_]+", check):
            hit = re.search(rf"(?<![\w.]){re.escape(check)}(?![\w])", text)
        else:
            hit = re.search(rf"`{re.escape(check)}(?:[:`])", text)
        if hit:
            found.append(check)
    return sorted(found)


def tools_named(text: str, tools: Sequence[str]) -> list[str]:
    """The open image's tools ``text`` names, by the names in ``TOOL_NAMES`` or the manifest name itself."""
    return sorted(t for t in tools if any(named(text, p) for p in TOOL_NAMES.get(t, (t,))))


def gate_sections(text: str) -> str:
    """The text of a SKILL.md's sections whose heading names its gate or checks (``## Gate``, ``## Checks (...)``),
    where a skill defines the check ids it judges by."""
    keep, out = False, []
    for line in text.splitlines():
        if line.startswith("## "):
            keep = re.search(r"\b(?:gate|checks)\b", line, re.I) is not None
        elif keep:
            out.append(line)
    return "\n".join(out)


def skill_own_checks(tree: Tree, files: Sequence[str], kit_ids: Iterable[str]) -> dict[str, str]:
    """The check ids a skill defines, each with where: those its own scripts spell (``"E01"`` in ``edit_check.py``),
    then those its SKILL.md's gate sections name that are not the kit's (grade and delivery's D01 to D06 live only
    there). A script wins over the SKILL.md for an id both name."""
    own: dict[str, str] = {}
    for rel in files:
        if rel.endswith(".py"):
            for check in re.findall(r"\"([A-Z]{1,2}\d{2})\"", tree.read(rel)):
                own.setdefault(check, rel)
    kit = set(kit_ids)
    for rel in (f for f in files if f.endswith("/SKILL.md")):
        for check in re.findall(r"\b([A-Z]{1,2}\d{2})\b", gate_sections(tree.read(rel))):
            if check not in kit and check not in NOT_CHECK_IDS:
                own.setdefault(check, rel)
    return own


# -- the index's sections ---------------------------------------------------------------------------------------------

def docs_section(tree: Tree) -> list[dict[str, Any]]:
    """Every document under ``docs/`` except this index's own folder."""
    rows = []
    for rel in [*tree.walk("docs"), *(p for p in tree.top[1] if p.endswith(".md")), "examples/README.md"]:
        if rel.startswith((INDEX_DIR + "/", GRAPH_DIR + "/", STYLES_DIR + "/", "docs/systems/", "docs/benchmarks/", "docs/pipelines/")) or not rel.endswith(".md"):
            continue
        text = tree.read(rel)
        if not text:
            continue
        rows.append({"path": rel, "title": title_of(text), "summary": first_sentence(lead_paragraph(text)),
                     "sections": headings_of(text)})
    return rows


def stage_lines(text: str) -> list[dict[str, Any]]:
    """The ``**Stage N, id `x`.**`` lines of a stage skill: the stages it carries out."""
    return [{"number": int(n), "id": i} for n, i in re.findall(r"\*\*Stage (\d+), id `([^`]+)`\.\*\*", text)]


def skills_section(tree: Tree, ops: Sequence[str], commands: Sequence[str], kit_ids: Sequence[str],
                   tools: Sequence[str]) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Every skill, with what its text names, and the check ids the skills' own scripts define (id to script)."""
    rows, owned = [], {}
    for name in tree.children("skills", "SKILL.md"):
        files, external = tree.guide_files(f"skills/{name}")
        main = tree.read(f"skills/{name}/SKILL.md")
        teaching = "\n".join(tree.read(f) for f in files if f.endswith(".md") and not f.endswith("/SOURCES.md"))
        every_text = "\n".join(tree.read(f) for f in files if not f.endswith("/SOURCES.md"))
        own = skill_own_checks(tree, files, kit_ids)
        owned.update({check: path for check, path in own.items() if check not in owned})
        meta = front_matter(main)
        rows.append({
            "name": meta.get("name", name), "path": f"skills/{name}/SKILL.md",
            "description": meta.get("description", ""),
            "kind": "stage" if name.startswith("render-studio") else "package",
            "stages": stage_lines(main),
            "kit_commands": commands_named(every_text, commands),
            "checks": sorted(set(checks_named(every_text, kit_ids)) | set(checks_named(every_text, own))),
            "ops": ops_named(teaching, ops), "tools": tools_named(teaching, tools), "files": sorted(files + external)})
    return rows, owned


def pipeline_section(tree: Tree) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """The router's stage table (number, id, outputs, skill, gate) and its routes table, read from its SKILL.md."""
    text = tree.read("skills/render-studio/SKILL.md")
    stages = [{"number": int(c[0]), "id": unquote(c[1]), "outputs": c[2], "skill": unquote(c[3]), "gate": c[4]}
              for c in table_rows(text, 5) if c[0].isdigit()]
    routes = [{"route": c[0], "how": c[1], "use_for": c[2], "needs": c[3]}
              for c in table_rows(text, 4) if c[0] in ("A", "B", "C", "E", "2D")]
    return stages, routes


def examples_section(tree: Tree, ops: Sequence[str], tools: Sequence[str]) -> list[dict[str, Any]]:
    """Every example folder, tutorials in the build order the examples table gives and the shared helpers last: its
    title, its one sentence (EXAMPLE_SUMMARIES), what the table says it teaches, its stages, ops, tools and files."""
    taught = {}
    for cells in table_rows(tree.read("examples/README.md"), 6):
        link = re.search(r"\]\(([^/)]+)/README\.md\)", cells[0])
        if link:
            taught[link.group(1)] = " ".join(cells[1].split())
    folders = tree.children("examples", "README.md")
    unsummed, stale = sorted(set(folders) - set(EXAMPLE_SUMMARIES)), sorted(set(EXAMPLE_SUMMARIES) - set(folders))
    if unsummed or stale:
        raise ValueError(f"EXAMPLE_SUMMARIES: no sentence for {unsummed}, a sentence for no folder {stale}")
    order = list(taught) + [name for name in folders if name not in taught]
    rows = []
    for name in (n for n in order if n in folders):
        files, external = tree.guide_files(f"examples/{name}")
        text = "\n".join(tree.read(f) for f in files)
        used_ops, used_tools = set(ops_named(text, ops)), set(tools_named(text, tools))
        for rel in external:
            used_ops.update(set(tree.companion[rel]["ops"]).intersection(ops))
            used_tools.update(set(tree.companion[rel]["tools"]).intersection(tools))
        doc = tree.read(f"examples/{name}/README.md")
        is_tutorial = f"examples/{name}/build.py" in files
        rows.append({"name": name, "kind": "tutorial" if is_tutorial else "helpers", "title": title_of(doc),
                     "path": f"examples/{name}/README.md", "summary": EXAMPLE_SUMMARIES[name],
                     "teaches": taught.get(name) or first_sentence(lead_paragraph(doc)),
                     "stages": list(EXAMPLE_STAGES.get(name, ())), "ops": sorted(used_ops),
                     "tools": sorted(used_tools), "files": sorted(files + external)})
    return rows


def ml_section(ops: Sequence[Mapping[str, Any]], skills: Sequence[str]) -> list[dict[str, Any]]:
    """The machine-learning rows, each with the tutorials that use its operations. A row that names an operation or a
    skill the engine does not have stops the build."""
    by_name = {op["name"]: op for op in ops}
    rows = []
    for want, names, skill, needs, done, note in ML_WORKFLOWS:
        unknown = [n for n in names if n not in by_name] + ([skill] if skill and skill not in skills else [])
        if unknown:
            raise ValueError(f"ML_WORKFLOWS, {want!r}: unknown {', '.join(unknown)}")
        examples = [e for e in dict.fromkeys(e for n in names for e in by_name[n]["examples"]) if e != "common"]
        rows.append({"want": want, "ops": list(names), "skill": skill or None, "needs": needs,
                     "state": HAS_RUN if done else NOT_RUN, "note": note, "examples": examples})
    return rows


def graph_section(tree: Tree) -> dict[str, Any] | None:
    """Where the knowledge graph is, which version, and how many nodes and edges of each type; None without one."""
    path = tree.file(GRAPH_DIR + "/graph.json")
    if not path.is_file():
        return None
    data = path.read_bytes()
    graph = json.loads(data)
    sources = tree.file(GRAPH_SOURCES)
    return {"path": GRAPH_DIR + "/graph.json", "pages": GRAPH_DIR + "/nodes/",
            **({"sources": GRAPH_SOURCES} if sources.is_file() else {}), "sha256": hashlib.sha256(data).hexdigest(),
            "version": graph["version"], "generator": graph["generator"], "counts": graph["counts"]}


def guide_language(tree: Tree, rows: list[dict]) -> None:
    """Link curated task wording to the source path. Reject stale or missing coverage at build time."""
    phrases = json.loads(tree.read(f"{INDEX_DIR}/guide-language.json"))
    expected = {entry["path"] for entry in rows}
    if set(phrases) != expected:
        raise ValueError(f"guide-language.json and guide paths differ: {sorted(set(phrases) ^ expected)}")
    for entry in rows:
        pair = phrases[entry["path"]]
        if (not isinstance(pair, dict) or set(pair) != {"en", "zh"} or
                not all(isinstance(v, str) and v.strip() and len(v) <= 280 for v in pair.values()) or
                not re.search("[a-zA-Z]", pair["en"]) or not re.search("[一-鿿]", pair["zh"])):
            raise ValueError(f"invalid bilingual guide language for {entry['path']}")
        entry["search_phrases"] = pair


def build_index(tree: Tree) -> dict[str, Any]:
    """The whole index, from the tree alone."""
    ops = public_ops(tree)
    op_names = [o["name"] for o in ops]
    commands = kit_commands(tree)
    checks = kit_checks(tree)
    tools = manifest_tools(tree)
    tool_names = [t["name"] for t in tools]
    skills, owned = skills_section(tree, op_names, [c["name"] for c in commands], [c["id"] for c in checks],
                                   tool_names)
    examples = examples_section(tree, op_names, tool_names)
    docs = docs_section(tree)
    guide_language(tree, [*docs, *examples])
    checks += [{"id": i, "owner": p.split("/")[1], "path": p} for i, p in sorted(owned.items())]
    for row in checks:
        row["named_by"] = [s["name"] for s in skills if row["id"] in s["checks"]]
    for row in commands:
        row["named_by"] = [s["name"] for s in skills if row["name"] in s["kit_commands"]]
    for row in ops:
        row["skills"] = [s["name"] for s in skills if row["name"] in s["ops"]]
        row["examples"] = [e["name"] for e in examples if row["name"] in e["ops"]]
    for row in tools:
        row["taught_by"] = [s["name"] for s in skills if row["name"] in s["tools"]]
        row["status"] = "taught" if row["taught_by"] else "no skill yet"
    stages, routes = pipeline_section(tree)
    return {
        "schema": SCHEMA,
        "layout": ("Paths are relative to the engine folder. In the public repository docs/, skills/, examples/ and "
                   "the top-level guides sit at its top and every other path is under render/."),
        "generator": f"{INDEX_DIR}/build_index.py", "llms_txt": f"{INDEX_DIR}/llms.txt",
        "start_here": [{"path": p, "why": w} for p, w in START_HERE],
        "ml": ml_section(ops, [s["name"] for s in skills]),
        "docs": docs, "stages": stages, "routes": routes, "skills": skills,
        "kit": {"guide": "docs/agents.md", "commands": commands, "checks": checks},
        "ops": ops, "tools": tools, "examples": examples, "graph": graph_section(tree),
    }


# -- llms.txt ---------------------------------------------------------------------------------------------------------

def skill_line(skill: Mapping[str, Any]) -> str:
    """One skill as a list item: its path and the first sentence of its description."""
    return f"- `{skill['path']}`: {first_sentence(skill['description'], 200)}"


def render_llms(index: Mapping[str, Any]) -> str:
    """The plain-language map, in the order an agent looks things up: where to start, machine learning by what is
    wanted and whether it has run, the pipeline stage by stage, the kit, tools by task, operations, examples, the
    other documents, then what has no skill yet."""
    out = ["# Render Box", "",
           "> A render service an agent drives over MCP or a command line: it runs Blender, FFmpeg, web pages and",
           "> other media tools on files kept in versioned worlds, and a studio kit with stage skills that make a",
           "> short film from brief to delivery, every stage passed by measured checks before any vote.", "",
           f"This is the short map. The full one, with every field, is `{index['generator'].rsplit('/', 1)[0]}/index.json`"
           f" (schema `{index['schema']}`). {index['layout']}", "", "## Start here", ""]
    out += [f"- `{row['path']}`: {row['why']}" for row in index["start_here"]]
    out += ["", "## Machine learning, by what you want", "",
            "`has run` means the work has completed and passed a check, in the open image or, where the row says so, on "
            "the hosted service. `not run yet` marks unverified work. CPU and GPU describe worker requirements. "
            "Historical timings may use different hardware. Check `ops_list` for availability on your host."]
    for state in (HAS_RUN, NOT_RUN):
        out += ["", f"{state.capitalize()}:", ""]
        for row in (r for r in index["ml"] if r["state"] == state):
            how = ", ".join(f"`{n}`" for n in row["ops"])
            if not how:
                how = "a script in `sandbox.run`" if state == HAS_RUN else "no operation"
            skill = f"`skills/{row['skill']}/SKILL.md`" if row["skill"] else "no skill"
            line = f"- {row['want']}: {how}; {skill}; {row['needs']}. {row['note']}"
            if row["examples"]:
                line += f" Example: {', '.join(f'`examples/{e}/README.md`' for e in row['examples'])}."
            out.append(line)
    out += ["", "## The pipeline, stage by stage", "",
            "Load `skills/render-studio/SKILL.md` first; it names the next stage. Each line is the stage number, its "
            "id, its skill and its gate.", ""]
    for stage in index["stages"]:
        out.append(f"- {stage['number']} `{stage['id']}`: `skills/{stage['skill']}/SKILL.md` (gate: {stage['gate']})")
    out += ["", "Routes for the shots stage:", ""]
    out += [f"- {r['route']}: {unquote(r['how'])}. For {r['use_for']}." for r in index["routes"]]
    out += ["", "Skills that hold for every stage:", ""]
    out += [skill_line(s) for s in index["skills"] if s["kind"] == "stage" and not s["stages"]]
    out += ["", "## The studio kit", "", f"Guide: `{index['kit']['guide']}`. Commands run in `sandbox.run`:", ""]
    out += [f"- `{c['name']}` (`{c['path']}`): {c['summary']}" for c in index["kit"]["commands"]]
    owners: dict[str, list[str]] = {}
    for check in index["kit"]["checks"]:
        owners.setdefault(check["owner"], []).append(check["id"])
    out += ["", "Check ids, by what reports them (the index lists the skills that name each):", ""]
    out += [f"- {owner}: {', '.join(ids)}" for owner, ids in owners.items()]
    out += ["", "## Tools by task", "",
            "Each package skill teaches one kind of work; load it before you use the tools it names.", ""]
    for skill in index["skills"]:
        if skill["kind"] == "package":
            tools = ", ".join(skill["tools"]) or "the engine's ops only"
            out.append(f"{skill_line(skill)} Tools: {tools}.")
    out += ["", "## Operations, by family", "",
            "Check `ops_list` for available operations and parameters. Entries waiting for an image are indexed for discovery.", ""]
    families: dict[str, list[str]] = {}
    for op in index["ops"]:
        machines = op["machines"]
        hardware = "GPU required" if "cpu" not in machines else "CPU or GPU" if len(machines) > 1 else "CPU"
        where = hardware + ", " + (", ".join(op["skills"][:3]) or "no skill yet")
        if not op["carried"]:
            where += ", waiting for a proven image"
        families.setdefault(op["family"], []).append(f"`{op['name']}` ({where})")
    out += [f"- {family}: {'; '.join(names)}" for family, names in sorted(families.items())]
    out += ["", "## Examples", "",
            "Tutorials in build order (each assumes the ones before it), then the helpers their drivers share.", ""]
    for example in index["examples"]:
        summary = example["summary"]
        stages = ", ".join(f"`{s}`" for s in example["stages"]) or "none, it is not a staged film"
        out.append(f"- `{example['path']}`, {example['title']}: {summary}{'' if summary.endswith('.') else '.'}"
                   + (f" Stages: {stages}." if example["name"] in EXAMPLE_STAGES else ""))
    out += ["", "## Other documents", ""]
    listed = {row["path"] for row in index["start_here"]}
    out += [f"- `{d['path']}`, {d['title']}: {d['summary']}" for d in index["docs"] if d["path"] not in listed]
    if index.get("graph"):
        graph = index["graph"]
        kinds = ", ".join(f"{n} {t}" for t, n in graph["counts"]["by_type"].items())
        out += ["", "## Knowledge graph", "",
                f"`{graph['path']}` (version {graph['version']}): {graph['counts']['nodes']} nodes ({kinds}) and "
                f"{graph['counts']['edges']} typed edges, one page per node under `{graph['pages']}`. Find a method, "
                "tool, format, model or source with `docs_list` (hosted `render_docs`). Put the brief in `q`. "
                "Inspect `matches` and `skills`. Use `kind=node` to narrow to graph pages. Read a relevant SKILL.md "
                "with `docs_get` (hosted `render_docs` with path alone) before submitting work over MCP. "
                "Use the returned skill receipt for that operation. Each page names what it "
                "uses, requires, implements or verifies, its alternatives and anything better, with the evidence."]
    out += ["", "## Gaps", "", "Tools in the open image that no skill teaches yet:", ""]
    out += [f"- {t['name']} {t['version']} ({t['licence']})" for t in index["tools"] if t["status"] == "no skill yet"]
    if not any(t["status"] == "no skill yet" for t in index["tools"]):
        out.append("Every pinned component has a skill reference. Dependencies are not callable operations.")
    out += ["", "Operations no skill names yet:", ""]
    if not any(not op["skills"] for op in index["ops"]):
        out.append("Every listed operation has a skill reference. Check availability separately.")
    out += [f"- `{op['name']}`" + (f" (example: {', '.join(op['examples'])})" if op["examples"] else "")
            for op in index["ops"] if not op["skills"]]
    return "\n".join(out) + "\n"


# -- llms-map.txt: what docs_get answers with no path ------------------------------------------------------------------

#: The ceiling of the short map: one tool result an agent reads whole (field run, 14 Dec: the 89 KB llms.txt was not).
MAP_MAX_BYTES = 8 * 1024
#: What Render Box makes, one line a kind.
MAP_KINDS = (
    ("Films and shorts", "staged short films, ads, explainers, music videos and captioned social cuts, brief to delivery"),
    ("Pictures and design", "key art, posters, comics, sprites, infographics, slides, print and packaging"),
    ("3D, characters and motion", "Blender scenes, assets, rigs, motion capture from video, turnarounds, splats"),
    ("Faces and people", "talking heads, lip sync, identity kept across shots, face and pose tracking"),
    ("Voice, music and sound", "speech, voice conversion, music, sound design, mixing and loudness"),
    ("Simulation and robotics", "physics, fluids, FEM, robots, sensors, datasets and policies, each with a verifier"),
    ("Pages, data and documents", "web captures, charts, diagrams, Typst and PDF reports, interactive pieces"),
    ("Checks", "measure operations that judge a render by numbers before any vote"),
)
#: How to search, with three queries an agent would ask.
MAP_QUERIES = ("a 30 second product ad with captions for TikTok", "keep the same character's face across shots",
               "simulate cloth falling on a chair and render it")
#: The entry pages by task: each path must be a skill, document or start page the index lists.
MAP_ENTRIES = (
    ("Plan any project: goal, method, style, judging", "skills/render-box-planning/SKILL.md"),
    ("Every render call: ops, inputs, outputs, errors", "skills/render-box/SKILL.md"),
    ("Pick a project type or style from the whole grid", "docs/grid-list.md"),
    ("Hosted generators: image, video and 3D models, inputs and prices", "skills/render-box-generators/SKILL.md"),
    ("A natural talking head", "skills/render-box-natural-talking-head/SKILL.md"),
    ("One identity across shots", "skills/render-box-identity/SKILL.md"),
    ("Character sheets from references", "skills/render-box-character-sheet-from-references/SKILL.md"),
    ("The world tree: versions, branches, compare", "skills/render-box-worlds/SKILL.md"),
    ("Hosted voice, music and effects", "skills/render-box-hosted-voice-music-and-effects/SKILL.md"),
    ("A staged short film, stage by stage", "skills/render-studio/SKILL.md"),
    ("A social short with captions", "skills/render-box-social-short-with-captions/SKILL.md"),
    ("A product ad", "skills/render-box-product-ad/SKILL.md"),
    ("Blender scenes and 3D assets", "skills/render-box-3d-assets/SKILL.md"),
    ("Cutouts, inpainting, tracking and depth", "skills/render-box-detect-track-depth/SKILL.md"),
    ("A simulation study", "skills/render-box-simulation-study/SKILL.md"),
    ("Running the engine yourself", "docs/first-render.md"),
)


def render_map(index: Mapping[str, Any]) -> str:
    """The short map ``docs_get`` answers with no path: the kinds of work, how to search, the entry pages by task and
    where the full list is. No per-operation list: ``docs_list`` with ``q`` finds those."""
    known = {row["path"] for row in (*index["skills"], *index["docs"], *index["start_here"])}
    missing = [path for _, path in MAP_ENTRIES if path not in known]
    if missing:
        raise SystemExit(f"build_index: the short map names {', '.join(missing)}, which the index does not list")
    full = index["llms_txt"]
    out = ["# Render Box: the short map", "",
           "Render Box renders, edits, simulates and measures media on cloud machines, called over MCP or HTTP. Every "
           "file lives in a versioned world, and every result can be checked by a measure operation.", "",
           "## What it makes", ""]
    out += [f"- {kind}: {what}." for kind, what in MAP_KINDS]
    out += ["", "## How to find anything", "",
            "Ask in plain words: `docs_list` (hosted `render_docs`) with `q` returns ranked guides, skills and facts with "
            "their paths; `docs_get` with `path` reads one. Read a skill before you start a paid call. For example:", ""]
    out += [f"- `q`: \"{query}\"" for query in MAP_QUERIES]
    out += ["", "## Start by task", ""]
    out += [f"- {task}: `{path}`" for task, path in MAP_ENTRIES]
    out += ["", "## The full list", "",
            f"Every document, skill, stage, operation and example, in one long file: `{full}` (read it with `docs_get` and "
            f"that path). The machine-readable index with every field: `{full.rsplit('/', 1)[0]}/index.json`.", ""]
    text = "\n".join(out)
    if len(text.encode("utf-8")) > MAP_MAX_BYTES:
        raise SystemExit(f"build_index: the short map is {len(text.encode())} bytes, over {MAP_MAX_BYTES}")
    return text


# -- the counts the guides state ---------------------------------------------------------------------------------------

#: Numbers as the guides write them in words.
NUMBER_WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
                "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty",
                "twenty-one", "twenty-two", "twenty-three", "twenty-four", "twenty-five", "twenty-six", "twenty-seven",
                "twenty-eight", "twenty-nine", "thirty", "thirty-one", "thirty-two", "thirty-three", "thirty-four",
                "thirty-five", "thirty-six", "thirty-seven", "thirty-eight", "thirty-nine", "forty",
                "forty-one", "forty-two", "forty-three", "forty-four", "forty-five", "forty-six", "forty-seven",
                "forty-eight", "forty-nine",
                "fifty", "fifty-one", "fifty-two", "fifty-three", "fifty-four", "fifty-five", "fifty-six",
                "fifty-seven", "fifty-eight", "fifty-nine", "sixty", "sixty-one", "sixty-two", "sixty-three",
                "sixty-four", "sixty-five", "sixty-six", "sixty-seven", "sixty-eight", "sixty-nine", "seventy",
                "seventy-one", "seventy-two", "seventy-three", "seventy-four", "seventy-five", "seventy-six",
                "seventy-seven", "seventy-eight", "seventy-nine", "eighty", "eighty-one", "eighty-two",
                "eighty-three", "eighty-four", "eighty-five", "eighty-six", "eighty-seven", "eighty-eight",
                "eighty-nine", "ninety", "ninety-one", "ninety-two", "ninety-three", "ninety-four", "ninety-five",
                "ninety-six", "ninety-seven", "ninety-eight", "ninety-nine")
#: The table of every operation by area in ``docs/ml-models.md``: the section it sits in, and its width.
AREA_SECTION, AREA_COLUMNS = "## Operations by area", 4


def area_rows(text: str) -> list[list[str]]:
    """The rows of the operations-by-area table: the first table after its heading, without the header row."""
    if AREA_SECTION not in text:
        raise SystemExit(f"build_index: docs/ml-models.md has no {AREA_SECTION!r} section")
    section = text.split(AREA_SECTION, 1)[1].split("\n## ", 1)[0]
    return table_rows(section, AREA_COLUMNS)[1:]


def set_count(rel: str, text: str, pattern: str, values: Sequence[str]) -> str:
    """``text`` with each group of the one match of ``pattern`` replaced by ``values``, in order. A sentence that
    is gone or said twice stops the build, so a reworded guide cannot drop its count silently."""
    found = list(re.finditer(pattern, text))
    if len(found) != 1:
        raise SystemExit(f"build_index: {rel} states {pattern!r} {len(found)} times, not once")
    match, out, at = found[0], [], 0
    for group, value in enumerate(values, 1):
        out += [text[at:match.start(group)], value]
        at = match.end(group)
    return "".join(out) + text[at:]


#: The page of every tool's state (linked from the worlds skill), which ``state_page`` writes whole.
STATE_PAGE = "docs/tool-state.md"
STATE_HEAD = """# What each tool does to state

An operation’s `state` in `GET /render/ops` describes the role of its results. The verb rows in `verb_list` describe reads and writes.
A source-only project holds `world.render.json`, editable code and selected source assets. Keep previews, caches,
reports, intermediate results and exports outside the world. Associate each job with the numbered source version
it read. Older unrestricted worlds may contain derived paths, which are rebuilt rather than merged.
`docs/index/build_index.py` writes this page from the tool rows.

"""


def state_page(tree: Tree, index: Mapping[str, Any]) -> str:
    """The worlds skill's state page, written from the rows: every operation by its state class (``ops.STATES``, as
    the index lists them) and every verb by what it does to state (``verbs.STATES``, from ``VERBS.json``), each class
    with the meaning its own module gives it. One place says a tool's state; this page only shows it."""
    ops = load_engine_module(tree, "ops")
    verb_states = load_engine_module(tree, "verbs")
    verbs_doc = json.loads(tree.read("VERBS.json"))
    lines = ["| State | What it means | Tools |", "| --- | --- | --- |"]
    for state in ops.STATES:
        names = [f"`{op['name']}`" for op in index["ops"] if op["state"] == state]
        lines.append(f"| `{state}` (op) | {ops.STATE_NOTES[state].split('. ', 1)[1].strip()} | {', '.join(names)} |")
    for state in verb_states.STATES:
        names = [f"`{row['name']}`" for row in verbs_doc["verbs"] if row["state"] == state]
        lines.append(f"| `{state}` (verb) | {verb_states.STATE_NOTES[state]} | {', '.join(names)} |")
    return STATE_HEAD + "\n".join(lines) + "\n"


#: Every count of the engine's skills or operations a guide states, as (page, sentence pattern, what fills each group):
#: ``counted_guides`` sets them all from the index, and ``hand_counts`` refuses any other.
COUNTED: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("README.md", r"Render Box gives an AI agent (\d+) operations and (\d+) skills", ("carried", "skills")),
    ("docs/agents.md", r"There are (\d+); these are the core ones", ("skills",)),
    ("docs/ml-models.md", r"(\d+) operations in ([a-z-]+) areas", ("ops", "areas")),
)
#: A count of skills or operations written in prose: ten or more, a total that goes stale (a small named set, "three
#: identity ops" followed by their names, is part of its sentence).
COUNT_WORDS = re.compile(r"\b([1-9]\d+) (?:[a-z-]+ ){0,2}(skills|operations|ops)\b", re.I)
#: Pages whose counts are history, true of the day they were written.
DATED_PAGES = ("docs/release-notes.md",)


def hand_counts(tree: Tree, pages: Mapping[str, str]) -> list[str]:
    """Counts of skills or operations in the guides that no ``COUNTED`` sentence sets: each would go stale by hand.
    A picture's alt text describes that picture and a dated page its day, so neither counts."""
    found = []
    rels = ["README.md", *(d for d in tree.walk("docs") if d.endswith(".md") and d.count("/") == 1),
            *(f"skills/{n}/SKILL.md" for n in tree.children("skills", "SKILL.md"))]
    for rel in rels:
        if rel in DATED_PAGES:
            continue
        text = re.sub(r"<img\b[^>]*>", "", pages.get(rel) or tree.read(rel))
        allowed = [m.span() for page, pattern, _ in COUNTED if page == rel for m in re.finditer(pattern, text)]
        for m in COUNT_WORDS.finditer(text):
            if not any(a <= m.start() and m.end() <= b for a, b in allowed):
                line = text.count("\n", 0, m.start()) + 1
                found.append(f"{rel}:{line} states '{m.group(0)}' by hand")
    return found


#: The release notes' section on the operations as they stand, between these two lines: ``release_ops`` writes it
#: from the index, so the notes' list and counts follow the op rows and no release can leave one out.
RELEASE_NOTES = "docs/release-notes.md"
OPS_BEGIN = "<!-- operations: build_index.py writes this section from the op rows (ops.py); never edit it by hand -->"
OPS_END = "<!-- /operations -->"


def release_ops(text: str, index: Mapping[str, Any]) -> str:
    """``text`` (the release notes) with its operations section written from the index: how many operations are
    listed, how many a proven image carries (the number the hosted listing shows as open), the ones waiting for an
    image, and every operation by family. The section's two marker lines must each be there once."""
    if text.count(OPS_BEGIN) != 1 or text.count(OPS_END) != 1 or text.index(OPS_BEGIN) > text.index(OPS_END):
        raise SystemExit(f"build_index: {RELEASE_NOTES} needs its operations markers once each, in order")
    ops = sorted(index["ops"], key=lambda op: op["name"])
    waiting = [op["name"] for op in ops if not op["carried"]]
    families: dict[str, list[str]] = {}
    for op in ops:
        families.setdefault(op["name"].split(".", 1)[0], []).append(
            f"`{op['name']}`" + ("" if op["carried"] else " (waits for an image)"))
    lines = [OPS_BEGIN, "## The operations today", "",
             f"Render Box lists {len(ops)} operations, and {len(ops) - len(waiting)} of them run on a proven image."
             + waiting_sentence(waiting),
             "", "| Family | Operations |", "| --- | --- |",
             *(f"| `{family}` | {', '.join(names)} |" for family, names in sorted(families.items())), OPS_END]
    head, rest = text.split(OPS_BEGIN, 1)
    return head + "\n".join(lines) + rest.split(OPS_END, 1)[1]


def waiting_sentence(waiting: list[str]) -> str:
    """The sentence after the count that names the operations no proven image carries yet, in plain grammar for one
    and for several; empty when every operation runs."""
    if not waiting:
        return ""
    if len(waiting) == 1:
        return f" The other one, `{waiting[0]}`, waits for an image that carries it."
    return (f" The other {len(waiting)} wait for an image that carries them: "
            + ", ".join(f"`{n}`" for n in waiting) + ".")


def counted_guides(tree: Tree, index: Mapping[str, Any]) -> dict[str, str]:
    """The guides with every count they state taken from the index (``COUNTED``): the operations a proven image
    carries (``carried``, the number the hosted listing shows) in the README, every operation in ml-models.md, the
    skills an agent can read, and the areas of the ml-models table, which must name every operation, so its row count
    is the number of areas; an operation it leaves out stops the build. A count stated anywhere else stops it too."""
    rows = area_rows(tree.read("docs/ml-models.md"))
    missing = [op["name"] for op in index["ops"] if not any(named(row[1], f"`{op['name']}`") for row in rows)]
    if missing:
        raise SystemExit(f"build_index: the operations-by-area table in docs/ml-models.md leaves out {missing}")
    if len(rows) >= len(NUMBER_WORDS):
        raise SystemExit(f"build_index: {len(rows)} areas is more than NUMBER_WORDS spells")
    value = {"ops": str(len(index["ops"])), "carried": str(sum(op["carried"] for op in index["ops"])),
             "skills": str(len(index["skills"])), "areas": NUMBER_WORDS[len(rows)]}
    pages: dict[str, str] = {}
    for rel, pattern, fills in COUNTED:
        pages[rel] = set_count(rel, pages.get(rel) or tree.read(rel), pattern, [value[f] for f in fills])
    pages[RELEASE_NOTES] = release_ops(tree.read(RELEASE_NOTES), index)
    stale = hand_counts(tree, pages)
    if stale:
        raise SystemExit("build_index: " + "; ".join(stale) + " (set it in COUNTED or drop the number)")
    return {**pages, STATE_PAGE: state_page(tree, index)}


# -- writing ----------------------------------------------------------------------------------------------------------

def render_files(tree: Tree) -> dict[str, str]:
    """Both outputs as text, keyed by file name."""
    return render_all(tree)[0]


GRID_LIST = "docs/grid-list.md"


def grid_list_text() -> str:
    """The list page: every row and column of both grids with its slug and one cue line, small enough to hand a
    language model whole when a search names no entry with confidence. Written from ``grid.json`` and ``grid2.json``."""
    def lines(entries: Sequence[Mapping[str, Any]], cue: Callable[[Mapping[str, Any]], str]) -> str:
        return "".join(f"- `{e['slug']}` {e['name']}: {cue(e)}\n" for e in entries)

    def phrases(entry: Mapping[str, Any]) -> str:
        said, size = [], 0
        for phrase in entry.get("aliases") or ():
            if phrase.isascii() and phrase.lower() != entry["name"].lower() and size + len(phrase) <= 64:
                said.append(phrase)
                size += len(phrase) + 2
            if len(said) == 4:
                break
        return ", ".join(said) or entry["name"].lower()

    one, two = (json.loads((HERE / name).read_text(encoding="utf-8")) for name in ("grid.json", "grid2.json"))
    text = ("---\nname: grid-list\ndescription: Every project type, style, simulation task type and physical system "
            "with its slug and a few phrases people use for it. Pick the closest when a search names none.\n---\n"
            "# The grid list\n\nWritten by `docs/index/build_index.py`; never edit it. Pick the closest entry, then "
            "read `skills/render-box-<project-or-task slug>/SKILL.md`, `docs/styles/<style slug>.md` or the system's "
            "entry in the graph. A search (`docs_list {q}`) names the cell where a project meets a style.\n\n"
            "## Project types\n\n" + lines(one["rows"], phrases) + "\n## Styles\n\n" + lines(one["columns"], phrases)
            + "\n## Simulation task types\n\n" + lines(two["rows"], lambda e: e.get("summary") or phrases(e))
            + "\n## Physical systems\n\n" + lines(two["columns"], phrases))
    # Handed whole to a model when a search names no entry: about 5,300 tokens for 51 project types, 52 styles, 29 task
    # types and 26 systems (14 Dec 2026, raised from 15,000 when both grids grew by half).
    if len(text) > 20000:
        raise SystemExit(f"build_index: {GRID_LIST} is {len(text)} characters; keep it under 20,000")
    return text


def render_all(tree: Tree) -> tuple[dict[str, str], dict[str, str]]:
    """Both outputs as text, keyed by file name, and the guides whose counts the index sets, keyed by their
    engine-relative path."""
    index = build_index(tree)
    return ({"index.json": json.dumps(index, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
             "llms.txt": render_llms(index), "llms-map.txt": render_map(index)}, {**counted_guides(tree, index), GRID_LIST: grid_list_text()})


def load_build_graph() -> types.ModuleType:
    """``build_graph.py`` beside this script, as a module (it loads this one the same way)."""
    spec = importlib.util.spec_from_file_location("build_graph", HERE / "build_graph.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("build_graph", module)
    spec.loader.exec_module(module)
    return module


def bench_text() -> str:
    """The retrieval benchmark's scores on the dev probes (``graph_bench.py``) for this tree, as committed in
    ``graph-bench.json``: what an agent finds with the graph, without it, and with plain BM25."""
    spec = importlib.util.spec_from_file_location("graph_bench", HERE / "graph_bench.py")
    bench = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bench)
    probes = bench.PROBES
    result = {"about": "Written by build_index.py from graph_bench.py on the dev probes; never edit it.",
              "scorer_sha256": bench.scorer_sha256(), "probes": probes.name,
              "probes_sha256": hashlib.sha256(probes.read_bytes()).hexdigest(),
              "graph_version": json.loads((HERE.parents[1] / GRAPH_DIR / "graph.json").read_text())["version"],
              **bench.score(Tree(*find_base(HERE)).engine, bench.read_probes(probes))}
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main(argv: Sequence[str]) -> int:
    """Write or check the two files; 0 when written or current, 1 when ``--check`` finds them stale."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=HERE, help="folder to write into (default: beside this script)")
    ap.add_argument("--check", action="store_true", help="compare with the files in --out instead of writing")
    args = ap.parse_args(argv)
    base, source = find_base(HERE)
    graph_stale = False
    if args.out.resolve() == HERE:  # the committed tree: the graph first, since the index reads its counts
        graph_stale = load_build_graph().main(["--check"] if args.check else []) != 0
    writes_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True  # importing ops and the kit must leave no __pycache__ in the engine tree
    tree = Tree(base, source, tracked_files(base))
    try:
        files, guides = render_all(tree)
    finally:
        sys.dont_write_bytecode = writes_bytecode
    if args.check:
        stale = [n for n, text in files.items()
                 if not (args.out / n).is_file() or (args.out / n).read_text(encoding="utf-8") != text]
        stale += [rel for rel, text in guides.items() if tree.read(rel) != text]
        if args.out.resolve() == HERE and not graph_stale and not stale and \
                (HERE / BENCH).read_text(encoding="utf-8") != bench_text():
            stale.append(BENCH)
        for name in stale:
            print(f"build_index: {name} is stale; run build_index.py", file=sys.stderr)
        return 1 if stale or graph_stale else 0
    args.out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (args.out / name).write_text(text, encoding="utf-8", newline="\n")
    for rel, text in guides.items():  # the counts are set in the guides themselves, wherever --out points
        if tree.read(rel) != text:
            tree.file(rel).write_text(text, encoding="utf-8", newline="\n")
    if args.out.resolve() == HERE:  # last: the benchmark reads the graph and the index just written
        (HERE / BENCH).write_text(bench_text(), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
