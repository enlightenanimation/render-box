"""Build the Render Box knowledge graph from one source into ``docs/graph/``.

    python3 docs/index/build_index.py            # the one command: this graph, then the index that states its counts
    python3 docs/index/build_graph.py --records R --private --out DIR   # a private graph, on its own

The source is the engine tree itself plus the following records.

- operations, skills and the open image's tools come from the same readers ``build_index.py`` uses;
- methods come from the published method pages (``docs/methods-*.md`` sections, and ``docs/methods/*.md`` pages when
  that folder exists), read into the one method record: trigger, decision, inputs, method, expected artifact, check,
  failure clue and provenance;
- ``docs/index/graph-records.jsonl`` holds every other node (repositories, papers, models, projects, tools, formats,
  verifiers, licences, and methods written from them) with its typed edges.
- optional ``docs/index/operation-readings.json`` adds cited readings to operation nodes and their pages.

Output: ``docs/graph/graph.json`` (``render.graph.v1``: version, counts, nodes, edges) and ``docs/graph/nodes/<type>/
<name>.md``, a page per node naming its fields and its links both ways. The same source gives the same bytes. An edge to
an unknown node, an unknown edge type, or a ``better_than``, ``alternative_to`` or ``contradicts`` edge without its
evidence stops the build. ``--records`` adds further record files and ``--out`` writes elsewhere, which is how the
private research graph (posts and accounts on top of the public one) is built by the same code.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any, Iterable

HERE = Path(__file__).resolve().parent
SCHEMA = "render.graph.v1"
RECORDS = HERE / "graph-records.jsonl"
#: The public node ids the source decisions (the 69,999-item ledger) name, and why any of them is not a node.
SOURCES = HERE / "graph-sources.json"
#: Evidence that names only the files read, never the place in them that makes the claim: "read in o/n at sha: a, b".
#: It stands for ``part_of`` that same repository, and for an edge between two methods or verifiers that are both part
#: of it (read together, and no file names a graph concept by its title); any other edge quotes the file that names
#: its target ("... : path names 'term'").
READ_ONLY = re.compile(r"^read in ([\w.-]+/[\w.-]+) at [0-9a-f]{7,40}: (?!.* names ')")
#: What ``graph_locators.py verify`` read at each method's and verifier's locator: the file, its hash and its score.
LOCATORS = HERE / "graph-locators.json"
#: A reader's verdict on each ``alternative_to`` edge: whether the two do the same job, and which.
ALTERNATIVES = HERE / "graph-alternatives.json"
GITHUB_FILE = re.compile(r"^https://github\.com/[^/]+/[^/]+/blob/[0-9a-f]{40}/.+")
#: A locator written as a repository name ("repo:owner/name", "owner/name path/file.md") rather than its address.
NAMED_REPOSITORY = re.compile(r"^(?:repo:)?[\w.-]+/[\w.-]+(?:\s|$)")
GITHUB_ROOT = re.compile(r"^https://github\.com/[^/]+/[^/]+/tree/[0-9a-f]{40}$")
GRAPH_DIR = "docs/graph"
NODE_TYPES = ("method", "op", "skill", "tool", "format", "model", "verifier", "licence", "repo", "paper", "project",
              "post", "account")
PUBLIC_TYPES = frozenset(NODE_TYPES) - {"post", "account"}
EDGE_TYPES = ("cites", "implements", "uses", "requires", "verifies", "part_of", "alternative_to", "better_than",
              "duplicate_of", "supersedes", "contradicts")
NEEDS_EVIDENCE = frozenset({"better_than", "alternative_to", "contradicts"})
METHOD_FIELDS = ("trigger", "decision", "inputs", "method", "expected_artifact", "check", "failure_clue", "provenance")
NODE_FIELDS = ("name", "summary", "locator", "locator_note", "licence", "pin", "weights_gb", "status", "state", "aliases",
               "formerly", "source")
#: Why a node read only from saved posts has no locator: the public graph never names a saved post.
POST_ONLY = "no primary locator meeting the rule for this node type has been verified"
#: The fields whose words say what a node is and does: where an edge's evidence is looked for.
#: Where a node declares what it depends on: a method in its inputs and its procedure, a verifier in what it checks.
#: ``requires`` (to anything but a licence) holds only where these name the target; a thing named anywhere else, or
#: only in a file the node was read from, is at most ``uses``. Other types declare nothing in text: their
#: ``requires`` edges carry written evidence from a manifest.
DECLARES = {"method": ("inputs", "method"), "verifier": ("summary",)}
TEXT_FIELDS = ("summary", "trigger", "decision", "inputs", "method", "expected_artifact", "check", "failure_clue",
               "provenance")
#: Where each type's locator points. A node without one stops the build, except these, which stand for no source.
LOCATOR_RULE = {"op": "its row in ops.py", "skill": "its SKILL.md", "tool": "its pinned source in the open image, or "
                "its home page or repository", "method": "the published page section, or the repository files it was "
                "read from at their commit", "verifier": "the repository files or page that define it",
                "format": "its specification", "model": "its weights page", "licence": "its SPDX page",
                "repo": "its GitHub page (pinned in pin)", "paper": "its arXiv or publisher page",
                "project": "its home page"}
#: Types whose locator is their identity: two nodes of one of these with one locator are one thing.
IDENTIFIED_BY_LOCATOR = ("repo", "paper", "model", "project")
NO_LOCATOR = {"licence:unknown": "stands for a licence nobody could find, so it has no page",
              "licence:proprietary": "stands for closed terms that differ by vendor; each node's own locator has them"}
TYPE_LABEL = {"method": "Method", "op": "Render Box operation", "skill": "Render Box skill", "tool": "Tool or engine",
              "format": "Format", "model": "Model", "verifier": "Verifier", "licence": "Licence",
              "repo": "Source repository", "paper": "Paper", "project": "Project", "post": "Post",
              "account": "Account"}
#: A sentence of a method's test or verification that says what a failure looks like.
FAILURE = re.compile(r"(?i)\b(catch|fail|wrong|mismatch|drift|control|incorrect|missing|stale|differ|lost|break|"
                     r"flip|leak|clip|shift|error|instead|incompatible|reject|refuse)")
ID = re.compile(r"^([a-z]+):([a-z0-9_][a-z0-9_./:+-]{0,160})$")


def load_build_index():
    spec = importlib.util.spec_from_file_location("build_index", HERE / "build_index.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("build_index", module)
    spec.loader.exec_module(module)
    return module


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80] or "x"


def clean(text: str | None) -> str | None:
    if text is None:
        return None
    text = re.sub(r"\s+", " ", str(text)).strip()
    return text or None


# -- methods from the published pages ---------------------------------------------------------------------------------

def _blocks(text: str, level: str) -> dict[str, str]:
    """The text under each heading of ``level`` (``###`` or ``##``), keyed by its lower-case title."""
    parts = re.split(rf"^{level} (.+)$", text, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def _links_tail(text: str) -> tuple[str, str]:
    """Split the trailing source-link paragraph off a section's last block."""
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    tail = [p for p in paras if p.startswith("[") and "](http" in p]
    body = [p for p in paras if p not in tail]
    return "\n\n".join(body), " ".join(tail)


def method_record(title: str, lead: str, blocks: dict[str, str], cues: str | None, where: str) -> dict[str, Any]:
    verify, provenance = _links_tail(blocks.get("verify", ""))
    if not provenance:
        for key in ("test", "choose"):
            rest, provenance = _links_tail(blocks.get(key, ""))
            if provenance:
                blocks = {**blocks, key: rest}
                break
    choose = clean(blocks.get("choose"))
    sentences = re.split(r"(?<=[.!?])\s+", f"{blocks.get('test', '')} {verify}")
    clue = " ".join(x.strip() for x in sentences if FAILURE.search(x)) or None
    lead = lead or re.split(r"(?<=[.!?])\s", choose or "", maxsplit=1)[0]
    check = " ".join(filter(None, (blocks.get("test"), blocks.get("distinguishing check"))))
    return {
        "id": f"method:{slug(title)}", "type": "method", "name": title, "summary": clean(lead),
        "trigger": clean(lead), "decision": choose, "inputs": clean(cues), "method": choose,
        "expected_artifact": clean(verify), "check": clean(check), "failure_clue": clean(clue),
        "provenance": clean(provenance), "source": where,
    }


def published_methods(docs: Path) -> list[dict[str, Any]]:
    rows = []
    for page in sorted(docs.glob("methods-*.md")):
        text = page.read_text(encoding="utf-8")
        for section in re.split(r"^## ", text, flags=re.M)[1:]:
            title, _, body = section.partition("\n")
            lead = body.split("\n### ", 1)[0].strip()
            row = method_record(title.strip(), lead, _blocks("\n" + body, "###"), None, f"docs/{page.name}")
            row["locator"] = f"docs/{page.name}#" + re.sub(r"[^\w\- ]", "", title.strip().lower()).replace(" ", "-")
            rows.append(row)
    folder = docs / "methods"
    for page in sorted(folder.glob("*.md")) if folder.is_dir() else ():
        text = page.read_text(encoding="utf-8")
        cues = None
        if text.startswith("---\n"):
            head, _, text = text[4:].partition("\n---\n")
            cues = " | ".join(line.split(":", 1)[1].strip() for line in head.splitlines() if ":" in line)
        title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), page.stem)
        lead = text.split("\n## ", 1)[0].split("\n", 2)[-1].strip()
        row = method_record(title, lead, _blocks(text, "##"), cues, f"docs/methods/{page.name}")
        row["id"], row["locator"] = f"method:{page.stem}", f"docs/methods/{page.name}"
        rows.append(row)
    return rows


# -- the engine's own nodes -------------------------------------------------------------------------------------------

def _line(text: str, pattern: str) -> int:
    """The first line of ``text`` that names ``pattern`` (as ``build_index.named`` reads it), counted from 1."""
    bi = load_build_index()
    return next((n for n, line in enumerate(text.splitlines(), 1) if bi.named(line, pattern)), 1)


def _names_ops(text: str, ops: list[str]) -> list[tuple[str, int]]:
    bi = load_build_index()
    found = bi.ops_named(text, ops)
    lines = text.splitlines()
    return [(op, next((n for n, line in enumerate(lines, 1) if bi.ops_named(line, [op])), 1)) for op in found]


def _names_tools(text: str, tools: list[str]) -> list[tuple[str, str, int]]:
    """The open image's tools ``text`` names: (tool, the name it used, line)."""
    bi = load_build_index()
    out = []
    for tool in bi.tools_named(text, tools):
        pattern = next(p for p in bi.TOOL_NAMES.get(tool, (tool,)) if bi.named(text, p))
        out.append((tool, pattern.strip("`"), _line(text, pattern)))
    return out


# Search vocabulary for user intents. Keep names descriptive so an alias never
# implies the host has installed a model or that a skill has already been read.
OP_ALIASES = {
    "web.capture": ["screen recording", "record a website", "网页录屏"],
    "web.snapshot": ["webpage screenshot", "browser still", "网页截图"],
    "web.pdf": ["print website", "page to PDF", "网页打印文档"],
    "glsl.render": ["fragment shader", "shader animation", "片元着色器"],
    "lottie.render": ["Bodymovin animation", "Lottie export", "矢量动画渲染"],
    "manim.render": ["animate equations", "math explainer", "数学动画"],
    "mermaid.render": ["Mermaid flowchart", "sequence diagram", "流程图渲染"],
    "graphviz.render": ["DOT diagram", "dependency graph", "关系图绘制"],
    "typst.compile": ["typeset document", "Typst PDF", "文档排版"],
    "sandbox.run": ["run a script", "custom code", "沙箱脚本"],
    "blender.preview": ["viewport preview", "playblast", "视口预览"],
    "blender.render": ["Cycles render", "render a blend file", "三维场景渲染"],
    "ffmpeg.run": ["FFmpeg command", "filter graph", "音视频命令"],
    "media.transcode": ["video conversion", "change codec", "视频转码"],
    "video.frames": ["extract frames", "frame sampling", "提取视频帧", "视频抽帧"],
    "audio.process": ["edit audio", "audio processing", "音频处理"],
    "media.probe": ["inspect streams", "media metadata", "媒体流信息"],
    "media.verify": ["verify delivery", "check media format", "交付规格检查"],
    "media.join": ["join media", "combine audio and video", "音画合成"],
    "audio.transcribe": ["speech to text", "automatic transcription", "语音转文字"],
    "media.evidence": ["black frame detection", "video evidence", "黑帧检测"],
    "media.concat": ["concatenate clips", "stitch footage", "拼接视频"],
    "image.convert": ["image conversion", "change image format", "图片格式转换"],
    "svg.trace": ["vectorize bitmap", "raster to vector", "位图矢量化"],
    "svg.render": ["rasterize vector", "SVG to PNG", "矢量图栅格化"],
    "image.sheet": ["contact sheet", "thumbnail grid", "缩略图集"],
    "image.edit": ["edit pixels", "photo adjustments", "图像编辑"],
    "image.pixel_clean": ["clean pixel art", "pixel grid cleanup", "像素画清理"],
    "image.cutout": ["alpha cutout", "apply a mask", "透明抠图"],
    "image.remove_background": ["background removal", "remove background", "去除背景", "去背景"],
    "image.detect": ["object detection", "find objects", "目标检测"],
    "image.segment": ["object mask", "still segmentation", "图像分割"],
    "video.segment": ["track a mask", "video rotoscoping", "视频分割", "跟踪遮罩"],
    "video.face_replace": ["face swap", "faceswap", "swap faces", "face swapping", "face replacement", "facial compositing", "donor face", "换脸", "人脸替换"],
    "audio.voice_convert": ["voice clone", "voice cloning", "clone a voice", "voice conversion", "speech to speech", "timbre transfer", "声音克隆", "语音克隆", "音色转换"],
    "audio.clean": ["denoise speech", "remove hiss", "语音降噪"],
    "audio.measure": ["audio metering", "measure loudness", "响度测量"],
    "video.face_match": ["face matching", "identity alignment", "human identity alignment", "facial identity consistency", "character likeness", "same person across shots", "identity drift", "人脸一致性", "身份对齐"],
    "face.readback": ["facial landmarks", "face motion check", "人脸关键点"],
    "blender.check": ["inspect blend file", "Blender validation", "场景文件检查"],
    "cad.build": ["parametric CAD", "solid modeling", "参数化建模"],
    "model.preview": ["turntable preview", "inspect 3D asset", "模型转台预览"],
    "mesh.collision": ["collision mesh", "collision geometry", "碰撞网格"],
    "measure.mesh_match": ["shape comparison", "mesh similarity", "网格形状比较"],
    "human.build": ["digital human", "parametric character", "数字人建模"],
    "previs.render": ["previsualization", "blocking render", "动态预演"],
    "matte.render": ["matte painting", "painted backdrop", "数字绘景"],
    "board.from_previs": ["storyboard panels", "previs boards", "分镜生成"],
    "motion.retarget": ["transfer animation", "retarget skeleton", "动作重定向"],
    "motion.match": ["match motion", "motion library search", "动作匹配"],
    "video.pose_track": ["skeleton tracking", "body landmarks", "骨骼跟踪"],
    "video.camera_solve": ["camera tracking", "matchmove", "相机解算"],
    "real2sim.reconstruct": ["scene reconstruction", "real to simulation", "场景重建"],
    "measure.xray": ["xray comparison", "inspect occlusion", "透视比对"],
    "real2sim.fit_pose": ["pose fitting", "align object pose", "姿态拟合"],
    "real2sim.fit_light": ["light fitting", "estimate illumination", "光照拟合"],
    "puppet.render": ["puppet animation", "2D puppetry", "木偶动画"],
    "audio.speaker_match": ["speaker similarity", "voice identity", "speaker verification", "声纹匹配"],
    "audio.line_check": ["dialogue accuracy", "check spoken words", "台词校对"],
    "audio.dialogue_time": ["dialogue timing", "time a line", "对白时长"],
    "audio.voice_consistency": ["speaker continuity", "voice consistency", "voice drift", "声线一致性"],
    "audio.adr": ["dialogue replacement", "automatic dialogue replacement", "对白替换"],
    "story.compile": ["branching story", "Ink script", "分支剧情"],
    "interactive.play": ["exercise an interactive scene", "interactive playback", "交互场景回放"],
    "material.synth": ["procedural material", "PBR texture", "程序化材质"],
    "video.depth": ["depth estimation", "depth map", "深度估计"],
    "image.inpaint": ["fill missing pixels", "object removal", "图像修复"],
    "image.geometry": ["monocular geometry", "image to geometry", "单目几何"],
    "image.lift_to_splat": ["single image splat", "photo to splats", "单图高斯重建"],
    "video.mocap": ["motion capture", "video to BVH", "body mocap", "动作捕捉"],
    "splat.train": ["train Gaussian splats", "multi view splats", "高斯泼溅训练"],
    "audio.speak": ["text to speech", "speech synthesis", "synthetic narration", "TTS", "语音合成"],
    "audio.direct": ["direct a voice", "prosody direction", "语音表演指导"],
    "video.lip_sync": ["lip sync", "lipsync", "mouth alignment", "口型同步"],
    "video.portrait_animate": ["facial reenactment", "portrait animation", "transfer expressions", "talking portrait", "肖像驱动", "表情迁移"],
    "video.grade_match": ["match colors", "color transfer", "色彩匹配"],
    "video.relight": ["change lighting", "video relighting", "视频重打光"],
    "video.interpolate": ["frame interpolation", "slow motion", "视频插帧"],
    "video.upscale": ["video upscaling", "increase video resolution", "视频超分辨率"],
    "face.from_audio": ["audio driven face", "speech to facial curves", "音频驱动表情"],
    "measure.replay": ["replay comparison", "verify replay", "回放对比"],
    "measure.motion": ["motion quality", "motion verification", "运动质量评估"],
    "measure.cuts": ["shot boundaries", "edit timing", "镜头切点检测"],
    "measure.layout": ["check alignment", "layout verification", "布局对齐检查"],
    "measure.trace": ["compare traces", "trace verification", "运行轨迹对比"],
    "measure.visual": ["perceptual similarity", "visual difference", "视觉相似度"],
    "measure.text_match": ["text image similarity", "match a prompt", "图文相似度"],
    "measure.audio_match": ["audio similarity", "match reference sound", "音频相似度"],
    "physics.batch": ["parallel simulation", "physics replicas", "批量物理模拟"],
    "physics.run": ["simulate dynamics", "physics simulation", "动力学仿真"],
    "physics.control": ["controller rollout", "simulate a controller", "控制器仿真"],
    "physics.measure": ["physics checks", "simulation stability", "物理验证"],
    "hair.batch": ["hair simulation", "strand dynamics", "毛发模拟"],
    "crowd.run": ["crowd simulation", "pedestrian movement", "人群模拟"],
    "physics.fit": ["fit physical parameters", "system identification", "物理参数拟合"],
    "measure.trajectory": ["compare paths", "trajectory error", "运动轨迹比较"],
    "sound.cues": ["cue sheet", "time sound cues", "音效提示表"],
    "score.from_cuts": ["score to picture", "music hit points", "spotting session", "配乐对齐剪辑"],
    "music.midi": ["MIDI composition", "MIDI sequencing", "note editing", "compose a melody", "arrange chords", "piano roll", "作曲", "编曲"],
    "music.render": ["mini music production", "music production", "orchestral arrangement", "orchestra", "orchestration", "orchestra composition", "orchestral composition", "electronic music composition", "electronic music", "synthesizer", "synthesiser", "synth", "virtual instrument", "render stems", "管弦乐", "管弦乐编曲", "电子音乐", "音乐制作", "合成器"],
    "sound.patch": ["modular synthesis", "Pure Data synthesis", "synth patch", "build a synthesizer", "模块化合成"],
    "sound.resample": ["sampling", "sample chopping", "sampler", "sample slicing", "sample bank", "time stretching", "pitch shifting", "resampling", "采样", "切片采样"],
    "sound.measure": ["measure tempo", "beat analysis", "check pitch", "节拍检测"],
    "chem.run": ["molecular modeling", "chemistry simulation", "分子建模"],
    "chem.measure": ["check molecular geometry", "molecule validation", "分子几何检查"],
    "chem.batch": ["batched molecular dynamics", "GPU chemistry", "MACE simulations", "OpenMM replicas", "批量分子动力学"],
    "particles.batch": ["fluid simulation", "particle dynamics", "流体模拟"],
    "sound.design": ["sound design", "synthesize effects", "音效设计"],
    "foley.events": ["contact sounds", "footstep synchronization", "动作拟音"],
    "mix.build": ["mix stems", "audio mixing", "mixdown", "混音"],
    "sound.spatial": ["spatial audio", "binaural mix", "ambisonics", "空间音频"],
}


# These terms refer to skill attachments, including offline helpers. They must
# not produce a fictitious hosted operation or an availability claim.
SKILL_ALIASES = {
    "render-box-planning": ["media workflow planning", "choose a render tool", "plan a production",
                            "map reference inputs", "制作流程规划", "选择渲染工具", "素材角色分配"],
    "render-box": ["model selection", "combined model weights", "warm runtime budget", "model eligibility"],
    "render-box-identity": ["Chatterbox Nano", "OpenVoice V2 conversion", "LivePortrait expression transfer",
                            "consented voice transfer", "facial landmark alignment", "cast continuity",
                            "人声克隆", "人脸对齐", "角色一致性"],
    "render-box-sound-synthesis": ["Anticipatory Music Transformer", "MIDI infill", "music21 key detection",
                                   "mir_eval note comparison", "note onset precision", "score review", "SFZ mapping",
                                   "sampler velocity layers", "Surge XT patch", "electronic arrangement",
                                   "orchestral voicing", "旋律续写", "调性分析", "音符比对", "乐谱校验", "交响乐编曲"],
}


# Some declared filenames use a conventional suffix distinct from their format ID.
# Only unambiguous reviewed suffixes belong here. A generic .xml is not a declaration of MJCF.
OUTPUT_FORMAT_IDS = {"mid": "midi"}


def declared_format_edges(name: str, outputs: tuple[str, ...]) -> list[dict]:
    """Retain the evidence for the actual filename. merge() drops unknown optional format nodes."""
    result = []
    for output in outputs:
        tail = output.rsplit("/", 1)[-1]
        ext = tail.rsplit(".", 1)[-1].lower() if "." in tail else ""
        if re.fullmatch(r"[a-z0-9]{2,5}", ext):
            target = OUTPUT_FORMAT_IDS.get(ext, ext)
            result.append({"type": "uses", "to": f"format:{target}",
                           "evidence": f"ops.py row {name}: writes {output}", "optional": True})
    return result


def verified_source_edges(nodes: dict[str, dict], edges: list[dict], record: dict) -> list[dict]:
    """A definition read in an indexed repository at exactly its pin supports a provenance link only."""
    linked = {(e["from"], e["to"]) for e in edges}
    result = []
    for key, seen in sorted((record.get("nodes") or {}).items()):
        node = nodes.get(key) or {}
        if node.get("type") not in ("method", "verifier"):
            continue
        locator = node.get("locator") or ""
        match = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/blob/([0-9a-f]{40})/(.+)", locator)
        if not match or seen.get("locator") != locator or seen.get("read") is not True:
            continue
        repo, pin, path = match.groups()
        target = "repo:" + repo.lower()
        source = nodes.get(target) or {}
        if (key, target) in linked or (target, key) in linked:
            continue
        if (source.get("type") != "repo" or source.get("pin") != pin or seen.get("pinned") != pin
                or (source.get("locator") or "").lower() != "https://github.com/" + repo.lower()
                or not re.fullmatch("[0-9a-f]{64}", seen.get("sha256") or "")):
            continue
        reader = seen.get("reader") or {}
        if not (seen.get("score", 0) >= record.get("floor", 1.0)
                or (reader.get("locator") == locator and reader.get("verdict") == "defines")):
            continue
        result.append({"from": key, "type": "part_of", "to": target,
                       "evidence": f"graph-locators.json: definition read in {repo} at {pin}, {path}"})
    return result


def engine_nodes(engine: Path) -> list[dict[str, Any]]:
    """The engine's operations, skills and open-image tools, each with its locator in the tree, and the edges their
    own text and rows state: the operations and tools a skill names (``uses``, evidence: the SKILL.md line), the tools
    an operation's guidance names and the formats its declared outputs are written in (``uses``, evidence: the row)."""
    bi = load_build_index()
    base, source = bi.find_base(HERE)
    tree = bi.Tree(base, source, bi.tracked_files(base))
    writes = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        ops, tools, rows = bi.public_ops(tree), bi.manifest_tools(tree), bi.load_engine_module(tree, "ops").OPS
    finally:
        sys.dont_write_bytecode = writes
    op_names, tool_names = [op["name"] for op in ops], [tool["name"] for tool in tools]
    tool_id = {tool["name"]: f"tool:{slug(tool['name'])}" for tool in tools}
    nodes = []
    for op in ops:
        spec = rows[op["name"]]
        edges = [{"type": "uses", "to": tool_id[tool], "evidence": f"ops.py row {op['name']}: its guidance names {said}"}
                 for tool, said, _ in _names_tools(spec.guidance, tool_names)]
        edges.extend(declared_format_edges(op["name"], spec.declared_outputs))
        nodes.append({"id": f"op:{op['name']}", "type": "op", "name": op["name"],
                      "summary": clean(op.get("summary") or op.get("description")), "status": "offered" if op["carried"] else "waiting for a proven image", "state": op["state"],
                      "machines": list(spec.machines), "version": spec.version,
                      "guidance": clean(bi.worker_guidance(spec)), "locator": f"ops.py (OPS[{op['name']!r}])",
                      "aliases": [op.get("family") or "", *OP_ALIASES.get(op["name"], ())], "edges": edges})
    for tool in tools:
        nodes.append({"id": tool_id[tool["name"]], "type": "tool", "name": tool["name"],
                      "summary": clean(tool.get("summary") or tool.get("purpose") or tool.get("description")),
                      "licence": tool.get("licence"), "status": "in the open image", "locator": tool.get("source"),
                      "pin": clean(str(tool.get("version") or "")) or None})
    for skill_md in sorted(tree.file("skills").glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        head = bi.front_matter(text)
        name = skill_md.parent.name
        where = f"skills/{name}/SKILL.md"
        # The index also counts companion lessons. Prefer a citation in the main skill,
        # then the first chapter that teaches the operation or names the tool.
        citations = {}
        for chapter in dict.fromkeys([where, *tree.walk(f"skills/{name}")]):
            if not chapter.endswith(".md") or chapter.endswith("/SOURCES.md"):
                continue
            lesson = text if chapter == where else tree.read(chapter)
            for op, line in _names_ops(lesson, op_names):
                citations.setdefault(f"op:{op}", f"{chapter}:{line} names {op}")
            for tool, said, line in _names_tools(lesson, tool_names):
                citations.setdefault(tool_id[tool], f"{chapter}:{line} names {said}")
        edges = [{"type": "uses", "to": key, "evidence": evidence} for key, evidence in citations.items()]
        nodes.append({"id": f"skill:{name}", "type": "skill", "name": name,
                      **({"aliases": SKILL_ALIASES[name]} if name in SKILL_ALIASES else {}),
                      "summary": clean(head.get("description")), "locator": where, "edges": edges})
    return nodes


# -- assembly ---------------------------------------------------------------------------------------------------------

def read_records(paths: Iterable[Path]) -> list[dict[str, Any]]:
    rows = []
    for path in paths:
        if path.is_file():
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if line.strip():
                    row = json.loads(line)
                    row.setdefault("source", f"{path.name}:{n}")
                    rows.append(row)
    return rows


def norm(text: str) -> str:
    """Lower-case words joined by single spaces: how names, aliases and text are compared."""
    return " ".join(re.findall(r"[a-z0-9]+", str(text).lower()))


def terms(node: dict) -> list[str]:
    """What text calls ``node``: its name, the last part of its id, a repository's or model's short name, an arXiv
    number, and its aliases, normalised, shortest dropped."""
    tail = node["id"].split(":", 1)[1]
    out = [node.get("name") or "", tail, tail.rsplit("/", 1)[-1], *(node.get("aliases") or ())]
    if node["id"].startswith("paper:arxiv:"):
        out.append(node["id"][len("paper:arxiv:"):])
    return sorted({t for t in map(norm, out) if len(t) >= 3}, key=lambda t: (-len(t), t))


def names_in(node: dict, other: dict, fields: tuple[str, ...] = (*TEXT_FIELDS, "locator")) -> str | None:
    """Where ``node``'s own text (``fields``) names ``other``: ``"<field> names '<term>'"``, or None."""
    for field in fields:
        text = f" {norm(node.get(field) or '')} "
        for term in terms(other):
            if f" {term} " in text:
                return f"{node['id']} {field} names '{term}'"
    return None


def licence_ids(value: str | None) -> list[str]:
    """The licence nodes a licence field names: each SPDX id of the expression, without ``-only``/``-or-later``. A
    ``LicenseRef-`` id is one project's own terms, read in its field, and is no node."""
    out = []
    for token in re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", value or ""):
        token = re.sub(r"-(?:only|or-later)$|\+$", "", token.strip()).lower()
        if token and not token.startswith("licenseref-"):
            out.append(f"licence:{token}")
    return out


def merge(rows: Iterable[dict[str, Any]], public: bool) -> tuple[dict[str, dict], list[dict]]:
    """Nodes and edges from every row. A node's fields come from the first row that fills them. Every edge carries
    its evidence: as written in its row, else where the text of either end names the other, else it stops the build;
    a licence edge comes only from the licence field (the private graph's edges from a post may cite only the post), an engine row's optional edge (a format it writes) only when
    that format is a node, and an operation named in any node's text links that node to it."""
    nodes: dict[str, dict] = {}
    edges: dict[tuple, dict] = {}
    problems: list[str] = []
    for row in rows:
        node_id, kind = row["id"], row.get("type") or row["id"].split(":", 1)[0]
        m = ID.match(node_id)
        if not m or m.group(1) != kind or kind not in NODE_TYPES:
            raise ValueError(f"bad node id {node_id!r} for type {kind!r} ({row.get('source')})")
        if public and kind not in PUBLIC_TYPES:
            continue
        node = nodes.setdefault(node_id, {"id": node_id, "type": kind})
        for field in (*NODE_FIELDS, *(METHOD_FIELDS if kind == "method" else ("guidance", "machines", "version") if kind == "op" else ())):
            value = row.get(field)
            if field in ("aliases", "formerly"):
                merged = sorted({a for a in [*node.get(field, []), *(value or [])] if clean(a)})
                if merged:
                    node[field] = merged
            elif node.get(field) in (None, "") and value not in (None, "", []):
                node[field] = clean(value) if isinstance(value, str) else value
        # Provider documentation supports identity only. A model locator still requires a weights page.
        if "provider_doc" in row:
            url = row["provider_doc"]
            if (kind != "model" or not isinstance(url, str) or len(url) > 1024 or
                    not re.fullmatch(r"https://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?:/[-A-Za-z0-9./_~+]*)?", url)
                    or node.setdefault("provider_doc", url) != url):
                raise ValueError(f"invalid or conflicting provider documentation for {node_id}")
        for edge in row.get("edges") or ():
            if edge["to"].startswith("licence:"):
                raise ValueError(f"edge {node_id} {edge['type']} {edge['to']}: a licence comes from the licence "
                                 f"field, never an edge ({row.get('source')})")
            key = (node_id, edge["type"], edge["to"])
            if key not in edges or (edge.get("evidence") and not edges[key].get("evidence")):
                edges[key] = {"from": node_id, "type": edge["type"], "to": edge["to"],
                              "evidence": clean(edge.get("evidence")), "optional": edge.get("optional", False)}
    for node in nodes.values():
        node.setdefault("name", node["id"].split(":", 1)[1])
        for target in licence_ids(node.get("licence")):
            if target in nodes:
                edges[(node["id"], "requires", target)] = {"from": node["id"], "type": "requires", "to": target,
                                                          "evidence": f"licence field: {node['licence']}"}
            elif node["type"] != "licence":
                problems.append(f"{node['id']}: licence {node['licence']!r} names {target}, which is no node")
    ops = sorted(n[3:] for n in nodes if n.startswith("op:"))
    if ops:
        op_text = re.compile(r"(?<![\w.])(" + "|".join(map(re.escape, sorted(ops, key=len, reverse=True))) +
                             r")(?![\w]|\.\w)")
        pairs = {(k[0], k[2]) for k in edges}
        for node in nodes.values():
            if node["type"] in ("op", "skill"):
                continue  # their own rows name their operations
            for field in TEXT_FIELDS:
                for op in op_text.findall(node.get(field) or ""):
                    key = (node["id"], "uses", f"op:{op}")
                    if (node["id"], f"op:{op}") not in pairs and key not in edges:
                        edges[key] = {"from": node["id"], "type": "uses", "to": f"op:{op}",
                                      "evidence": f"{node['id']} {field} names {op}"}
    part_of: dict[str, set[str]] = {}
    for (source, kind, target) in edges:
        if kind == "part_of":
            part_of.setdefault(source, set()).add(target)
    kept = []
    for key in sorted(edges):
        edge = edges[key]
        if edge["type"] not in EDGE_TYPES:
            raise ValueError(f"unknown edge type {edge['type']!r} on {edge['from']}")
        if edge["to"] not in nodes:
            if edge.pop("optional", False) or (public and edge["to"].split(":", 1)[0] not in PUBLIC_TYPES):
                continue
            raise ValueError(f"edge {edge['from']} {edge['type']} {edge['to']}: no such node")
        edge.pop("optional", None)
        if edge["type"] == "requires" and public and not edge["to"].startswith("licence:"):
            source = nodes[edge["from"]]
            if source["type"] in DECLARES:
                edge["evidence"] = names_in(source, nodes[edge["to"]], DECLARES[source["type"]])
                if not edge["evidence"]:
                    problems.append(f"{edge['from']} requires {edge['to']}, which its "
                                    f"{' or '.join(DECLARES[source['type']])} never names: a dependency is declared "
                                    f"there, else the edge is uses")
                    continue
            elif not edge["evidence"]:
                problems.append(f"{edge['from']} requires {edge['to']} with no written evidence from a manifest")
                continue
        if not edge["evidence"]:
            if edge["type"] in NEEDS_EVIDENCE:
                raise ValueError(f"edge {edge['from']} {edge['type']} {edge['to']} needs its evidence")
            edge["evidence"] = names_in(nodes[edge["from"]], nodes[edge["to"]]) or \
                names_in(nodes[edge["to"]], nodes[edge["from"]])
        read = READ_ONLY.match(edge["evidence"] or "")
        repo = f"repo:{read.group(1)}".lower() if read else None
        if read and public and not (edge["type"] == "part_of" and edge["to"] == repo) and not (
                edge["to"].split(":", 1)[0] in ("method", "verifier") and repo in part_of.get(edge["from"], ()) and
                repo in part_of.get(edge["to"], ())):
            problems.append(f"edge {edge['from']} {edge['type']} {edge['to']}: its evidence says which files were "
                            f"read, not where they name {edge['to']}")
        if not edge["evidence"] and public:  # the private graph's posts are their edges' own source
            problems.append(f"edge {edge['from']} {edge['type']} {edge['to']} has no evidence")
        kept.append(edge)
    if problems:
        raise ValueError(f"{len(problems)} problems: " + "; ".join(problems[:20]))
    return nodes, kept


# -- the rules a finished graph keeps ---------------------------------------------------------------------------------

def locator_of(node: dict) -> str | None:
    """The node's locator as written, else the one its id gives: a repository's GitHub page, an arXiv paper's page."""
    if node.get("locator"):
        return node["locator"]
    tail = node["id"].split(":", 1)[1]
    if node["type"] == "repo":
        return f"https://github.com/{tail}"
    if node["id"].startswith("paper:arxiv:"):
        return f"https://arxiv.org/abs/{tail[len('arxiv:'):]}"
    return None


def alias_ranks(nodes: dict[str, dict], edges: list[dict]) -> dict[str, list[str]]:
    """Every alias more than one node carries, with its nodes ranked: the node whose own name it is first, then the
    nodes linked to that one, then by how many links each has, then by id. An alias that is one node's own name and
    another's alias, with no link between the two, has no rank: it stops the build."""
    linked = {(e["from"], e["to"]) for e in edges} | {(e["to"], e["from"]) for e in edges}
    degree: dict[str, int] = {}
    for e in edges:
        degree[e["from"]] = degree.get(e["from"], 0) + 1
        degree[e["to"]] = degree.get(e["to"], 0) + 1
    holders: dict[str, set[str]] = {}
    owners: dict[str, set[str]] = {}
    for node in nodes.values():
        owners.setdefault(norm(node["name"]), set()).add(node["id"])
        for alias in node.get("aliases") or ():
            if norm(alias):
                holders.setdefault(norm(alias), set()).add(node["id"])
    ranks, problems = {}, []
    for alias, ids in sorted(holders.items()):
        own = owners.get(alias, set())
        loose = sorted(i for i in ids - own if own and not any((i, o) in linked for o in own))
        if loose:
            problems.append(f"alias {alias!r} of {loose} is the name of {sorted(own)}, with no link between them")
        everyone = ids | own
        if len(everyone) > 1:
            ranks[alias] = sorted(everyone, key=lambda i: (i not in own, not any((i, o) in linked for o in own),
                                                         -degree.get(i, 0), i))
    if problems:
        raise ValueError(f"{len(problems)} ambiguous aliases: " + "; ".join(problems[:20]))
    return ranks


def audit(nodes: dict[str, dict], edges: list[dict], sources: dict | None) -> list[str]:
    """What a finished graph may not have: a skill or operation with no link, a node with no summary, a node with
    no locator (``NO_LOCATOR`` says which have none and why, and ``graph-sources.json``'s ``post_only`` the nodes
    read only from saved posts), two nodes of one type with one name or one locator
    (merge them, keeping the old id in ``formerly``), an old id used again, and an included source decision whose
    public node is missing without a stated reason (``graph-sources.json``)."""
    problems = []
    touched = {e["from"] for e in edges} | {e["to"] for e in edges}
    problems += [f"{i} has no link" for i in sorted(nodes) if nodes[i]["type"] in ("skill", "op") and i not in touched]
    problems += [f"{i} has no summary" for i in sorted(nodes) if not nodes[i].get("summary")]
    post_only = set((sources or {}).get("post_only") or ())
    problems += [f"{i} has no locator" for i in sorted(nodes)
                 if not locator_of(nodes[i]) and i not in NO_LOCATOR and i not in post_only]
    seen: dict[tuple, str] = {}
    for i in sorted(nodes):
        node = nodes[i]
        keys = [("name", node["type"], norm(node["name"]))]
        if locator_of(node) and node["type"] in IDENTIFIED_BY_LOCATOR:
            keys.append(("locator", node["type"], norm(re.sub(r"^https?://(www\.)?", "", locator_of(node).lower()))))
        for key in keys:
            if key in seen and not (key[0] == "name" and locator_of(node) and locator_of(nodes[seen[key]]) and
                                    locator_of(node) != locator_of(nodes[seen[key]])):
                problems.append(f"{seen[key]} and {i} are one {node['type']} (same {key[0]}): merge them")
            seen.setdefault(key, i)
    formerly = {old: i for i in nodes for old in nodes[i].get("formerly") or ()}
    problems += [f"{old} is {formerly[old]}'s old id, used again" for old in sorted(formerly) if old in nodes]
    if sources is not None:
        for ref in sources["named"]:
            if ref not in nodes and ref not in formerly and ref not in sources["elsewhere"]:
                problems.append(f"source decisions name {ref}: no node, no old id, no stated reason")
    return problems


def operation_readings(path: Path, engine_rows: list[dict]) -> dict[str, tuple[str, list[dict]]]:
    """Optional public reading notes, keyed by operation name. Only declared operation pages get a section.

    Titles and URLs are searchable. They supply no aliases, edges, skills or new paths. Links are never fetched.
    Keep each row to a public HTTPS reference, its relevance and limitation. Reviewed is an optional review date.
    """
    if not path.is_file():
        return {}

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path.name}: repeated key")
            result[key] = value
        return result

    def literal(text: str) -> str:
        return re.sub(r"([\\*`\[\]])", r"\\\1", html.escape(text, quote=False))

    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    ops = {op["name"]: op["id"] for op in engine_rows if op["type"] == "op"}
    if not isinstance(data, dict) or data.keys() - ops.keys():
        raise ValueError(f"{path.name}: expected an object keyed by exact operation names")
    limits = {"name": 180, "url": 1024, "relevance": 800, "limitation": 800}
    # A plain link only. No user information, query strings, raw HTML or Markdown delimiters.
    link = re.compile(r"https://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}"
                      r"(?:/[-A-Za-z0-9./_~+@:]*)?(?:#[-A-Za-z0-9./_~+:]+)?")
    sections = {}
    for name, rows in data.items():
        if not isinstance(rows, list) or not 1 <= len(rows) <= 12:
            raise ValueError(f"{path.name}: expected 1 to 12 readings for {name}")
        lines = ["", "## Primary sources and limits", "",
                 "These references explain methods and tools. Check the installed version and test your own output.", ""]
        seen = set()
        for number, row in enumerate(rows, 1):
            where = f"{path.name}: {name} reading {number}"
            if not isinstance(row, dict) or row.keys() - {"reviewed"} != limits.keys():
                raise ValueError(f"{where}: expected {', '.join(limits)} and optional reviewed")
            for field, limit in limits.items():
                value = row[field]
                if not isinstance(value, str) or not value.strip() or not value.isprintable() or len(value) > limit:
                    raise ValueError(f"{where}: invalid {field}")
            url = row["url"]
            if not link.fullmatch(url) or url in seen:
                raise ValueError(f"{where}: expected a unique public HTTPS link")
            seen.add(url)
            stamp = ""
            if "reviewed" in row:
                reviewed = row["reviewed"]
                try:
                    if date.fromisoformat(reviewed).isoformat() != reviewed:
                        raise ValueError
                except (TypeError, ValueError):
                    raise ValueError(f"{where}: reviewed must be a YYYY-MM-DD date") from None
                stamp = f" · Reviewed {reviewed}"
            lines += [f"- [{literal(row['name'])}]({url}){stamp} · {literal(row['relevance'])}",
                      f"  **Limit** · {literal(row['limitation'])}"]
        sections[ops[name]] = ("\n".join(lines) + "\n", rows)
    return sections


def page_path(node_id: str) -> str:
    kind, name = node_id.split(":", 1)
    stem = re.sub(r"[^a-z0-9_.-]+", "--", name).strip("-.")[:120] or "x"
    return f"{GRAPH_DIR}/nodes/{kind}/{stem}.md"


def render_page(node: dict, by_id: dict[str, dict], out_edges: list[dict], in_edges: list[dict],
                shared: list[tuple[str, list[str]]] = ()) -> str:
    here = node["page"].rsplit("/", 1)[0]

    def link(other: str) -> str:
        target = by_id[other]
        rel = Path(target["page"]).relative_to(here) if target["page"].startswith(here + "/") else \
            Path("..") / Path(target["page"]).relative_to(GRAPH_DIR + "/nodes")
        return f"[{target['name']}]({rel.as_posix()}) (`{other}`)"

    lines = [f"# {node['name']}", "", f"{TYPE_LABEL[node['type']]} · `{node['id']}`", ""]
    if node.get("summary"):
        lines += [node["summary"], ""]
    facts = [(label, node.get(field)) for label, field in (("Source", "locator"), ("Source", "locator_note"), ("Pinned at", "pin"),
                                                           ("Licence", "licence"), ("Weights (GB)", "weights_gb"),
                                                           ("Status", "status"), ("State", "state"))]
    lines += [f"- {label}: {value}" for label, value in facts if value not in (None, "")]
    if node.get("provider_doc"):
        lines.append(f"- [Provider documentation]({node['provider_doc']}) · Check weights, terms and access separately.")
    if node["type"] == "op" and node.get("machines"):
        lines.append(f"- Operation version {node['version']}")
        lines.append("- Eligible workers in preference order · " + ", ".join(node["machines"]))
    if node.get("aliases"):
        lines.append("- Also called: " + ", ".join(node["aliases"]))
    if node.get("formerly"):
        lines.append("- Formerly: " + ", ".join(f"`{old}`" for old in node["formerly"]))
    for alias, ids in shared:
        others = [i for i in ids if i != node["id"]]
        lines.append(f"- '{alias}' also names, in rank order: " + ", ".join(f"`{i}`" for i in others))
    if node["type"] == "method":
        for label, field in (("When to use", "trigger"), ("Decide", "decision"), ("Inputs", "inputs"),
                             ("Method", "method"), ("Expected artifact", "expected_artifact"), ("Check", "check"),
                             ("Failure clue", "failure_clue"), ("Provenance", "provenance")):
            repeats = {"method": "decision", "trigger": "summary", "failure_clue": "expected_artifact"}.get(field)
            if node.get(field) and not (repeats and node.get(field) == node.get(repeats)):
                lines += ["", f"## {label}", "", node[field]]
    if node["type"] == "op" and node.get("guidance") and node["guidance"] != node.get("summary"):
        lines += ["", "## Guidance", "", node["guidance"]]
    if out_edges:
        lines += ["", "## Links", ""]
        lines += [f"- {e['type'].replace('_', ' ')} {link(e['to'])}" + (f": {e['evidence']}" if e["evidence"] else "")
                  for e in out_edges]
    if in_edges:
        lines += ["", "## Linked from", ""]
        lines += [f"- {link(e['from'])} {e['type'].replace('_', ' ')} this" for e in in_edges]
    return "\n".join(lines).replace("\n\n\n", "\n\n") + "\n"


def published_method_tools(methods: list[dict], tools: list[dict]) -> None:
    """Link each published method to the open image's tools its text names (evidence: its page section)."""
    names = {t["name"]: t["id"] for t in tools if t.get("status") == "in the open image"}
    for row in methods:
        text = "\n".join(str(row.get(f) or "") for f in TEXT_FIELDS)
        row["edges"] = [{"type": "uses", "to": names[tool], "evidence": f"{row['locator']} names {said}"}
                        for tool, said, _ in _names_tools(text, sorted(names))]


def alternative_problems(edges: list[dict], record: dict) -> list[str]:
    """``alternative_to`` claims that one thing can be used instead of the other for the same job. Sharing a topic or a
    word is not that (one makes and the other checks; a step is not the whole procedure), and the extractor's note
    cannot tell them apart, so each edge stands only with a reader's ``same_job`` verdict in ``graph-alternatives.json``
    that names the job; an edge judged ``different_job`` or ``unclear`` is removed from the records."""
    seen = record.get("edges") or {}
    out = []
    for e in edges:
        if e["type"] != "alternative_to":
            continue
        key = f"{e['from']} alternative_to {e['to']}"
        verdict = seen.get(key) or {}
        if verdict.get("verdict") != "same_job" or not verdict.get("job"):
            out.append(f"{key}: no reader's same_job verdict naming the job in graph-alternatives.json "
                       f"(found {verdict.get('verdict') or 'none'})")
    return out


def locator_problems(nodes: dict[str, dict], record: dict) -> list[str]:
    """A method's or verifier's GitHub locator is the file that defines it, at a commit: a folder or a branch is not
    one, and the file must be in ``graph-locators.json`` as read at that same locator, holding at least the floor of
    the node's own words, or carry a reader's verdict that it defines the node in other words. A method no one file
    defines points at the repository at a commit (``tree/<sha>``) with a reader's ``whole_repository`` verdict. A
    locator written as a repository's name is not an address and fails. A locator that is no GitHub page (a post, a
    paper, a site) is not read and not held here."""
    floor, read = record.get("floor", 1.0), record.get("nodes") or {}
    out = []
    for i in sorted(nodes):
        loc = nodes[i].get("locator") or ""
        if nodes[i]["type"] in ("method", "verifier") and NAMED_REPOSITORY.match(loc):
            out.append(f"{i}: locator {loc} names a repository without its address: the file at a commit")
            continue
        if nodes[i]["type"] not in ("method", "verifier") or not loc.startswith("https://github.com/"):
            continue
        seen = read.get(i) or {}
        reader = seen.get("reader") or {}
        if reader.get("locator") == loc and reader.get("verdict") == "whole_repository" and GITHUB_ROOT.match(loc):
            continue
        if not GITHUB_FILE.match(loc):
            out.append(f"{i}: locator {loc} is a folder or a branch, not the file that defines it at a commit")
        elif seen.get("locator") != loc or not seen.get("read"):
            out.append(f"{i}: locator not read as it stands; run graph_locators.py verify --only {i}")
        elif seen["score"] < floor and not (reader.get("locator") == loc and reader.get("verdict") == "defines"):
            out.append(f"{i}: its locator holds {seen['score']} of its words, under {floor}: not the file that "
                       f"defines it")
    return out


def read_sources() -> dict | None:
    """The public node ids the source decisions name (``graph-sources.json``), or None without the file."""
    return json.loads(SOURCES.read_text(encoding="utf-8")) if SOURCES.is_file() else None


def build(engine: Path, extra: Iterable[Path] = (), public: bool = True) -> dict[str, str]:
    """Every output file (path relative to the engine folder) and its text. A graph that breaks a rule of ``audit``
    or ``alias_ranks`` stops here, so the committed graph always keeps them."""
    engine_rows = engine_nodes(engine)
    readings = operation_readings(HERE / "operation-readings.json", engine_rows)
    methods = published_methods(engine / "docs")
    published_method_tools(methods, engine_rows)
    nodes, edges = merge([*engine_rows, *methods, *read_records([RECORDS, *extra])], public)
    sources = read_sources() if public and not extra else None
    for node in nodes.values():
        if locator_of(node):
            node["locator"] = locator_of(node)
        elif node["id"] in set((sources or {}).get("post_only") or ()):
            node["locator_note"] = POST_ONLY
    problems = audit(nodes, edges, sources)
    if public and not extra:
        definitions = json.loads(LOCATORS.read_text(encoding="utf-8"))
        problems += locator_problems(nodes, definitions)
        additions = verified_source_edges(nodes, edges, definitions)
        edges = sorted([*edges, *additions], key=lambda e: (e["from"], e["type"], e["to"]))
        problems += alternative_problems(edges, json.loads(ALTERNATIVES.read_text(encoding="utf-8")))
    if problems:
        raise ValueError(f"{len(problems)} problems: " + "; ".join(problems[:20]))
    ranks = alias_ranks(nodes, edges)
    order = sorted(nodes)
    pages: dict[str, str] = {}
    for node_id in order:
        path = page_path(node_id)
        while path in pages.values():
            path = path[:-3] + "-" + hashlib.sha256(node_id.encode()).hexdigest()[:6] + ".md"
        pages[node_id] = path
        nodes[node_id]["page"] = path
    out_by: dict[str, list] = {}
    in_by: dict[str, list] = {}
    for e in edges:
        out_by.setdefault(e["from"], []).append(e)
        in_by.setdefault(e["to"], []).append(e)
    # Attach after deriving links and aliases. Citing a method does not
    # assert that the installed worker implements it. Version the readings too.
    for key, (_, sources) in readings.items():
        nodes[key]["readings"] = sources
    body = {"nodes": [nodes[i] for i in order], "edges": edges, "aliases": ranks}
    version = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    counts = {"nodes": len(order), "edges": len(edges), "shared_aliases": len(ranks),
              "isolated": sum(1 for i in order if i not in out_by and i not in in_by),
              "by_type": {t: sum(1 for i in order if nodes[i]["type"] == t) for t in NODE_TYPES
                          if any(nodes[i]["type"] == t for i in order)},
              "by_edge": {t: sum(1 for e in edges if e["type"] == t) for t in EDGE_TYPES
                          if any(e["type"] == t for e in edges)}}
    graph = {"schema": SCHEMA, "version": version, "public": public, "generator": "docs/index/build_graph.py",
             "node_types": list(NODE_TYPES), "edge_types": list(EDGE_TYPES), "locator_rule": LOCATOR_RULE,
             "no_locator": NO_LOCATOR, "counts": counts, **body}
    files = {f"{GRAPH_DIR}/graph.json": json.dumps(graph, indent=1, sort_keys=True, ensure_ascii=False) + "\n"}
    shared = {}
    for alias, ids in ranks.items():
        for i in ids:
            shared.setdefault(i, []).append((alias, ids))
    for node_id in order:
        files[pages[node_id]] = render_page(nodes[node_id], nodes, out_by.get(node_id, []), in_by.get(node_id, []),
                                            shared.get(node_id, []))
        if node_id in readings:
            files[pages[node_id]] += readings[node_id][0]
    return files


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the committed graph instead of writing")
    ap.add_argument("--records", type=Path, action="append", default=[], help="another record file to add")
    ap.add_argument("--private", action="store_true", help="keep post and account nodes (never for the engine tree)")
    ap.add_argument("--out", type=Path, help="folder that stands for the engine folder (default: the engine)")
    args = ap.parse_args(argv)
    engine = HERE.parents[1]
    if args.private and not args.out:
        ap.error("--private writes only with --out, outside the engine tree")
    files = build(engine, args.records, public=not args.private)
    root = args.out or engine
    graph_root = root / GRAPH_DIR
    on_disk = {p.relative_to(root).as_posix() for p in graph_root.rglob("*") if p.is_file()} \
        if graph_root.is_dir() else set()
    if args.check:
        stale = sorted(p for p, text in files.items()
                       if not (root / p).is_file() or (root / p).read_text(encoding="utf-8") != text)
        stale += sorted(on_disk - files.keys())
        for path in stale[:20]:
            print(f"build_graph: {path} is stale; run docs/index/build_index.py", file=sys.stderr)
        return 1 if stale else 0
    for path in sorted(on_disk - files.keys()):
        (root / path).unlink()
    for path, text in files.items():
        target = root / path
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
