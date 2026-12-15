"""Build ``pipeline-style-variants.jsonl``: what each style changes in each stage of the studio pipeline.

Inputs, each the one source of its facts: the style pages (``docs/styles/<slug>.md``), the style lessons
(``grid-lessons-styles.jsonl``: steps, pitfalls and checks, each with its source), the operation boundaries
(``choices.jsonl``: each operation's best-for and not-for lines), the operation table (``ops.OPS``), the studio router
(``skills/render-studio/SKILL.md``: the stages in order and what each writes) and ``pipeline-style-overrides.json``
(a person's reading of where a lesson item belongs when its words point at the wrong stage; ``drop`` leaves an item
out, as for a check that claims ``measure.text_match`` reads words).

Each style follows the production kind ``pipeline-pointers.json`` names, with that kind's stages from
``pipelines.jsonl``: the work is first read against the studio router's stages, then each kind stage gathers the router
stages that sit in it (``REKEY``), and work the kind has no stage for is listed under ``unplaced``.

Every stage of every style is ``base`` (it runs as the base pipeline) or ``changed``. A changed stage carries what
the style makes there, its operations, values, failures and sources, one ``gate``: the measured check that ends the
round (operation, what passes, where it comes from, and the operation's not-for line it was screened against), and
``world``: what the world holds when the stage ends. Run:

    python build_pipeline_styles.py --lessons <grid-lessons-styles.jsonl> --choices <choices.jsonl> \
        --pipelines <pipelines.jsonl> --pointers <pipeline-pointers.json>

then ``python pipeline_style_pages.py`` to write the page sections.
"""

from __future__ import annotations

import argparse
import importlib
import json
import re
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
RENDER = HERE.parents[1]
# The engine as a private package rooted at its own folder, as build_index.py loads it: the same in Studio and in the
# public export, where the engine is the top of the repository.
if "_render_styles_engine" not in sys.modules:
    sys.modules["_render_styles_engine"] = types.ModuleType("_render_styles_engine")
    sys.modules["_render_styles_engine"].__path__ = [str(RENDER)]
ops = importlib.import_module("_render_styles_engine.ops")

OUT = HERE / "pipeline-style-variants.jsonl"
PIPELINES = HERE / "pipelines.jsonl"
POINTERS = HERE / "pipeline-pointers.json"
OVERRIDES = HERE / "pipeline-style-overrides.json"
ROUTER = RENDER / "skills" / "render-studio" / "SKILL.md"

#: Operations that measure and so can end a round.
CHECK_OPS = frozenset(n for n in ops.OPS if n.startswith("measure.")) | {
    "media.verify", "blender.check", "model.preview", "image.palette_lock", "video.face_match", "audio.line_check",
    "sound.measure", "music.beats", "robot.check"}
#: Stages whose output is a made thing, so a change there names the operation that makes it.
MAKING = ("boards", "look-dev", "lighting", "mix")
#: Styles whose faces are drawn, not photographed: a photo face model (``video.face_match``) does not judge them.
DRAWN = frozenset({
    "toon-and-cel", "anime", "hand-drawn-sketch-and-doodle", "2d-cut-out-and-rigged-puppet", "flat-vector",
    "pixel-art", "comic-book-and-ben-day", "ukiyo-e-and-japanese-woodblock", "mid-century-modern-cartoon",
    "paper-collage-clay-and-stop-motion", "crayon-and-oil-pastel", "stencil-and-spray-paint",
    "pen-and-ink-and-engraving", "painted-watercolour-and-matte", "stylized-3d", "motion-graphics"})
TEXT_CLAIM = re.compile(r"`?measure\.text_match`?(?! does not)[^.;\n]{0,30}\b(reads?|for (the |exact )?(text|words?|"
                        r"labels?|title|headline))\b")
STEPPED = re.compile(r"\btwos\b|\bthrees\b|on 2s|stepped|limited|\bboil|\bheld\b|\bholds?\b|1[0-5] fps|8 to 1[25]|"
                     r"12 drawings|frame by frame|per captured frame", re.I)

STAGE_KEYS = [
    ("mix", r"\bLUFS\b|\bmix\b|\bmixing\b|loudness|\bstems?\b"),
    ("voice", r"\bvoice|\bdialogue|\bnarrat|\bspeech|\blip[- ]?sync|\bvo\b"),
    ("theme-tempo", r"\bbpm\b|tempo|\bbeat"),
    ("score-sfx", r"\bmusic|sound|sfx|foley|synth\b|ambience"),
    ("edit", r"\bcuts?\b|dissolve|transition|wipe|\bedit\b|pacing|shot length"),
    ("lighting", r"\blight|hdri|rim\b|shadow|exposure|key\b|sun\b|emission|glow|bloom"),
    ("previs", r"\bcamera|lens\b|focal|orthographic|dolly|framing|aspect|anamorphic|letterbox|f-stop|depth of field"),
    ("animation", r"\bmotion|animat|frames? per|\bfps\b|on twos|on ones|\bholds?\b|\bease|timing|stagger|loop|squash|"
                  r"boil|keyframe"),
    ("assets-matte", r"\bmodel|mesh|rig\b|puppet|geometry|bevel|topolog|asset|sprite|tile|cut-out|layer|matte|scan|"
                     r"splat|voxel|polygon"),
    ("grade-deliver", r"\bgrade|grain|lut\b|export|deliver|encode|codec|bit depth|print|halftone screen|dither|posteri|"
                      r"scanline|compression"),
    ("look-dev", r"palette|colou?r|texture|material|shad(er|ing)|line|stroke|ink|paper|\btype(face)?\b|\bfont|grid|"
                 r"layout|brush|outline|hatch|pigment|wash"),
]


#: Where each studio (film) stage's work sits in each production kind's own stages (ids from ``pipelines.jsonl``).
#: None: the kind has no stage that takes it; the work is listed under ``unplaced`` instead of being forced in.
FILM = ("brief", "premise", "bible", "script", "theme-tempo", "shot-cards", "look-dev", "boards", "animatic", "previs",
        "assets-matte", "lighting", "anchors", "voice", "animation", "shots", "edit", "score-sfx", "mix",
        "grade-deliver")


def _kind(*ids: str | None) -> dict[str, str | None]:
    assert len(ids) == len(FILM)
    return dict(zip(FILM, ids))


REKEY = {
    # in FILM order: brief, premise, bible, script, theme-tempo, shot-cards, look-dev, boards, animatic, previs,
    # assets-matte, lighting, anchors, voice, animation, shots, edit, score-sfx, mix, grade-deliver
    "animated-3d-film": _kind("brief", "brief", "bible", "script", "sound", "storyboard", "design", "storyboard", "animatic", "layout", "assets", "lighting", "compositing", "sound", "animation", "compositing", "edit", "sound", "sound", "grade-deliver"),
    "hand-drawn-2d": _kind("brief", "brief", "design", "script", "sound", "storyboard", "design", "storyboard", "animatic", "layout-bg", "layout-bg", "ink-paint", "compositing", "sound", "key-animation", "compositing", "edit", "sound", "sound", "grade-deliver"),
    "anime-studio": _kind("brief", "brief", "design", "script", "sound", "e-konte", "design", "layout", "e-konte", "layout", "backgrounds", "shiage", "satsuei", "sound", "genga", "satsuei", "edit", "sound", "sound", "grade-deliver"),
    "cut-out-2d": _kind("brief", "brief", "design", "script", "sound", "storyboard", "design", "storyboard", "animatic", "animatic", "rig", "design", "compositing", "sound", "animation", "compositing", "edit", "sound", "sound", "grade-deliver"),
    "stop-motion": _kind("brief", "brief", "design", "script", "sound", "storyboard", "design", "storyboard", "animatic", "shoot", "fabrication", "shoot", "shoot", "sound", "shoot", "shoot", "edit", "sound", "sound", "grade-deliver"),
    "motion-graphics": _kind("brief", "brief", "style-frames", "copy", "sound", "storyboard", "style-frames", "storyboard", "animatic", "animation", "style-frames", "style-frames", "style-frames", "sound", "animation", "animation", "animation", "sound", "sound", "deliver"),
    "product-viz": _kind("intake", "intake", "intake", "intake", "sound", "intake", "lookdev", "intake", "animation", "animation", "intake", "lighting", "render", "sound", "animation", "render", "edit", "sound", "sound", "grade-deliver"),
    "game-art": _kind("spec", "spec", "spec", "spec", None, "spec", "concept", "concept", "concept", "concept", "sprites", "sprites", "concept", None, "animation", "sprites", "pack", None, None, "pack"),
    "live-action-film": _kind("prep", "prep", "prep", "prep", "mix", "prep", "workflow", "prep", "prep", "prep", "prep", "shoot", "dailies", "shoot", "shoot", "shoot", "edit", "mix", "mix", "grade-deliver"),
    "vfx-shot": _kind("breakdown", "breakdown", "breakdown", "breakdown", None, "breakdown", "comp", "previs", "previs", "matchmove", "assets-anim", "lighting", "comp", None, "assets-anim", "comp", "turnover", None, None, "delivery"),
    "print-editorial": _kind("brief", "brief", "brief", "brief", None, "brief", "layout", "layout", "layout", "layout", "images", "images", "proof", None, "layout", "images", "layout", None, None, "prepress"),
    "commercial": _kind("brief", "brief", "brief", "script", "sound", "script", "ppm", "script", "script", "ppm", "production", "production", "production", "sound", "production", "production", "edit", "sound", "sound", "grade-deliver"),
    "game-cinematics": _kind("plan", "plan", "plan", "plan", "mix", "plan", "render", "previs", "previs", "previs", "plan", "light-masters", "render", "voice", "performance", "render", "edit", "mix", "mix", "grade-deliver"),
}


#: A style whose work in one studio stage sits elsewhere than its kind's usual place (roto is prep in a VFX shot).
STYLE_REKEY = {"footage-with-vfx": {"assets-matte": "prep"}}


def rekey(row: dict, kind: dict) -> dict:
    """The film-stage row re-keyed to ``kind``'s own stages: each kind stage gathers the film stages that map to it."""
    table = {**REKEY[kind["kind"]], **STYLE_REKEY.get(row["style"], {})}
    film = {s["stage"]: s for s in row["stages"]}
    stages, unplaced = [], []
    for name in FILM:
        if film[name]["status"] == "changed" and table[name] is None:
            unplaced.append({"film_stage": name, "made": film[name]["made"][:1] or film[name]["fails"][:1],
                             "from": film[name]["from"],
                             "why": f"the {kind['name'].lower()} pipeline has no stage that takes it"})
    for ks in kind["stages"]:
        parts = [film[f] for f in FILM if table[f] == ks["id"] and film[f]["status"] == "changed"]
        if not parts:
            stages.append({"stage": ks["id"], "status": "base", "world": f"{ks['outputs']}, as the base pipeline"})
            continue
        merged = {"made": [], "ops": [], "settings": [], "check": [], "fails": [], "from": []}
        for part in parts:
            for key in merged:
                merged[key] += [v for v in part[key] if v not in merged[key]]
        gate = next((p["gate"] for p in parts if p["gate"]["from"] != "ours"), parts[0]["gate"])
        out = {"stage": ks["id"], "status": "changed", "film_stages": [p["stage"] for p in parts], **merged,
               "gate": gate, "world": f"{ks['outputs']}, made in this style's values; `{gate['op']}` passed"}
        defaults = [p["ops_default"] for p in parts if "ops_default" in p]
        if defaults:
            out["ops_default"] = defaults[0]
        stages.append(out)
    placed = {f for s in stages for f in s.get("film_stages", [])}
    assert placed | {u["film_stage"] for u in unplaced} == {s["stage"] for s in row["stages"] if s["status"] == "changed"}
    return {"style": row["style"], "pipeline": kind["kind"], "lead_skill": kind["lead_skill"], "stages": stages,
            "unplaced": unplaced}



def router_stages(path: Path = ROUTER) -> dict[str, str]:
    """The router's stage ids in order, each with what it writes."""
    rows = re.findall(r"^\| \d+ \| `([a-z-]+)(?:-<shot>|-r<n>)?` \| (.+?) \| `render-studio-[a-z-]+` \|",
                      path.read_text(encoding="utf-8"), re.M)
    return {stage: writes.replace("`", "") for stage, writes in rows}


def stage_of(text: str) -> str | None:
    low = text.lower()
    return next((stage for stage, rx in STAGE_KEYS if re.search(rx, low)), None)


def ops_in(text: str) -> list[str]:
    return [o for o in re.findall(r"`([a-z0-9_]+\.[a-z0-9_]+)`", text) if o in ops.OPS]


def settings_in(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?\s?(?:%|px|fps|ms|s\b|bpm|LUFS|dB|mm|em|frames|°|:1|x\b)", text)


def section(page: str, head: str, level: str = "## ") -> str:
    m = re.search(rf"^{level}{re.escape(head)}\s*\n(.*?)(?=^#{{2,3}} |\Z)", page, re.S | re.M)
    return m.group(1).strip() if m else ""


def screen(op: str, text: str, style: str) -> str | None:
    """Why ``op`` does not judge ``text`` in ``style``, from its boundary; None when it fits."""
    if op == "measure.motion" and not re.search(r"pose|curve|joint|\bfeet\b|\bfoot\b", text, re.I):
        return "measure.motion reads pose and curve files, not rendered frames"
    if op == "video.face_match" and style in DRAWN:
        return "video.face_match reads photographed faces; this style's faces are drawn"
    if op == "measure.text_match" and (TEXT_CLAIM.search(text) or "reads no letters" in text):
        return "measure.text_match reads no letters"
    return None


def default_gate(stage: str, style: str, page: str, made: list[str]) -> tuple[str, str]:
    """The measured check a stage takes when neither the lesson nor the page names one (marked ``ours``)."""
    motion = section(page, "Motion") + " " + section(page, "Define the look first")
    if stage == "animation":
        if STEPPED.search(motion):
            return ("measure.visual", "consecutive frames inside a hold compare the same (expect same) and change at "
                                      "each hold's end, at the cadence under Motion")
        return ("measure.motion", "the exported camera or pose curve file (render.motion.v1) passes its jerk and "
                                  "limit blockers")
    if stage == "mix":
        lufs = next((m for line in made for m in re.findall(r"-\d+(?:\.\d+)? LUFS", line)), None)
        return ("sound.measure", f"true peak at or below -1 dBTP and no clipped samples; integrated loudness at "
                                 f"{lufs or 'the delivery target'}")
    fixed = {
        "theme-tempo": ("music.beats", "tempo_bpm_median inside the range under Sound"),
        "score-sfx": ("sound.measure", "no clipped samples and true peak at or below -1 dBTP"),
        "voice": ("audio.line_check", "each take is heard back as its script line"),
        "boards": ("measure.text_match", "each board or layout frame scores above its negatives against its written description"),
        "previs": ("media.verify", "the camera or layout test decodes at the declared width, height and fps"),
        "shots": ("measure.visual", "the made frame against its approved anchor or proof frame within tolerance"),
        "edit": ("measure.cuts", "hard cuts land on the planned cut times"),
        "anchors": ("measure.grade", "readings inside the page's ranges (Grade and finish)"),
    }
    if stage in fixed:
        return fixed[stage]
    if stage == "assets-matte":
        if "### Cycles route" in page or "### EEVEE route" in page:
            return ("blender.check", "closed meshes, applied scale and no missing textures")
        return ("measure.visual", "each asset against its approved sheet within tolerance")
    measure = section(page, "Grade and finish", "### ")
    line = next((ln for ln in re.findall(r"^- \*\*Measure:\*\* (.+)$", measure, re.M)), "")
    return ("measure.grade", line or "readings inside the page's ranges")


def build_row(slug: str, lessons: dict, choices: dict, overrides: dict, stages: dict[str, str]) -> dict:
    page = (RENDER / "docs" / "styles" / f"{slug}.md").read_text(encoding="utf-8")
    les = lessons[slug]
    st = {s: {"made": [], "ops": [], "settings": [], "check": [], "fails": [], "from": []} for s in stages}
    # each candidate check: (text, origin) per stage, in reading order
    gates: dict[str, list] = {s: [] for s in stages}

    def add(stage, field, text, origin):
        stage = overrides.get(f"{slug}|{origin.get('lesson') or text[:40]}", stage)
        if not stage or stage == "drop":
            return
        row = st[stage]
        text = text.strip()
        if text and text not in row[field]:
            row[field].append(text)
        if field == "check":
            gates[stage].append((text, origin))
        for o in (ops_in(text) if field != "fails" else []):
            if o not in row["ops"] and not (o in CHECK_OPS and screen(o, text, slug)):
                row["ops"].append(o)
        for v in settings_in(text):
            if v not in row["settings"]:
                row["settings"].append(v)
        if origin not in row["from"]:
            row["from"].append(origin)

    # A lesson item is either a string with ``<kind>_from`` beside the list, or an object ``{text, from}``.
    def item_text(kind, i):
        item = les[kind][i]
        return item["text"] if isinstance(item, dict) else item

    def lesson_origin(kind, i):
        item = les[kind][i]
        src = item.get("from") if isinstance(item, dict) else les[f"{kind}_from"][i]
        return {"lesson": f"{kind}[{i}]", "text": item_text(kind, i),
                "source": les["sources"][src]["url"] if isinstance(src, int) else "ours"}

    for kind, field in (("steps", "made"), ("pitfalls", "fails"), ("checks", "check")):
        for i in range(len(les[kind])):
            text = item_text(kind, i)
            add(stage_of(text) or ("grade-deliver" if kind == "checks" else "look-dev"), field, text,
                lesson_origin(kind, i))
    for line in re.findall(r"^- (.+)$", section(page, "Define the look first"), re.M):
        label = line.split(":", 1)[0].lower()
        add({"motion": "animation", "camera": "previs", "lens": "previs", "light": "lighting"}.get(label, "look-dev"),
            "made", line, {"page": "Define the look first"})
    for line in re.findall(r"^- (.+)$", section(page, "Grade and finish", "### "), re.M):
        add("grade-deliver", "made", line.replace("**", ""), {"page": "Grade and finish"})
    for line in re.findall(r"^- (.+)$", section(page, "Sound", "### "), re.M):
        line = line.replace("**", "")
        add("theme-tempo" if line.startswith("Tempo") else "mix" if line.startswith("Mix") else "score-sfx", "made",
            line, {"page": "Sound"})
    for sent in re.split(r"(?<=\.)\s+", section(page, "Motion")):
        if sent:
            add("edit" if re.search(r"\bcut|dissolve|transition|wipe", sent, re.I) else "animation", "made", sent,
                {"page": "Motion"})
    body, _, failures = section(page, "Checks").partition("Common failures:")
    for line in re.findall(r"^- (.+)$", body, re.M):
        add(stage_of(line) or "grade-deliver", "check", line, {"page": "Checks"})
    for line in re.findall(r"^- (.+)$", failures, re.M):
        add(stage_of(line) or "look-dev", "fails", line, {"page": "Checks"})
    for head in re.findall(r"^### (.+)$", page, re.M):
        if head in ("Sound", "Operations and skills used today", "Grade and finish", "First render", "Worked source"):
            continue
        first = re.split(r"(?<=\.)\s+", section(page, head, "### ").replace("\n", " "))[0][:300]
        add("shots", "made", f"{head}: {first}", {"page": f"Build it / {head}"})
    first_op = re.search(r'"op":\s*"([a-z0-9_.]+)"', section(page, "First render", "### "))
    first_op = first_op.group(1) if first_op else None
    if first_op:
        add("anchors", "made", f"First and last frames from the First render world on `{first_op}`, judged before the "
                               "whole piece is made.", {"page": "First render"})

    out = []
    for stage, writes in stages.items():
        row = st[stage]
        if not row["from"]:
            out.append({"stage": stage, "status": "base", "world": f"{writes}, as the base pipeline"})
            continue
        gate = None
        for text, origin in gates[stage]:
            op = next((o for o in ops_in(text) if o in CHECK_OPS and not screen(o, text, slug)), None)
            if op:
                gate = {"op": op, "passes": text, "from": origin}
                break
        if gate is None:
            op, passes = default_gate(stage, slug, page, row["made"])
            gate = {"op": op, "passes": passes, "from": "ours"}
        if choices:
            gate["not_for"] = choices[gate["op"]]["not_for"]
        if stage in MAKING and not any(o not in CHECK_OPS for o in row["ops"]):
            maker = "mix.build" if stage == "mix" else (
                "blender.render" if stage == "lighting" and "### Cycles route" in page else first_op)
            if maker:
                row["ops"].insert(0, maker)
                row["ops_default"] = maker
        world = f"{writes}, made in this style's values; `{gate['op']}` passed"
        out.append({"stage": stage, "status": "changed", **row, "gate": gate, "world": world})
    return {"style": slug, "base": "render-studio", "stages": out}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lessons", type=Path, default=HERE / "grid-lessons-styles.jsonl")
    ap.add_argument("--choices", type=Path, default=HERE / "choices.jsonl")
    ap.add_argument("--pipelines", type=Path, default=PIPELINES)
    ap.add_argument("--pointers", type=Path, default=POINTERS)
    args = ap.parse_args(argv)
    lessons = {j["entry"][len("style:"):]: j for j in map(json.loads, args.lessons.read_text().splitlines())}
    choices = {j["op"]: j for j in map(json.loads, args.choices.read_text().splitlines())}
    overrides = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    stages = router_stages()
    grid = json.loads((HERE / "grid.json").read_text(encoding="utf-8"))
    kinds = {j["kind"]: j for j in map(json.loads, args.pipelines.read_text().splitlines())}
    follows = json.loads(args.pointers.read_text())["styles"]
    rows = [rekey(build_row(c["slug"], lessons, choices, overrides, stages), kinds[follows[c["slug"]]["pipeline"]])
            for c in grid["columns"]]
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(rows)} styles written to {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
