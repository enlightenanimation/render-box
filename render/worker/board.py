"""``board.from_previs``: a storyboard panel sheet and a previs animatic from previs shots, measured.

A model writes the panels (``studio.panels.v1``); each panel names an exact previs camera, so its picture is the
previs frame and its composition is measured from the numbers the previs dumped, never voted::

    {"schema": "studio.panels.v1", "fps": 24,
     "panels": [{"id": "p01", "camera_ref": {"shot": "S01", "frame": 12}, "duration_frames": 48,
                 "action": "Mara turns to the window",
                 "dialogue": [{"id": "l001", "speaker": "mara", "text": "It's late.", "audio": "l001.wav",
                               "start": 6}],
                 "cues": [{"id": "c1", "text": "rain swells", "start": 0, "end": 48}]}]}

The panel list is in story order and its ids are the keys the typed merge (``worldtypes``, type ``panels``) works on,
so two sessions editing different panels, or different fields of one panel, always merge. A dialogue line with
``audio`` (one of the call's inputs, a WAV) lasts its sound unless it names ``end``; without audio it is a timed
script line. ``start`` and ``end`` are frames from the panel's own start.

Inputs: ``panels``, ``scene`` (the previs scene, ``render.previs_scene.v1``), ``previs`` (``previs.render``'s
``out/dump.json``) and ``frames``, the previs frames the panels show (``previs.render``'s ``frames/<shot>_<frame>.png``,
matched by file name; render a panel's frame with ``previs.render``'s ``frames`` or ``render: all``).

Writes, under ``out/``: ``board.png`` (the sheet), ``board.svg`` (the same page as SVG, its pictures referenced as
``panels/<id>.png``; ``svg.render`` makes a PDF of it), ``panels/<id>.png`` (each panel's frame), ``script.json``
(the timed dialogue and cue texts), ``animatic.timeline.json`` (``studio.timeline.v1``: a ``camera`` lane of the
panels, a ``voice`` lane for each speaker's recorded lines, a ``cue`` lane for each speaker's script lines and one
for the cues; paths under ``root``, default ``board``, where the caller saves ``out/``) and ``metrics.json``.

Checks: B00 every panel resolves to a dumped previs frame with its picture; B01 coverage (every previs shot has a
panel); B02 the 180-degree line, B03 screen direction and B04 eyelines across consecutive panels of one scene
(``previs.continuity``); B05 headroom and B06 the rule of thirds (warnings); B07 the subject readable on a 160 px
thumbnail (warning); B08 the animatic timeline passes ``perf.check`` (the checks ``world_perf_check`` runs on a
world); B09 every line and cue fits its panel.

Standard library and Pillow (``python.gfx``).
"""
from __future__ import annotations

import hashlib
import importlib
import json
import math
import shutil
import sys
import types
import wave
from pathlib import Path
from typing import Any, Mapping, Sequence

try:
    from . import previs as pv
except ImportError:   # loaded by path from tool_run.py (``-I``)
    import importlib.util
    _spec = importlib.util.spec_from_file_location("render_previs", Path(__file__).resolve().parent / "previs.py")
    pv = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = pv
    _spec.loader.exec_module(pv)

PANELS_SCHEMA = "studio.panels.v1"
OP = "board.from_previs"
TOOL = "render-box board v1"
MAX_PANELS = 48
MAX_LINES = 200
COLUMNS = 4
#: A thumbnail's width for the readability check, and the least pixels a subject's body and head may take on it.
THUMB_W, READ_BODY_PX, READ_HEAD_PX = 160, 12.0, 3.0


class BoardFailure(Exception):
    """A call that cannot run: its message starts with the error code."""


def _perf():
    """``render/perf.py`` (the timeline checks of ``world_perf_check``), imported as part of a package so its own
    relative import of ``worldtypes`` resolves, whether this module is the package's or loaded by path."""
    try:
        from .. import perf  # noqa: PLC0415
        return perf
    except ImportError:
        name = "render_box_engine"
        if name not in sys.modules:
            package = types.ModuleType(name)
            package.__path__ = [str(Path(__file__).resolve().parent.parent)]
            sys.modules[name] = package
        return importlib.import_module(f"{name}.perf")


def _need(ok: bool, message: str) -> None:
    if not ok:
        raise BoardFailure(f"PANELS_INVALID {message}")


def _frame(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def validate_panels(doc: Any, fps: int) -> dict[str, Any]:
    """The panels with defaults, or ``BoardFailure`` naming the field."""
    _need(isinstance(doc, dict) and doc.get("schema") == PANELS_SCHEMA, f"schema is {PANELS_SCHEMA}")
    out = {"schema": PANELS_SCHEMA, "fps": doc.get("fps", fps), "panels": []}
    _need(_frame(out["fps"]) and 1 <= out["fps"] <= 120, "fps is 1 to 120")
    rows = doc.get("panels")
    _need(isinstance(rows, list) and 1 <= len(rows) <= MAX_PANELS, f"panels lists 1 to {MAX_PANELS} panels")
    lines = 0
    for i, row in enumerate(rows):
        where = f"panels[{i}]"
        _need(isinstance(row, dict) and isinstance(row.get("id"), str) and pv.ID_RE.fullmatch(row["id"]) is not None,
              f"{where}.id is an id of [A-Za-z0-9_-]")
        ref = row.get("camera_ref")
        _need(isinstance(ref, dict) and isinstance(ref.get("shot"), str) and _frame(ref.get("frame")),
              f"{where}.camera_ref is {{shot, frame}}")
        _need(_frame(row.get("duration_frames")) and row["duration_frames"] >= 1, f"{where}.duration_frames is 1 or more")
        _need(isinstance(row.get("action", ""), str) and len(row.get("action", "")) <= 500, f"{where}.action is text")
        dialogue, cues = [], []
        for k, line in enumerate(row.get("dialogue") or []):
            _need(isinstance(line, dict) and isinstance(line.get("id"), str) and pv.ID_RE.fullmatch(line["id"])
                  and isinstance(line.get("speaker"), str) and pv.ID_RE.fullmatch(line["speaker"])
                  and isinstance(line.get("text"), str) and 0 < len(line["text"]) <= 1000,
                  f"{where}.dialogue[{k}] is {{id, speaker, text, audio?, start?, end?}}")
            _need(line.get("audio") is None or (isinstance(line["audio"], str) and line["audio"].lower().endswith(".wav")),
                  f"{where}.dialogue[{k}].audio is a .wav input")
            _need(all(line.get(key) is None or _frame(line[key]) for key in ("start", "end")),
                  f"{where}.dialogue[{k}] start and end are frames")
            dialogue.append({"id": line["id"], "speaker": line["speaker"], "text": line["text"],
                             "audio": line.get("audio"), "start": line.get("start", 0), "end": line.get("end")})
        for k, cue in enumerate(row.get("cues") or []):
            _need(isinstance(cue, dict) and isinstance(cue.get("id"), str) and pv.ID_RE.fullmatch(cue["id"])
                  and (cue.get("text") is None or (isinstance(cue["text"], str) and len(cue["text"]) <= 500))
                  and all(cue.get(key) is None or _frame(cue[key]) for key in ("start", "end")),
                  f"{where}.cues[{k}] is {{id, text?, src?, start?, end?}}")
            cues.append({"id": cue["id"], "text": cue.get("text"), "src": cue.get("src"),
                         "start": cue.get("start", 0), "end": cue.get("end")})
        lines += len(dialogue) + len(cues)
        out["panels"].append({"id": row["id"], "camera_ref": {"shot": ref["shot"], "frame": ref["frame"]},
                              "duration_frames": row["duration_frames"], "action": row.get("action", ""),
                              "dialogue": dialogue, "cues": cues})
    ids = [p["id"] for p in out["panels"]]
    _need(len(ids) == len(set(ids)), "panels name each id once")
    every = [x["id"] for p in out["panels"] for x in (*p["dialogue"], *p["cues"])]
    _need(len(every) == len(set(every)), "dialogue and cue ids are each used once")
    _need(lines <= MAX_LINES, f"panels carry at most {MAX_LINES} lines and cues")
    return out


def wav_frames(path: str, fps: int) -> int | None:
    try:
        with wave.open(path, "rb") as w:
            return round(w.getnframes() / w.getframerate() * fps)
    except (OSError, wave.Error, EOFError, ZeroDivisionError):
        return None


# -- the animatic ---------------------------------------------------------------------------------------------------

def timeline(panels: Mapping[str, Any], root: str, wav_length: Mapping[str, int | None]) -> tuple[dict, dict, list]:
    """``(timeline, script, fit_failures)``: panels laid end to end on one clock, lines and cues placed in them."""
    lanes: dict[str, dict[str, Any]] = {"board": {"id": "board", "kind": "camera", "clips": []}}
    script: dict[str, Any] = {"schema": "studio.board_script.v1", "fps": panels["fps"], "lines": [], "cues": []}
    fit = []
    start = 0
    for p in panels["panels"]:
        end = start + p["duration_frames"]
        lanes["board"]["clips"].append({"id": p["id"], "start": start, "end": end, "src": f"{root}/panels/{p['id']}.png"})
        for line in p["dialogue"]:
            length = wav_length.get(line["audio"]) if line["audio"] else None
            stop = line["end"] if line["end"] is not None else (line["start"] + length if length else p["duration_frames"])
            if not line["start"] < stop <= p["duration_frames"]:
                fit.append({"panel": p["id"], "line": line["id"], "start": line["start"], "end": stop,
                            "duration_frames": p["duration_frames"]})
                stop = max(line["start"] + 1, min(stop, p["duration_frames"]))
            clip = {"id": line["id"], "start": start + line["start"], "end": start + stop}
            if line["audio"]:
                lane = lanes.setdefault(f"{line['speaker']}.voice", {"id": f"{line['speaker']}.voice", "kind": "voice",
                                                                      "character": line["speaker"], "clips": []})
                clip["src"] = line["audio"]
            else:
                lane = lanes.setdefault(f"{line['speaker']}.dialogue", {"id": f"{line['speaker']}.dialogue",
                                                                         "kind": "cue", "character": line["speaker"],
                                                                         "clips": []})
                clip["src"] = f"{root}/script.json"
            lane["clips"].append(clip)
            script["lines"].append({"id": line["id"], "panel": p["id"], "speaker": line["speaker"], "text": line["text"],
                                    "start": clip["start"], "end": clip["end"], "audio": line["audio"]})
        for cue in p["cues"]:
            stop = cue["end"] if cue["end"] is not None else p["duration_frames"]
            if not cue["start"] < stop <= p["duration_frames"]:
                fit.append({"panel": p["id"], "cue": cue["id"], "start": cue["start"], "end": stop,
                            "duration_frames": p["duration_frames"]})
                stop = max(cue["start"] + 1, min(stop, p["duration_frames"]))
            lane = lanes.setdefault("cues", {"id": "cues", "kind": "cue", "clips": []})
            lane["clips"].append({"id": cue["id"], "start": start + cue["start"], "end": start + stop,
                                  "src": cue["src"] or f"{root}/script.json"})
            script["cues"].append({"id": cue["id"], "panel": p["id"], "text": cue["text"], "start": start + cue["start"],
                                   "end": start + stop})
        start = end
    doc = {"kind": "studio.timeline.v1", "fps": panels["fps"], "frames": start,
           "lanes": list(lanes.values()), "source": "board.from_previs"}
    return doc, script, fit


# -- the checks -------------------------------------------------------------------------------------------------------

def board_checks(scene: Mapping[str, Any], dump: Mapping[str, Any], panels: Mapping[str, Any],
                 pictures: Mapping[str, str | None], perf_report: Mapping[str, Any], fit: Sequence[Mapping[str, Any]],
                 thresholds: Mapping[str, Any] | None = None):
    """``(checks, quality, thresholds, extra, events)``. ``pictures`` maps each panel id to its frame's input name, or
    None when no such picture was given."""
    th = {**pv.THRESHOLDS, "read_body_px": READ_BODY_PX, "read_head_px": READ_HEAD_PX, **(thresholds or {})}
    w, h = dump["resolution"]
    aspect = w / h
    out = pv.Checks(panels["fps"])
    shots = {s["id"]: s for s in scene["shots"]}
    frames = {s["id"]: {r["f"]: r for r in s.get("frames") or []} for s in dump.get("shots") or []}
    resolved, bad = [], []
    for p in panels["panels"]:
        ref = p["camera_ref"]
        frame = frames.get(ref["shot"], {}).get(ref["frame"])
        if ref["shot"] not in shots or frame is None:
            bad.append({"panel": p["id"], "camera_ref": ref, "problem": "no such previs shot frame"})
        elif not pictures.get(p["id"]):
            bad.append({"panel": p["id"], "camera_ref": ref,
                        "problem": f"no picture: render {ref['shot']}_{ref['frame']:04d}.png with previs.render's frames"})
        else:
            resolved.append((p, shots[ref["shot"]], frame))
    out.add("B00_panels_resolve", "blocker", not bad, len(bad), 0, [{"t0": 0, "t1": 0, **b} for b in bad])
    covered = {p["camera_ref"]["shot"] for p in panels["panels"]}
    uncovered = sorted(set(shots) - covered)
    out.add("B01_coverage", "blocker", not uncovered, len(uncovered), 0,
            [{"t0": round(shots[s]["frame_in"] / scene["fps"], 3), "t1": round(shots[s]["frame_out"] / scene["fps"], 3),
              "cue": s} for s in uncovered])
    pairs = [(sa, fa, sb, fb) for (_, sa, fa), (_, sb, fb) in zip(resolved, resolved[1:])]
    names = [p["id"] for p, _, _ in resolved]
    axis, eye, direction, counts = pv.continuity(pairs, scene["scenes"], aspect, th["axis_on_m"],
                                                 th["screen_speed_min_px"], panels["fps"])

    def at(fails):
        return [{"t0": 0, "t1": 0, "panels": [names[i], names[i + 1]], **f} for i, (sa, _fa, sb, _fb) in enumerate(pairs)
                for f in fails if f["a"] == sa["id"] and f["b"] == sb["id"]]
    for cid, fails, n, why in (("B02_axis_180", axis, counts["axis"], "no consecutive panels share a scene's line"),
                               ("B03_screen_direction", direction, counts["direction"],
                                "no subject moves across consecutive panels of one scene"),
                               ("B04_eyeline", eye, counts["eyeline"], "no consecutive panels hold matching looks")):
        out.add(cid, "blocker", None if not n else not fails, len(fails) if n else None, "same side" if cid != "B04_eyeline"
                else "a look and its reverse run opposite ways", at(fails)[:20], reason=None if n else why)
    head_bad, thirds_off, unread, thirds_n, head_n, read_n = [], [], [], 0, 0, 0
    for p, shot, frame in resolved:
        subject = (frame.get("subjects") or {}).get(shot["subjects"][0]) if shot["subjects"] else None
        if not subject:
            continue
        band = th["headroom"].get(shot["size"])
        if band and subject.get("head_box"):
            head_n += 1
            if not band[0] <= subject["head_box"][1] <= band[1]:
                head_bad.append({"t0": 0, "t1": 0, "panel": p["id"], "headroom": round(subject["head_box"][1], 4),
                                 "band": band})
        if subject.get("eye"):
            thirds_n += 1
            ex, ey = subject["eye"]
            dx = 0.0 if shot["centered"] else min(abs(ex - 1 / 3), abs(ex - 2 / 3))
            dy = abs(ey - 1 / 3) if shot["size"] in ("MCU", "CU") else 0.0
            if max(dx, dy) > th["thirds_tolerance"]:
                thirds_off.append({"t0": 0, "t1": 0, "panel": p["id"], "eye": subject["eye"], "off": round(max(dx, dy), 4)})
        if subject.get("body_box") and subject.get("head_box"):
            read_n += 1
            scale = THUMB_W / aspect
            body = (subject["body_box"][3] - subject["body_box"][1]) * scale
            head = (subject["head_box"][3] - subject["head_box"][1]) * scale
            if body < th["read_body_px"] or head < th["read_head_px"]:
                unread.append({"t0": 0, "t1": 0, "panel": p["id"], "body_px": round(body, 1), "head_px": round(head, 1)})
    out.add("B05_headroom", "warning", None if not head_n else not head_bad, len(head_bad) if head_n else None,
            "the size's band", head_bad[:20], reason=None if head_n else "no panel's subject has a head box")
    out.add("B06_thirds", "warning", None if not thirds_n else not thirds_off, len(thirds_off) if thirds_n else None,
            th["thirds_tolerance"], thirds_off[:20], reason=None if thirds_n else "no panel's subject has eyes dumped")
    out.add("B07_readable_160px", "warning", None if not read_n else not unread, len(unread) if read_n else None,
            {"body_px": th["read_body_px"], "head_px": th["read_head_px"]}, unread[:20],
            reason=None if read_n else "no panel's subject has boxes dumped")
    failures = list(perf_report.get("failures") or [])
    out.add("B08_timeline", "blocker", bool(perf_report.get("pass")), len(failures), 0,
            [{"t0": 0, "t1": 0, **f} for f in failures[:20]], quality=perf_report.get("score"))
    out.add("B09_lines_fit", "blocker", not fit, len(fit), 0, [{"t0": 0, "t1": 0, **f} for f in fit[:20]])
    extra = {"board": {"panels": len(panels["panels"]), "resolved": len(resolved), "shots": len(shots),
                       "timeline_frames": sum(p["duration_frames"] for p in panels["panels"])},
             "perf_check": {k: perf_report.get(k) for k in ("score", "pass", "lanes")}}
    return out.rows, out.quality, th, extra, out.events


# -- the sheet ---------------------------------------------------------------------------------------------------------

def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _wrap(text: str, width: int) -> list[str]:
    words, lines, line = text.split(), [], ""
    for word in words:
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + ([line] if line else [])


def captions(p: Mapping[str, Any], shot: Mapping[str, Any] | None, frame: Mapping[str, Any] | None, fps: int) -> list[str]:
    head = f"{p['id']}  {p['camera_ref']['shot']} f{p['camera_ref']['frame']}  {p['duration_frames'] / fps:.1f} s"
    if shot and frame:
        head += f"  {shot['size']}  {frame['focal_mm']:.0f} mm"
    rows = [head, *_wrap(p["action"], 44)]
    for line in p["dialogue"]:
        rows += _wrap(f"{line['speaker'].upper()}: {line['text']}", 44)
    for cue in p["cues"]:
        if cue["text"]:
            rows += _wrap(f"[{cue['text']}]", 44)
    return rows[:8]


def sheet(panels, scene, dump, pictures: Mapping[str, str | None], out: Path, font_path: str | None, thumb: int) -> None:
    """``board.png`` and ``board.svg``: a grid of COLUMNS panels, each its frame and up to eight caption lines."""
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415 - the gfx interpreter's Pillow
    w, h = dump["resolution"]
    th = round(thumb * h / w)
    line_h, pad = 16, 12
    cell_w, cell_h = thumb + 2 * pad, th + 8 * line_h + 2 * pad
    rows = math.ceil(len(panels["panels"]) / COLUMNS)
    page = Image.new("RGB", (COLUMNS * cell_w, rows * cell_h), "white")
    draw = ImageDraw.Draw(page)
    try:
        font = ImageFont.truetype(font_path, 12) if font_path else ImageFont.load_default()
    except OSError:
        font = ImageFont.load_default()
    shots = {s["id"]: s for s in scene["shots"]}
    frames = {s["id"]: {r["f"]: r for r in s.get("frames") or []} for s in dump.get("shots") or []}
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{COLUMNS * cell_w}" height="{rows * cell_h}" viewBox="0 0 {COLUMNS * cell_w} {rows * cell_h}">',
           f'<rect x="0" y="0" width="{COLUMNS * cell_w}" height="{rows * cell_h}" fill="#ffffff"/>']
    for i, p in enumerate(panels["panels"]):
        x, y = (i % COLUMNS) * cell_w + pad, (i // COLUMNS) * cell_h + pad
        picture = pictures.get(p["id"])
        if picture:
            with Image.open(picture) as image:
                page.paste(image.convert("RGB").resize((thumb, th)), (x, y))
            svg.append(f'<image x="{x}" y="{y}" width="{thumb}" height="{th}" href="panels/{p["id"]}.png"/>')
        else:
            draw.rectangle((x, y, x + thumb, y + th), outline="#999999")
            svg.append(f'<rect x="{x}" y="{y}" width="{thumb}" height="{th}" fill="none" stroke="#999999"/>')
        draw.rectangle((x - 1, y - 1, x + thumb, y + th), outline="#222222")
        ref = p["camera_ref"]
        for k, text in enumerate(captions(p, shots.get(ref["shot"]), frames.get(ref["shot"], {}).get(ref["frame"]),
                                          panels["fps"])):
            draw.text((x, y + th + 6 + k * line_h), text, fill="#111111", font=font)
            svg.append(f'<text x="{x}" y="{y + th + 18 + k * line_h}" font-family="DejaVu Sans, sans-serif" '
                       f'font-size="12" fill="#111111">{_escape(text)}</text>')
    svg.append("</svg>")
    page.save(out / "board.png")
    (out / "board.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")


# -- the op ----------------------------------------------------------------------------------------------------------

def _read_json(name: str, what: str) -> Any:
    try:
        return json.loads(Path(name).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BoardFailure(f"{what} {name} is not readable JSON: {error}") from None


def run(params: Mapping[str, Any], inputs: Sequence[str], font_path: str | None, op_folder: str | None) -> dict[str, Any]:
    """The whole op in the current folder: ``out/`` written, the metrics returned."""
    rr = pv.run_record_module()
    names = set(inputs)
    for key in ("panels", "scene", "previs"):
        if params.get(key) not in names:
            raise BoardFailure(f"PANELS_INVALID params.{key} is one of the call's inputs")
    try:
        scene = pv.validate_scene(_read_json(params["scene"], "SCENE_INVALID"))
    except pv.SceneError as error:
        raise BoardFailure(f"SCENE_INVALID {error}") from None
    dump = _read_json(params["previs"], "PREVIS_INVALID")
    if not isinstance(dump, dict) or dump.get("schema") != pv.DUMP_SCHEMA or dump.get("mode") != "previs":
        raise BoardFailure(f"PREVIS_INVALID params.previs is previs.render's out/dump.json ({pv.DUMP_SCHEMA})")
    panels = validate_panels(_read_json(params["panels"], "PANELS_INVALID"), scene["fps"])
    root = params.get("root") or "board"
    frames = [n for n in params.get("frames") or [] if n in names]
    if len(frames) != len(params.get("frames") or []):
        raise BoardFailure("PANELS_INVALID params.frames lists the call's inputs")
    by_base = {Path(n).name: n for n in frames}
    pictures = {p["id"]: by_base.get(f"{p['camera_ref']['shot']}_{p['camera_ref']['frame']:04d}.png")
                for p in panels["panels"]}
    audio = {line["audio"] for p in panels["panels"] for line in p["dialogue"] if line["audio"]}
    cue_src = {c["src"] for p in panels["panels"] for c in p["cues"] if c["src"]}
    absent = sorted((audio | cue_src) - names)
    if absent:
        raise BoardFailure(f"PANELS_INVALID {absent[0]} is named by a panel and is not one of the call's inputs")
    out = Path("out")
    (out / "panels").mkdir(parents=True, exist_ok=True)
    for pid, picture in pictures.items():
        if picture:
            shutil.copyfile(picture, out / "panels" / f"{pid}.png")
    doc, script, fit = timeline(panels, root, {a: wav_frames(a, panels["fps"]) for a in audio})
    (out / "script.json").write_text(json.dumps(script, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (out / "animatic.timeline.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    sheet(panels, scene, dump, pictures, out, font_path, int(params.get("thumb_px") or 320))

    def local(path: str) -> Path | None:
        if path.startswith(root + "/"):
            return out / path[len(root) + 1:]
        return Path(path) if path in names else None

    def read(path: str) -> bytes | None:
        p = local(path)
        return p.read_bytes() if p is not None and p.is_file() else None

    def sha_of(path: str) -> str | None:
        data = read(path)
        return None if data is None else hashlib.sha256(data).hexdigest()

    def size_of(path: str) -> int | None:
        p = local(path)
        return p.stat().st_size if p is not None and p.is_file() else None

    report = _perf().check(f"{root}/animatic.timeline.json", read, sha_of, size_of)
    checks, quality, th, extra, events = board_checks(scene, dump, panels, pictures, report, fit)
    hashed = {n: hashlib.sha256(Path(n).read_bytes()).hexdigest()
              for n in sorted({params["panels"], params["scene"], params["previs"], *frames, *audio, *cue_src})}
    code = hashlib.sha256()
    for path in (Path(__file__), Path(pv.__file__), Path(rr.__file__)):
        code.update(path.read_bytes())
    metrics = rr.metrics_doc(OP, inputs=hashed, thresholds=th, checks=checks, code_digest=code.hexdigest(),
                             quality=quality, extra=extra)
    problems = rr.metrics_problems(metrics)
    if problems:
        raise BoardFailure(f"CHECKS_BROKEN the report breaks its rules: {problems[0]}")
    text = json.dumps(metrics, sort_keys=True, indent=1) + "\n"
    (out / "metrics.json").write_text(text)
    if op_folder and Path(op_folder).is_dir():
        (Path(op_folder) / "metrics.json").write_text(text)
        rows = [*events, rr.event(0, "board.scored", OP, {"score": metrics["score"], "verdict": metrics["verdict"]})]
        (Path(op_folder) / "events.jsonl").write_text(rr.events_text(rows[: rr.EVENTS_MAX]))
    return metrics
