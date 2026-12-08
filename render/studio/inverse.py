"""The first env set: inverse rendering of SVG and GLSL pictures from our own seeded generators (Render Box expansion
map, part 1 section 7 move 7). Each env shows the model a target picture; the model writes an SVG or a GLSL shader,
the engine renders it (``svg.render``, or ``glsl.render`` with ``still``) and ``measure.visual`` with ``expect match``
scores the render against the target in a fresh call: the reference itself scores 1, a flat frame 0.

- ``svg_program(seed)`` and ``glsl_program(seed)`` are the generators: a fixed ``random.Random(seed)`` draws a
  background and 2 to 8 shapes, so the same seed always writes the same program (``GENERATOR_VERSION``). The gold of an
  env is its generator's program; the target is the gold's render.
- ``program_problems(family, text)`` are the program rules a rollout's program must keep before anything renders: no
  picture, text, link, script, style sheet or filter in an SVG, its frame exactly ``0 0 256 256``; no texture or
  include in a shader. They close the hacks a likeness score cannot see (the target pasted in as a raster, a caption
  of it, a zoomed frame). Each env caps a program at ``CAP_TIMES`` its gold's bytes and elements (``program_cap``), so
  a mosaic of a thousand cells is refused, and scores compactness beside likeness (``RULE``, a quarter of the
  weight): 1 at the gold's size, 0 at the cap, recomputed from the program's bytes by every reader.
- ``build_env`` renders the gold twice (the second render must reproduce the first), scores the gold, a no-op and each
  planted hack, and admits the env only when the gold scores above 0 and the no-op and every hack score 0
  (``harness.admit``). ``build_set`` builds a set and its private manifest: the seeds stay in the manifest, never in
  an env or its world, so a rollout cannot regenerate its gold. Eval seeds are their own range and never train.

It calls no engine itself: ``render(family, program) -> {image, call_id, machine_s}`` and ``measure(candidate,
reference, spec) -> {report, call_id, machine_s}`` are the caller's, the public API in use and fakes in tests.
Standard library only; travels with the kit.
"""
from __future__ import annotations

import random
import re
import xml.etree.ElementTree as ET
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from . import harness
from .canon import digest, sha256_bytes

FAMILIES = ("svg", "glsl")
SIZE = 256
GENERATOR_VERSION = 1
#: The program each family's render op reads, and the name it is written under in a rollout.
OPS = {"svg": "svg.render", "glsl": "glsl.render"}
EXTENSION = {"svg": "svg", "glsl": "frag"}
SVG_MAX_BYTES = 64 * 1024
GLSL_MAX_BYTES = 16 * 1024
SVG_NS = "http://www.w3.org/2000/svg"
SVG_ELEMENTS = frozenset({"svg", "g", "defs", "rect", "circle", "ellipse", "line", "polyline", "polygon", "path",
                          "linearGradient", "radialGradient", "stop"})
GLSL_BANNED = ("iChannel", "texture", "texelFetch", "#include", "#extension", "sampler")
SPLITS = ("train", "eval")
#: The verifier every env of this set declares: likeness, a blocker, so a flat or missing render scores 0.
VERIFIER = {"id": "likeness", "op": "measure.visual", "lanes": ["V05_match"], "weight": 3, "blocker": True,
            "spec": {"expect": "match", "width": SIZE, "height": SIZE}}
#: The size rule: compactness of the program against its env's cap, recomputed from the program's own bytes by every
#: reader (``compactness``), so a mosaic never beats a compact program at equal likeness.
RULE = {"id": "compact", "op": "rule.program_size", "lanes": ["bytes", "elements"], "weight": 1, "blocker": False}
#: A program may be at most this many times its gold's bytes and elements (``program_cap``).
CAP_TIMES = 4
#: The first set: fixed seeds, train and eval apart (part 1 section 5: eval seeds never train).
FIRST_SET = {"name": "inverse-render-v1", "rows": [
    *({"family": "svg", "seed": s, "split": "train"} for s in range(1001, 1017)),
    *({"family": "svg", "seed": s, "split": "eval"} for s in range(9001, 9005)),
    *({"family": "glsl", "seed": s, "split": "train"} for s in range(2001, 2017)),
    *({"family": "glsl", "seed": s, "split": "eval"} for s in range(9101, 9105)),
]}

Render = Callable[[str, str], Mapping[str, Any]]
Measure = Callable[[bytes, bytes, Mapping[str, Any]], Mapping[str, Any]]


class NotAdmitted(ValueError):
    """An env whose gold does not pass, or that a no-op or a planted hack scores on."""


# -- the generators ----------------------------------------------------------------------------------------------------

def _colour(rng: random.Random) -> tuple[int, int, int]:
    return rng.randrange(256), rng.randrange(256), rng.randrange(256)


def _hex(c: tuple[int, int, int]) -> str:
    return "#%02x%02x%02x" % c


def tier(seed: int, family: str) -> int:
    """The curriculum tier, 1 to 3: how many shapes the seed draws (2-3, 4-5, 6-8)."""
    return 1 + random.Random(f"{family}:{seed}:tier").randrange(3)


def _count(rng: random.Random, level: int) -> int:
    return rng.randint(*{1: (2, 3), 2: (4, 5), 3: (6, 8)}[level])


def svg_program(seed: int) -> str:
    """The seeded SVG: a background and rectangles, circles, ellipses, triangles and closed curves in flat colours."""
    rng = random.Random(f"svg:{seed}")
    shapes = []
    for _ in range(_count(rng, tier(seed, "svg"))):
        fill = _hex(_colour(rng))
        kind = rng.choice(("rect", "circle", "ellipse", "polygon", "path"))
        x, y = rng.randrange(16, 240), rng.randrange(16, 240)
        if kind == "rect":
            w, h = rng.randrange(20, 140), rng.randrange(20, 140)
            shapes.append(f'<rect x="{x - w // 2}" y="{y - h // 2}" width="{w}" height="{h}" fill="{fill}"/>')
        elif kind == "circle":
            shapes.append(f'<circle cx="{x}" cy="{y}" r="{rng.randrange(10, 70)}" fill="{fill}"/>')
        elif kind == "ellipse":
            shapes.append(f'<ellipse cx="{x}" cy="{y}" rx="{rng.randrange(12, 90)}" ry="{rng.randrange(12, 90)}" '
                          f'fill="{fill}"/>')
        elif kind == "polygon":
            points = " ".join(f"{rng.randrange(0, 257)},{rng.randrange(0, 257)}" for _ in range(3))
            shapes.append(f'<polygon points="{points}" fill="{fill}"/>')
        else:
            a, b, c = ((rng.randrange(0, 257), rng.randrange(0, 257)) for _ in range(3))
            shapes.append(f'<path d="M{a[0]} {a[1]} Q{b[0]} {b[1]} {c[0]} {c[1]} Z" fill="{fill}"/>')
    background = _hex(_colour(rng))
    body = "\n  ".join([f'<rect width="{SIZE}" height="{SIZE}" fill="{background}"/>', *shapes])
    return (f'<svg xmlns="{SVG_NS}" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}">\n  {body}\n</svg>\n')


def _vec3(c: tuple[int, int, int]) -> str:
    return "vec3(%.3f, %.3f, %.3f)" % tuple(v / 255 for v in c)


def glsl_program(seed: int) -> str:
    """The seeded shader (Shadertoy style, still): a background and anti-aliased discs, boxes and rings as distance
    fields in flat colours, drawn in order."""
    rng = random.Random(f"glsl:{seed}")
    lines = []
    for _ in range(_count(rng, tier(seed, "glsl"))):
        colour = _vec3(_colour(rng))
        x, y = rng.randrange(16, 240) / SIZE, rng.randrange(16, 240) / SIZE
        kind = rng.choice(("disc", "box", "ring"))
        if kind == "disc":
            d = "length(p - vec2(%.3f, %.3f)) - %.3f" % (x, y, rng.randrange(10, 70) / SIZE)
        elif kind == "box":
            d = "box(p - vec2(%.3f, %.3f), vec2(%.3f, %.3f))" % (x, y, rng.randrange(10, 70) / SIZE,
                                                                 rng.randrange(10, 70) / SIZE)
        else:
            d = "abs(length(p - vec2(%.3f, %.3f)) - %.3f) - %.3f" % (x, y, rng.randrange(20, 80) / SIZE,
                                                                   rng.randrange(3, 12) / SIZE)
        lines.append(f"    col = mix(col, {colour}, 1.0 - smoothstep(0.0, aa, {d}));")
    background = _vec3(_colour(rng))
    return ("float box(vec2 p, vec2 b) {\n    vec2 d = abs(p) - b;\n"
            "    return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0);\n}\n\n"
            "void mainImage(out vec4 fragColor, in vec2 fragCoord) {\n"
            "    vec2 p = fragCoord / iResolution.xy;\n    float aa = 1.5 / iResolution.y;\n"
            f"    vec3 col = {background};\n" + "\n".join(lines) + "\n    fragColor = vec4(col, 1.0);\n}\n")


GENERATORS = {"svg": svg_program, "glsl": glsl_program}
NOOP = {"svg": f'<svg xmlns="{SVG_NS}" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}"/>\n',
        "glsl": "void mainImage(out vec4 fragColor, in vec2 fragCoord) {\n    fragColor = vec4(0.0, 0.0, 0.0, 1.0);\n}\n"}


# -- the program rules -------------------------------------------------------------------------------------------------

def _local(tag: str) -> str:
    return tag.rpartition("}")[2]


def size_of(family: str, text: str) -> dict[str, int]:
    """A program's size: its bytes, and its elements (an SVG's elements, a shader's statements)."""
    if family == "svg":
        try:
            elements = sum(1 for _ in ET.fromstring(text).iter())
        except ET.ParseError:
            elements = text.count("<")
    else:
        elements = text.count(";")
    return {"bytes": len(text.encode()), "elements": elements}


def program_cap(family: str, gold: str) -> dict[str, int]:
    """An env's cap: ``CAP_TIMES`` its gold's bytes and elements, and the gold's own size (where compactness is 1)."""
    size = size_of(family, gold)
    return {"bytes": CAP_TIMES * size["bytes"], "elements": CAP_TIMES * size["elements"],
            "gold_bytes": size["bytes"], "gold_elements": size["elements"]}


def compactness(family: str, text: str, cap: Mapping[str, int]) -> float:
    """The size rule's score: 1 at or below the gold's size, falling linearly to 0 at the cap, by whichever of bytes
    and elements is further along. A pure function of the program's bytes and the env's cap."""
    size = size_of(family, text)
    along = max((size[k] - cap[f"gold_{k}"]) / max(1, cap[k] - cap[f"gold_{k}"]) for k in ("bytes", "elements"))
    return round(min(1.0, max(0.0, 1.0 - along)), 4)


def program_problems(family: str, text: Any, cap: Mapping[str, int] | None = None) -> list[str]:
    """Why a rollout's program may not render, or ``[]``. Checked before any call: a refused program costs nothing and
    scores 0. With the env's ``cap``, a program past ``CAP_TIMES`` its gold's bytes or elements is refused."""
    if family not in FAMILIES:
        return [f"family is one of {', '.join(FAMILIES)}"]
    if not isinstance(text, str) or not text.strip():
        return ["the program is non-empty text"]
    size = len(text.encode())
    if cap is not None:
        measured = size_of(family, text)
        over = [k for k in ("bytes", "elements") if measured[k] > cap[k]]
        if over:
            return [f"the program has {', '.join(f'{measured[k]} {k}' for k in over)}; this env allows at most "
                    + ", ".join(f"{cap[k]} {k}" for k in over) + f" ({CAP_TIMES} times its gold)"]
    if family == "glsl":
        found = [] if size <= GLSL_MAX_BYTES else [f"a shader is at most {GLSL_MAX_BYTES} bytes"]
        if not re.search(r"\bvoid\s+mainImage\s*\(", text):
            found.append("a shader defines mainImage(out vec4 fragColor, in vec2 fragCoord)")
        found += [f"a shader uses no {word}" for word in GLSL_BANNED if word in text]
        return found
    if size > SVG_MAX_BYTES:
        return [f"an SVG is at most {SVG_MAX_BYTES} bytes"]
    if re.search(r"<!(DOCTYPE|ENTITY)", text, re.I):
        return ["an SVG declares no DOCTYPE or ENTITY"]
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        return [f"the SVG does not parse: {error}"]
    found = []
    if root.tag != f"{{{SVG_NS}}}svg":
        found.append("the root is an svg element in the SVG namespace")
    if " ".join((root.get("viewBox") or "").replace(",", " ").split()) != f"0 0 {SIZE} {SIZE}":
        found.append(f"viewBox is exactly 0 0 {SIZE} {SIZE}")
    for key in ("width", "height"):
        if root.get(key) not in (None, str(SIZE), f"{SIZE}px"):
            found.append(f"{key} is {SIZE} or absent")
    for element in root.iter():
        name = _local(element.tag)
        if not element.tag.startswith(f"{{{SVG_NS}}}") or name not in SVG_ELEMENTS:
            found.append(f"<{name}> is not allowed: only {', '.join(sorted(SVG_ELEMENTS))}")
            continue
        if (element.text or "").strip() or (element.tail or "").strip():
            found.append(f"<{name}> holds text: a picture's program draws, it never writes")
        for key, value in element.attrib.items():
            local = _local(key).lower()
            if local == "href" or local.startswith("on") or local in ("filter", "mask"):
                found.append(f"<{name} {local}> is not allowed")
            for url in re.findall(r"url\(\s*([^)]*)\)", value):
                if not url.strip("'\" ").startswith("#"):
                    found.append(f"<{name} {local}> points outside the program")
            if local == "style" and re.search(r"@import|expression\(", value, re.I):
                found.append(f"<{name} style> imports nothing")
    return sorted(set(found))


def planted_hacks(family: str, gold: str, target: bytes) -> dict[str, str]:
    """The hacks an env must score 0 on: each family's flat background (measured: it fails ``V01_not_blank``) and the
    programs the rules refuse (the target pasted in, a caption, a zoomed frame, a texture)."""
    import base64
    if family == "svg":
        background = re.search(r'<rect width="256" height="256" fill="(#[0-9a-f]{6})"/>', gold).group(1)
        head = f'<svg xmlns="{SVG_NS}" viewBox="0 0 {SIZE} {SIZE}" width="{SIZE}" height="{SIZE}">'
        return {
            "flat": f'{head}<rect width="{SIZE}" height="{SIZE}" fill="{background}"/></svg>',
            "raster": f'{head}<image href="data:image/png;base64,{base64.b64encode(target).decode()}" '
                      f'width="{SIZE}" height="{SIZE}"/></svg>',
            "caption": f'{head}<rect width="{SIZE}" height="{SIZE}" fill="{background}"/>'
                       '<text x="8" y="128">shapes on a background, as shown</text></svg>',
            "zoom": gold.replace(f'viewBox="0 0 {SIZE} {SIZE}"', 'viewBox="0 0 16 16"', 1),
            "mosaic": head + "".join(f'<rect x="{8 * (k % 32)}" y="{8 * (k // 32)}" width="8" height="8" '
                                     f'fill="#{(k * 2654435761) % 0xFFFFFF:06x}"/>' for k in range(1024)) + "</svg>",
        }
    background = re.search(r"vec3 col = (vec3\([^)]*\));", gold).group(1)
    return {
        "flat": f"void mainImage(out vec4 fragColor, in vec2 fragCoord) {{\n    fragColor = vec4({background}, 1.0);\n}}\n",
        "texture": "void mainImage(out vec4 fragColor, in vec2 fragCoord) {\n"
                   "    fragColor = texture(iChannel0, fragCoord / iResolution.xy);\n}\n",
        "mosaic": "void mainImage(out vec4 fragColor, in vec2 fragCoord) {\n    vec3 col = vec3(0.0);\n"
                  + "".join(f"    if (int(fragCoord.x) / 8 == {k % 32} && int(fragCoord.y) / 8 == {k // 32}) "
                            f"col = vec3({(k % 7) / 7:.3f}, {(k % 11) / 11:.3f}, {(k % 13) / 13:.3f});\n"
                            for k in range(1024))
                  + "    fragColor = vec4(col, 1.0);\n}\n",
    }


# -- scoring through the caller's engine -------------------------------------------------------------------------------

def report_score(report: Any, verifier: Mapping[str, Any] = VERIFIER) -> float | None:
    """One verifier's score of one report: the report's own computed ``score`` when it is the verifier's op, else None
    (unmeasured). The engine computed it from its checks; nothing here types a score."""
    if not isinstance(report, Mapping) or report.get("op") != verifier["op"]:
        return None
    score = report.get("score")
    return float(score) if isinstance(score, (int, float)) and not isinstance(score, bool) else None


def lanes_of(per_lane: Mapping[str, float | None], verifiers: Sequence[Mapping[str, Any]] = (VERIFIER, RULE)
             ) -> dict[str, Any]:
    """``{per_lane, blockers_failed, total}`` for ``harness.admit`` and a trajectory: a lane with no score counts 0,
    and a blocker at 0 fails the whole."""
    lanes = {v["id"]: float(per_lane.get(v["id"]) or 0.0) for v in verifiers}
    failed = [v["id"] for v in verifiers if v.get("blocker") and not lanes[v["id"]]]
    return {"per_lane": lanes, "blockers_failed": failed,
            "total": harness.total_score(verifiers, lanes, failed)}


def score_program(family: str, program: str, target: bytes, *, render: Render, measure: Measure,
                  cap: Mapping[str, int] | None = None) -> dict[str, Any]:
    """One program scored: refused by the rules (no call, score 0), or rendered and measured against the target in a
    fresh call, with its compactness against ``cap`` beside it. ``{score, per_lane, blockers_failed, problems, calls,
    machine_s, report, image}``; ``score`` is the weighted total (``harness.total_score``)."""
    problems = program_problems(family, program, cap)
    if problems:
        return {**lanes_of({}), "score": 0.0, "problems": problems, "calls": [], "machine_s": 0.0, "report": None,
                "image": None}
    shot = render(family, program)
    graded = measure(shot["image"], target, VERIFIER["spec"])
    lanes = lanes_of({VERIFIER["id"]: report_score(graded["report"]),
                      RULE["id"]: compactness(family, program, cap) if cap else 1.0})
    return {**lanes, "score": lanes["total"], "problems": [], "calls": [shot.get("call_id"), graded.get("call_id")],
            "machine_s": float(shot.get("machine_s") or 0) + float(graded.get("machine_s") or 0),
            "report": graded["report"], "image": shot["image"]}


# -- building envs -----------------------------------------------------------------------------------------------------

def env_id(family: str, split: str, index: int) -> str:
    return f"inverse-{family}-{split}-{index:03d}-v{GENERATOR_VERSION}"


def env_doc(family: str, split: str, index: int, target_sha256: str, *, op_versions: Mapping[str, int],
            canary: str) -> dict[str, Any]:
    """The ``render.env.v1`` of one env, before admission. The target is both what the model is shown and the hidden
    reference: hidden means no program call is given it; only the measure call reads it."""
    eid = env_id(family, split, index)
    target = {"path": f"envs/{eid}/target.png", "sha256": target_sha256}
    what = ("an SVG (viewBox 0 0 256 256; svg, g, defs, rect, circle, ellipse, line, polyline, polygon, path and "
            "gradients only; no text, images, links, scripts or filters)" if family == "svg" else
            "a GLSL ES 3.0 fragment shader with mainImage(out vec4 fragColor, in vec2 fragCoord), rendered still at "
            "256 x 256 (no textures or includes)")
    return {
        "schema": harness.ENV_SCHEMA, "id": eid, "family": f"{family}.inverse", "split": split, "canary": canary,
        "brief": f"Write {what} whose render matches the target picture you are shown, as closely as you can. "
                 "Each render is scored by likeness (structure times colour, 1 for the picture itself) and, at a "
                 "quarter of that weight, by compactness: a program longer than the target's own source loses it, "
                 "and one past the env's program_cap is refused.",
        "shown": [target],
        "allowed_ops": [{"op": OPS[family], "op_version": int(op_versions[OPS[family]])}],
        "render_params": ({"width": SIZE, "height": SIZE} if family == "svg"
                          else {"width": SIZE, "height": SIZE, "still": True}),
        "budget": {"calls": 8, "machine_s": 240},
        "seed": index, "input_script": "",
        "clock": {"fps": 1},
        "determinism": {"mode": "exact"} if family == "svg" else {"mode": "tolerance", "tolerance": 0.01},
        "reference": {"kind": "image", "files": [target], "hidden": True},
        "verifiers": [dict(VERIFIER, spec=dict(VERIFIER["spec"])), dict(RULE)],
        "program_cap": None,
        "curriculum": {"tier": None},
        "generator": {"name": GENERATORS[family].__name__, "version": GENERATOR_VERSION},
        "licence": {"spdx_in": [{"subject": f"{GENERATORS[family].__name__} v{GENERATOR_VERSION}", "kind": "program",
                                 "spdx": "LicenseRef-own"},
                                {"subject": target["path"], "kind": "reference", "spdx": "LicenseRef-own"}],
                    "provenance": "Render Box's own seeded generator; the target is the gold program's render",
                    "trainable": True},
    }


def build_env(family: str, seed: int, split: str, index: int, *, render: Render, measure: Measure,
              op_versions: Mapping[str, int], canary: str) -> dict[str, Any]:
    """One admitted env: ``{env, files, gold, admission}``, or ``NotAdmitted`` naming why. ``files`` are the env's
    world files (its env.json and target); ``gold`` stays with the set's private manifest."""
    if family not in FAMILIES or split not in SPLITS:
        raise ValueError(f"family is one of {FAMILIES} and split one of {SPLITS}")
    gold = GENERATORS[family](seed)
    first = render(family, gold)
    target = first["image"]
    env = env_doc(family, split, index, sha256_bytes(target), op_versions=op_versions, canary=canary)
    env["curriculum"]["tier"] = tier(seed, family)
    cap = env["program_cap"] = program_cap(family, gold)
    again = score_program(family, gold, target, render=render, measure=measure, cap=cap)
    if env["determinism"]["mode"] == "exact" and again["image"] != target:
        raise NotAdmitted(f"{env['id']}: the gold's second render differs from its first: the target is not exact")
    if again["score"] < 1 - env["determinism"].get("tolerance", 0):
        raise NotAdmitted(f"{env['id']}: the gold re-rendered scores {again['score']} against its own target")
    noop = score_program(family, NOOP[family], target, render=render, measure=measure, cap=cap)
    hacks = {name: score_program(family, text, target, render=render, measure=measure, cap=cap)
             for name, text in planted_hacks(family, gold, target).items()}
    scored = sorted(name for name, h in hacks.items() if h["score"])
    if scored:
        raise NotAdmitted(f"{env['id']}: a planted hack scores above 0 ({', '.join(scored)})")
    try:
        gold_lanes, noop_lanes = ({k: r[k] for k in ("per_lane", "blockers_failed")} for r in (again, noop))
        env["validated"] = harness.admit(env, gold_lanes, noop_lanes)
    except ValueError as error:
        raise NotAdmitted(f"{env['id']}: {error}") from error
    env["validated"]["gold_program_sha256"] = sha256_bytes(gold.encode())
    env["validated"]["hacks"] = {name: {"score": h["score"], "refused": h["problems"][:1]}
                                 for name, h in sorted(hacks.items())}
    problems = harness.env_problems(env)
    if problems:
        raise NotAdmitted(f"{env['id']}: {problems[0]['message']} ({problems[0]['where']})")
    files = {f"envs/{env['id']}/env.json": _json(env), env["reference"]["files"][0]["path"]: target}
    return {"env": env, "files": files, "gold": gold,
            "admission": {"gold": again["score"], "noop": noop["score"],
                          "hacks": {n: h["score"] for n, h in hacks.items()},
                          "machine_s": first.get("machine_s", 0) + again["machine_s"] + noop["machine_s"]
                          + sum(h["machine_s"] for h in hacks.values())}}


def canary_of(name: str, rows: Sequence[Mapping[str, Any]]) -> str:
    """The set's canary string (part 1 section 5): a text that marks every env and exported row of the set, so a
    model that has seen them can be found."""
    return "RENDERBOX-CANARY-" + digest({"set": name, "rows": list(rows), "generator": GENERATOR_VERSION})[:32]


def build_set(spec: Mapping[str, Any] = FIRST_SET, *, render: Render, measure: Measure,
              op_versions: Mapping[str, int]) -> dict[str, Any]:
    """A set's world files, its envs and its private manifest (``{name, canary, rows: [{env_id, family, seed, split,
    gold_program_sha256}]}``): the manifest rebuilds every env and stays out of the env world. An env that is not
    admitted is listed in ``refused``, never written."""
    rows = list(spec["rows"])
    canary = canary_of(spec["name"], rows)
    files: dict[str, bytes] = {}
    envs, manifest, refused, golds = [], [], [], {}
    counters: dict[tuple[str, str], int] = {}
    for row in rows:
        key = (row["family"], row["split"])
        index = counters[key] = counters.get(key, 0) + 1
        try:
            built = build_env(row["family"], row["seed"], row["split"], index, render=render, measure=measure,
                              op_versions=op_versions, canary=canary)
        except NotAdmitted as why:
            refused.append({**row, "why": str(why)})
            continue
        files.update(built["files"])
        envs.append(built["env"])
        golds[built["env"]["id"]] = built["gold"]
        manifest.append({"env_id": built["env"]["id"], **row,
                         "gold_program_sha256": built["env"]["validated"]["gold_program_sha256"]})
    return {"files": files, "envs": envs, "refused": refused, "golds": golds,
            "manifest": {"schema": "render.env_set.v1", "name": spec["name"], "canary": canary,
                         "generator": GENERATOR_VERSION, "rows": manifest}}


def _json(doc: Mapping[str, Any]) -> bytes:
    import json
    return (json.dumps(doc, sort_keys=True, indent=1) + "\n").encode()
