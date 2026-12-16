"""Two world verbs that measure: ``world_render_diff`` (one ``measure.visual`` call between two versions' renders) and
``world_compare`` (candidates ranked by their ``measure.*`` reports against a declared rubric).

Render Box expansion map, part 5 section 9, items 13 and 16. Both read worlds only through ``world.Worlds``' public
methods; ``service.Engine`` owns the routes and hands these functions what it read.

- ``render_diff_request(world_id, body, reference, candidate)``: the ``measure.visual`` call body, the world it
  loads and its files as inputs. The two versions' renders are already files of their versions (render each the
  same way first: the same op, camera, seed and machine class); the reference's files go in under ``ref/`` and the
  candidate's under ``cand/``, each signed by its hash in the caller's scope, so neither side passes a link. The
  version read for each side is frozen at acceptance, as a call that loads a world freezes its version.
- ``compare(verifiers, candidates)``: ``render.compare.v1``. Blockers first, then the weighted total, then lower
  spend, then the earlier candidate; ``pairs`` are preference pairs decided lane by lane, never by the sum. A report
  counts only when it is its verifier's op and keeps its own rules (``run_record.metrics_problems``), so a typed
  score never ranks.

Standard library only.
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from typing import Any

from . import run_record as rr
from .ops import JUDGE_WITH, OPS, SELF_JUDGED
from .protocol import CALL_SCHEMA, WORLD_MAX_FILES, Input, RenderRefusal, WorldLoad, valid_path
from .studio.harness import VERIFIER_PREFIXES, total_score

VISUAL_OP = "measure.visual"
REFERENCE, CANDIDATE = "ref/", "cand/"
#: ``world_render_diff``'s body keys besides the measure's own params.
DIFF_KEYS = frozenset({"scope", "version", "to_world", "to_version", "frames", "to_frames", "noise", "ids",
                       "idempotency_key", "priority", "tag"})
#: The ``measure.visual`` params a body may set, passed through as they are.
DIFF_PARAMS = frozenset({"edited", "lanes", "expect", "width", "height", "fps", "pixel_threshold", "noise_margin",
                         "max_changed", "min_changed", "max_unexplained_px", "min_ssim", "min_psnr", "max_l2",
                         "max_delta_e", "max_flip"})
COMPARE_SCHEMA = "render.compare.v1"
COMPARE_MAX = 64


def _paths(body: Mapping[str, Any], key: str, *, required: bool) -> list[str]:
    value = body.get(key)
    if value is None and not required:
        return []
    if (not isinstance(value, list) or not 1 <= len(value) <= WORLD_MAX_FILES // 4
            or not all(isinstance(p, str) and valid_path(p) for p in value) or len(set(value)) != len(value)):
        raise RenderRefusal("BAD_REQUEST", f"{key} lists the paths of files in the version, in frame order: one video "
                            "or its pictures")
    return value


diff_paths = _paths


def _held(record: Mapping[str, Any], paths: Sequence[str], world: str) -> dict[str, Mapping[str, Any]]:
    files = {f["path"]: f for f in record.get("files") or ()}
    for path in paths:
        if path not in files:
            raise RenderRefusal("WORLD_PATH_MISSING", f"world {world} version {record.get('version')} holds no "
                                f"{path[:255]}", 404)
    return {p: files[p] for p in paths}


def diff_sides(world_id: str, body: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    """The two sides a body names, as a call that loads a world sends its world: ``({id, version}, {id,
    version})``, the reference (``version`` of this world) and the candidate (``to_world`` and ``to_version``, this
    world and its head when absent). A version is a number or None for the head."""
    if not isinstance(body, dict) or not set(body) <= DIFF_KEYS | DIFF_PARAMS:
        raise RenderRefusal("BAD_REQUEST", "the body is {scope?, version?, to_world?, to_version?, frames, to_frames?, "
                            "noise?, ids?, idempotency_key, priority?, tag?} and measure.visual's params")

    def version(raw: Any) -> int | None:
        if raw is None or raw == "head":
            return None
        if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0:
            return raw
        raise RenderRefusal("BAD_REQUEST", "a version is a number from 0, or head")
    other = body.get("to_world", world_id)
    if not isinstance(other, str) or not other:
        raise RenderRefusal("BAD_REQUEST", "to_world is a world id")
    return {"id": world_id, "version": version(body.get("version"))}, {"id": other, "version": version(body.get("to_version"))}


def render_diff_request(world_id: str, body: Mapping[str, Any], reference: Mapping[str, Any],
                        candidate: Mapping[str, Any]) -> tuple[dict[str, Any], WorldLoad, tuple[Input, ...]]:
    """``(call body, world load, files)`` for ``Engine.submit(body, loaded=(world, files))``: ``reference`` and
    ``candidate`` are the two versions' records (``Worlds.record``). ``frames`` are the reference's render files, and
    the candidate's under the same paths unless ``to_frames`` names others; ``noise`` (a second render of the
    reference version) and ``ids`` (its object-ID pass) are reference files too."""
    sent_a, sent_b = diff_sides(world_id, body)
    frames = _paths(body, "frames", required=True)
    to_frames = _paths(body, "to_frames", required=False) or frames
    noise, ids = _paths(body, "noise", required=False), _paths(body, "ids", required=False)
    if body.get("edited") and not ids:
        raise RenderRefusal("BAD_REQUEST", "edited names objects of an ID pass: give ids")
    ref_files = _held(reference, [*frames, *noise, *ids], sent_a["id"])
    cand_files = _held(candidate, to_frames, sent_b["id"])
    files = tuple(Input(REFERENCE + p, "", f["sha256"], int(f["bytes"])) for p, f in ref_files.items()) + \
        tuple(Input(CANDIDATE + p, "", f["sha256"], int(f["bytes"])) for p, f in cand_files.items())
    params = {k: body[k] for k in DIFF_PARAMS if k in body}
    params.update(reference=[REFERENCE + p for p in frames], candidate=[CANDIDATE + p for p in to_frames])
    if noise:
        params["noise"] = [REFERENCE + p for p in noise]
    if ids:
        params["ids"] = [REFERENCE + p for p in ids]
    call = {"schema": CALL_SCHEMA, "op": VISUAL_OP, "op_version": OPS[VISUAL_OP].version,
            "idempotency_key": body.get("idempotency_key"), "inputs": [], "params": params,
            **{k: body[k] for k in ("scope", "priority", "tag") if k in body}}
    # both sides as sent, so a resend under the key with either side moved is a new request, never the old answer
    sent = {**sent_a, "to": sent_b}
    load = WorldLoad(sent, int(reference["version"]), tuple(i.name for i in files))
    return call, load, files


# -- world_compare ----------------------------------------------------------------------------------------------------

#: The ops a rubric row may name: a ``measure.*``, ``gate.*`` or ``rule.*`` op, or the declared judge of a producing op
#: (``ops.JUDGE_WITH``: ``physics.measure``, ``sound.measure``, ``media.verify``), whose report ranks as theirs do, or
#: an op whose own row-check report is the reading (``ops.SELF_JUDGED``: ``sprite.flipbook``, ``image.palette_lock``).
JUDGE_OPS = frozenset(JUDGE_WITH.values()) | SELF_JUDGED


def verifier_op(op: Any) -> bool:
    return isinstance(op, str) and (op.startswith(VERIFIER_PREFIXES) or op in JUDGE_OPS)


def rubric_problems(verifiers: Any) -> list[str]:
    """Why a declared rubric (``render.env.v1``'s ``verifiers``) cannot rank, one sentence each."""
    if not isinstance(verifiers, list) or not 1 <= len(verifiers) <= 32:
        return ["verifiers is a list of 1 to 32 rows {id, op, weight, blocker}"]
    found, ids = [], set()
    for v in verifiers:
        if not isinstance(v, Mapping) or not isinstance(v.get("id"), str) or not v["id"] or v["id"] in ids:
            found.append("each verifier has a distinct id")
            continue
        ids.add(v["id"])
        if not verifier_op(v.get("op")):
            found.append(f"verifier {v['id']} names a measure.*, gate.* or rule.* op, or a declared judge "
                         f"({', '.join(sorted(o for o in JUDGE_OPS if not o.startswith(VERIFIER_PREFIXES)))})")
        weight = v.get("weight")
        if not isinstance(weight, (int, float)) or isinstance(weight, bool) or not 0 < weight <= 1000:
            found.append(f"verifier {v['id']} has a weight above 0")
        if not isinstance(v.get("blocker", False), bool):
            found.append(f"verifier {v['id']}'s blocker is true or false")
    return found


def row_check_score(report: Mapping[str, Any]) -> float | None:
    """The score of a row check's own report (``measure.chart_truth``, ``measure.printability``, ``measure.tokens``
    and their kin write ``{op, checks: [{id, ok}], failed, verdict}``, no ``studio.report.v1`` envelope): 1 when every
    check is ok, 0 when one is not, as a report scores 0 on a failed blocker. None when it is not that form or its
    ``failed`` and ``verdict`` do not follow from its checks, so a forged pass never ranks."""
    checks = report.get("checks")
    if (not isinstance(checks, list) or not checks
            or not all(isinstance(c, Mapping) and isinstance(c.get("id"), str) and isinstance(c.get("ok"), bool)
                       for c in checks)):
        return None
    failed = [c["id"] for c in checks if not c["ok"]]
    if report.get("failed") != failed or report.get("verdict") != ("fail" if failed else "pass"):
        return None
    return 0.0 if failed else 1.0


def _number(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _band(limit: Any) -> tuple[float, float] | None:
    """A limit given as the band ``[low, high]`` a reading must fall in (``measure.playtest``'s clear rate)."""
    if isinstance(limit, list) and len(limit) == 2 and all(map(_number, limit)) and limit[0] <= limit[1]:
        return float(limit[0]), float(limit[1])
    return None


def failed_gaps(report: Mapping[str, Any]) -> dict[str, float]:
    """How far each failed blocker check of a ``studio.report.v1`` report sits from its limit, relative to the limit
    (``|value - limit| / max(|limit|, 1)``), for each one whose value and limit are both numbers; a count of problem
    frames against a limit of 0 reads as the count. A row check's own report (``row_check_score``) reads a failed check
    whose value lists what failed (``cell_bleed``'s frames) as how many it lists."""
    out = {}
    if report.get("schema") != rr.REPORT_SCHEMA:
        for c in report.get("checks") or () if row_check_score(report) is not None else ():
            if c["ok"] is not False:
                continue
            value, limit = c.get("value"), c.get("limit")
            if isinstance(value, list):
                out[c["id"][:64]] = float(len(value))
            elif _number(value) and _number(limit):   # a count of stray pixels against 0, a spread against 0.1
                out[c["id"][:64]] = round(abs(value - limit) / max(abs(limit), 1.0), 6)
            elif _number(value) and (band := _band(limit)):   # a clear rate outside the band asked for
                out[c["id"][:64]] = round(max(band[0] - value, value - band[1], 0.0) / max(abs(band[1]), 1.0), 6)
        return out
    for c in report.get("checks") or ():
        if not isinstance(c, Mapping) or c.get("status") != "fail" or c.get("kind") != "blocker":
            continue   # a warning's miss never outweighs a blocker's: the blockers are what the take must pass
        value, limit = c.get("value"), c.get("limit")
        if all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in (value, limit)):
            out[str(c.get("id"))[:64]] = round(abs(value - limit) / max(abs(limit), 1.0), 6)
    return out


#: A plain hint for each failed check the loop meets most: ``(what to change, shape)``. ``shape`` is True where no
#: number can clear the check and the program itself must change (a new face, a new frame, a new path), so the next
#: take rewrites the program instead of turning a parameter. A check not listed gets ``check_hints``' own reading.
CHECK_HINTS: dict[str, tuple[str, bool]] = {
    "overhang": ("a downward face past the overhang angle needs support: chamfer or arch the flat ceiling to 45 degrees, "
                 "or turn the part so the face rests on the bed", True),
    "bridge": ("a flat ceiling spans too far: chamfer it into a 45 degree roof, add a rib under it, or split the hollow",
               True),
    "watertight": ("the mesh has open edges: close the shape (cap the holes, join the shells) before it is printed",
                   True),
    "min_wall": ("a wall is thinner than the process prints: make it thicker", False),
    "bed_fit": ("the part is larger than the bed: scale it down or split it", False),
    "seam": ("the loop pops where the last frame meets the first: a number cannot fix the fastest moment of the motion; "
             "add a squash frame at the contact, a hold frame, or ease the motion so the end leads into the start", True),
    "cell_bleed": ("a drawing touches its cell's border: draw it smaller or move it in from the edge", False),
    "empty_ends": ("a one-shot starts and ends on an empty frame, and an end frame here still shows something: grow "
                   "the effect from nothing in the first frame and fade it out fully by the last", True),
    "off_token_color": ("a colour is not a design token: write it as var(--name) of a token, or change it to the "
                        "token it was meant to be", True),
    "off_token_size": ("a font size is not a token: write it as var(--name) or move it to the nearest token size", True),
    "off_token_space": ("a margin, padding or gap is not a token: write it as var(--name) or move it to the nearest "
                        "token step", True),
    "contrast": ("a text colour misses its contrast pair on its ground: darken the text or lighten the ground until "
                 "the pair reaches its ratio", False),
    "locked": ("a pixel strays off the palette: draw on the pixel grid in palette colours (no smoothing, scaling or "
               "antialiasing), or snap the frames with fix true", True),
    "outline": ("a frame lost its outline: draw the outline colour round every frame's silhouette", True),
    "density": ("a listed slide carries too much: split it in two, cut its words to the limit, or leave a third "
                "of it empty", True),
    "P01": ("a row went unstable (exploded, poked through or over-stretched): take a smaller timestep, stiffen the "
            "contact or the edges", False),
    "P02": ("a row fell: raise the controller's gains or damping", False),
    "P03": ("a flex edge stretched past its rest length: stiffen the edges (edge equality on, a shorter solref time "
            "constant), give the cloth elasticity (Young's modulus, Poisson ratio, thickness), or take a smaller "
            "timestep", False),
    "M00_motion_present": ("nothing moves: animate the subject", True),
    "M01_jerk": ("the motion jerks: ease its curves (smoothstep, a longer ramp) or lower the peak speed", False),
    "M02_foot_skate": ("a planted foot slides: hold the foot still while it bears weight (a contact key)", True),
    "M03_ground_penetration": ("something sinks into the ground: raise it to the ground plane", False),
    "M04_limits": ("a curve overshoots its bound: clamp it, or ease into the end value without overshoot", False),
    "L00_text_present": ("no text was drawn: draw the text the brief names", True),
    "L01_expected_text": ("a required line is missing or misspelt: draw it exactly", True),
    "L03_overlap": ("two texts overlap: move one apart (more line gap) or make it smaller", False),
    "L04_safe_area": ("text sits outside the safe area: move it in from the edge", False),
    "L05_small_text": ("text is smaller than the minimum size: make it larger", False),
    "L06_contrast": ("text and its ground are too close in colour: darken one or lighten the other", False),
    "L07_unread": ("text is hidden or off the safe area: move it in, or make it larger and give it room", False),
    "C01_planned_cuts_found": ("a planned cut is missing: cut at the planned time, between shots that differ enough "
                               "to read as a cut (a red shot after a red shot is no cut)", True),
    "C02_no_spurious_cuts": ("a cut appears where none is planned: remove the jump or blend across it", True),
    "true_peak_dbtp": ("the peak clips: lower the gain or put a limiter before the end", False),
    "clipping_samples": ("samples clip: lower the gain before the output", False),
    "loudness_integrated_lufs": ("the loudness misses its target: raise or lower the gain toward it", False),
    "rms_m": ("the motion strays from its target: move it against the mean offset below; a gap that grows over the "
              "motion is a rate or a force (thrust, gain, speed, a parameter to fit), a steady one a start value or an "
              "offset, and a huge one a run that blew up (a smaller step)", False),
    "max_m": ("the motion strays far once: change what drives it near the worst time below (a corner, a contact, a "
              "lead too long)", False),
    "finite": ("a position became infinite or not a number: the run blew up; take a smaller step (an explicit scheme "
               "within its stability limit) or bound the force", False),
    "T07_teleport": ("an object jumps between frames: add in-between frames or slow it down", True),
    "seamless": ("the ends do not match: make the last frame lead into the first", True),
    "dead_ends": ("a path leads nowhere: connect it or remove it", True),
    "softlocks": ("a state cannot be left: add a way out of it", True),
}


#: Checks whose report reason reads which way and where the miss lies; their hint carries it.
READING_HINTS = frozenset({"rms_m", "max_m", "P01"})


def check_hints(report: Any) -> list[dict[str, Any]]:
    """``[{check, kind, hint, shape}]`` for every failed check of a report (``studio.report.v1``, blocker or warning, or
    a row check's own form): the table's hint, else a reading of the check itself. A number against a number reads
    as which way to move it; anything else asks for the program to change what the check lists."""
    if not isinstance(report, Mapping):
        return []
    out = []
    for c in report.get("checks") or ():
        if not isinstance(c, Mapping) or not isinstance(c.get("id"), str):
            continue
        if not (c.get("status") == "fail" or c.get("ok") is False):
            continue
        cid, value, limit = c["id"][:64], c.get("value"), c.get("limit")
        if cid in CHECK_HINTS:
            hint, shape = CHECK_HINTS[cid]
            if cid in READING_HINTS and isinstance(c.get("reason"), str):   # the report's own reading says where
                hint = f"{hint}: {c['reason'][:300]}"
            elif _number(value) and _number(limit) and limit != 0 and value != limit:   # the table says what; the reading
                hint = f"{hint} (reads {value:g} against {limit:g}: {'lower' if value > limit else 'raise'} it)"   # says which way
            elif _number(value) and (band := _band(limit)) and not band[0] <= value <= band[1]:
                hint = f"{hint} (reads {value:g} against {band[0]:g} to {band[1]:g}: {'raise' if value < band[0] else 'lower'} it)"
        elif _number(value) and (band := _band(limit)):
            low, high = band
            up = value < low
            hint, shape = (f"{cid} reads {value:g}, {'below' if up else 'above'} the band {low:g} to {high:g}: change the "
                           f"parameter that drives it {'up' if up else 'down'} into the band"
                           + (f" (make the game {'easier' if up else 'harder'})" if cid == "clear_rate" else "")), False
        elif all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (value, limit)):
            hint, shape = (f"{cid} reads {value:g} against a limit of {limit:g}: change the parameter that drives it "
                           f"{'down' if value > limit else 'up'} toward the limit"), False
        else:
            hint, shape = f"{cid} failed ({str(value)[:80]}): change the program so what it lists no longer occurs", True
        out.append({"check": cid, "kind": c.get("kind") or "blocker", "hint": hint, "shape": shape})
    return out


def warning_gaps(report: Mapping[str, Any]) -> dict[str, float]:
    """``failed_gaps`` for a ``studio.report.v1`` report's failed warnings: how far each sits from its limit (a warning
    with no number to read counts 1), so among takes that pass every blocker the nearer miss ranks first."""
    out = {}
    if report.get("schema") != rr.REPORT_SCHEMA:
        return out
    for c in report.get("checks") or ():
        if not isinstance(c, Mapping) or c.get("status") != "fail" or c.get("kind") != "warning":
            continue
        value, limit = c.get("value"), c.get("limit")
        band = _number(value) and _band(limit)
        if band:   # a loudness window [low, high]: how far outside it
            out[str(c.get("id"))[:64]] = round(max(band[0] - value, value - band[1], 0.0) / max(abs(band[1]), abs(band[0]), 1.0), 6)
        else:
            out[str(c.get("id"))[:64]] = round(abs(value - limit) / max(abs(limit), 1.0), 6) if _number(value) and _number(limit) else 1.0
    return out


def lane_reading(verifier: Mapping[str, Any], report: Any) -> tuple[float | None, str | None]:
    """One verifier's reading of one candidate, ``(score, why it is unmeasured)``. A report counts only when it is the
    verifier's op and keeps its own rules (a score its checks deny is refused); a report that measured nothing has no
    score. A row check's own report form counts too (``row_check_score``)."""
    if not isinstance(report, Mapping):
        return None, "no report"
    if report.get("op") != verifier.get("op"):
        return None, f"the report is {str(report.get('op'))[:64]!r}, not {verifier.get('op')!r}"
    if report.get("schema") != rr.REPORT_SCHEMA and (row := row_check_score(report)) is not None:
        return row, None
    problems = rr.metrics_problems(report)
    if problems:
        return None, f"the report breaks its rules: {problems[0]}"
    if report.get("score") is None:
        return None, "the report measured nothing"
    return float(report["score"]), None


def compare(verifiers: Sequence[Mapping[str, Any]], candidates: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """``render.compare.v1``: candidates ``[{name, reports: {verifier id: studio.report.v1}, spend_s?, ...}]`` ranked
    by the declared verifiers. A candidate with a blocker verifier unmeasured or at 0 ranks below every candidate
    without one, with a total of 0. Then the weighted total (``harness.total_score``), then lower spend, then the
    earlier candidate. The total orders the list; every row keeps each verifier's score and why one is unmeasured.
    A report scores 0 while any of its own blocker checks fails, so a take that repairs one of four faults would tie
    with its parent: ``checks_failed`` lists each measured report's failed checks, fewer of them ranks first among
    equal totals, and with every lane measured and no score lower it makes a pair. Among takes failing the same checks,
    ``gaps`` (``failed_gaps``) orders the one nearer to passing first, with a pair when it is nearer on every reading.
    Among takes passing every blocker check, failed warnings rank next (``warnings``, fewer then nearer), with a pair
    when the scores tie. ``hints`` (``check_hints``) says, for each failed check, what to change, and ``shape`` marks
    a check no parameter can clear, so the next take rewrites the program.
    ``pairs`` are ``[better, worse]``: the better passes its blockers and the worse does not, or both pass and the
    better is at least as good on every verifier and better on one."""
    rows = []
    for k, cand in enumerate(candidates):
        reports = cand.get("reports") or {}
        per_lane: dict[str, float | None] = {}
        unmeasured: dict[str, str] = {}
        failed: list[str] = []
        checks_failed: dict[str, list[str]] = {}
        gaps: dict[str, float] = {}
        warns: dict[str, float] = {}
        hints: dict[str, list[dict[str, Any]]] = {}
        for v in verifiers:
            score, why = lane_reading(v, reports.get(v["id"]))
            per_lane[v["id"]] = score
            if why is not None:
                unmeasured[v["id"]] = why
            elif (open_ := reports[v["id"]].get("blockers_failed") or reports[v["id"]].get("failed")):
                checks_failed[v["id"]] = [str(c)[:64] for c in open_][:32]
                gaps.update({f"{v['id']}/{k}": g for k, g in failed_gaps(reports[v["id"]]).items()})
            if why is None:
                warns.update({f"{v['id']}/{k}": g for k, g in warning_gaps(reports[v["id"]]).items()})
                if found := check_hints(reports[v["id"]]):
                    hints[v["id"]] = found
            if v.get("blocker") and (score is None or score == 0):
                failed.append(v["id"])
        spend = cand.get("spend_s")
        spend = float(spend) if isinstance(spend, (int, float)) and not isinstance(spend, bool) and spend >= 0 else None
        rows.append({**{key: cand[key] for key in ("name", "world", "version") if key in cand}, "_order": k,
                     "per_lane": per_lane, "unmeasured": unmeasured, "blockers_failed": failed,
                     "checks_failed": checks_failed, "gaps": gaps, "warnings": warns, "hints": hints,
                     "total": total_score(verifiers, per_lane, failed), "spend_s": spend})
    def open_checks(row: Mapping[str, Any]) -> int:
        return sum(len(names) for names in row["checks_failed"].values()) + 1000 * len(row["unmeasured"])
    def warned(row: Mapping[str, Any]) -> tuple[int, float]:
        """A take that passes its blockers is ranked next by its failed warnings, fewer then nearer; a take failing a
        blocker is not (a warning never steers past a blocker)."""
        if row["blockers_failed"] or row["checks_failed"]:
            return 0, 0.0
        return len(row["warnings"]), sum(row["warnings"].values())
    ranked = sorted(rows, key=lambda r: (bool(r["blockers_failed"]), -r["total"], open_checks(r), sum(r["gaps"].values()),
                                         *warned(r), math.inf if r["spend_s"] is None else r["spend_s"], r["_order"]))

    def warns_less(a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
        """Both pass every blocker check: ``a`` fails only warnings ``b`` also fails, each no further from its limit,
        and fewer of them or one nearer (the sting whose loudness misses by less)."""
        if a["checks_failed"] or b["checks_failed"] or not set(a["warnings"]) <= set(b["warnings"]):
            return False
        if not all(a["warnings"][k] <= b["warnings"][k] for k in a["warnings"]):
            return False
        return len(a["warnings"]) < len(b["warnings"]) or any(a["warnings"][k] < b["warnings"][k] for k in a["warnings"])

    def nearer(a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
        """The same checks fail on both, each with a reading: ``a`` is at least as near to passing on every one and
        nearer on one (a take that halves a jerk or a loudness miss without yet passing)."""
        if a["checks_failed"] != b["checks_failed"] or not a["gaps"] or set(a["gaps"]) != set(b["gaps"]):
            return False
        return all(a["gaps"][k] <= b["gaps"][k] for k in a["gaps"]) and any(a["gaps"][k] < b["gaps"][k] for k in a["gaps"])

    def repairs(a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
        """Both fail a blocker, every lane measured: ``a`` fails no lane ``b`` passes and, in each lane, only checks
        ``b`` also fails, and fewer of them (a take that repairs some of its parent's faults)."""
        if a["unmeasured"] or b["unmeasured"] or not set(a["blockers_failed"]) <= set(b["blockers_failed"]):
            return False
        if not all(set(names) <= set(b["checks_failed"].get(lane, ())) for lane, names in a["checks_failed"].items()):
            return False
        return open_checks(a) < open_checks(b) or (open_checks(a) == open_checks(b) and nearer(a, b))

    def better(a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
        if a["blockers_failed"] and b["blockers_failed"]:
            return repairs(a, b)
        if a["blockers_failed"] or b["blockers_failed"]:
            return not a["blockers_failed"]
        sa = [a["per_lane"][v["id"]] or 0.0 for v in verifiers]
        sb = [b["per_lane"][v["id"]] or 0.0 for v in verifiers]
        return all(x >= y for x, y in zip(sa, sb)) and (any(x > y for x, y in zip(sa, sb))
                                                        or (not a["unmeasured"] and not b["unmeasured"]
                                                            and (open_checks(a) < open_checks(b) or nearer(a, b)
                                                                 or (all(x == y for x, y in zip(sa, sb))
                                                                     and warns_less(a, b)))))
    pairs = [[a["name"], b["name"]] for a in ranked for b in ranked if a is not b and better(a, b)]
    for rank, row in enumerate(ranked, 1):
        row["rank"] = rank
        del row["_order"]
    return {"schema": COMPARE_SCHEMA, "verifiers": [dict(v) for v in verifiers], "ranking": ranked, "pairs": pairs}


def json_of(raw: bytes, path: str, *, quiet: bool = False) -> Any:
    """A file's JSON; one that is not JSON is ``BAD_REQUEST`` naming it, or None when ``quiet`` (a report that does not
    parse counts as no report)."""
    try:
        return json.loads(raw)
    except (UnicodeDecodeError, ValueError):
        if quiet:
            return None
        raise RenderRefusal("BAD_REQUEST", f"{path[:255]} is not JSON") from None


def compare_request(body: Any) -> tuple[list[dict[str, Any]] | None, Mapping[str, Any] | None, list[dict[str, Any]]]:
    """``world_compare``'s body read: ``(verifiers or None, env {version?, path} or None, candidates)``. Exactly one
    of ``verifiers`` (the rubric inline) and ``env`` (a ``render.env.v1`` file of this world, whose verifiers rank).
    Each candidate is ``{name, world?, version?, reports: {verifier id: path}, spend_s?}``, at most ``COMPARE_MAX``."""
    if not isinstance(body, dict) or not set(body) <= {"scope", "verifiers", "env", "candidates"}:
        raise RenderRefusal("BAD_REQUEST", "the body is {scope?, verifiers | env: {version?, path}, candidates: [{name, "
                            "world?, version?, reports: {verifier id: path}, spend_s?}]}")
    if ("verifiers" in body) == ("env" in body):
        raise RenderRefusal("BAD_REQUEST", "name the rubric once: verifiers, or env (a render.env.v1 file of this world)")
    verifiers = body.get("verifiers")
    if verifiers is not None and (problems := rubric_problems(verifiers)):
        raise RenderRefusal("BAD_REQUEST", "; ".join(problems)[:500])
    env = body.get("env")
    if env is not None and (not isinstance(env, dict) or not set(env) <= {"version", "path"}
                            or not isinstance(env.get("path"), str) or not valid_path(env["path"])):
        raise RenderRefusal("BAD_REQUEST", "env is {version?, path} of a render.env.v1 file of this world")
    cands = body.get("candidates")
    if not isinstance(cands, list) or not 1 <= len(cands) <= COMPARE_MAX:
        raise RenderRefusal("BAD_REQUEST", f"candidates lists 1 to {COMPARE_MAX} versions to rank")
    names = set()
    for c in cands:
        if (not isinstance(c, dict) or not set(c) <= {"name", "world", "version", "reports", "spend_s"}
                or not isinstance(c.get("name"), str) or not 1 <= len(c["name"]) <= 63 or c["name"] in names
                or not isinstance(c.get("reports"), dict) or len(c["reports"]) > 32
                or not all(isinstance(p, str) and valid_path(p) for p in c["reports"].values())):
            raise RenderRefusal("BAD_REQUEST", "each candidate is {name (distinct), world?, version?, reports: "
                                "{verifier id: path of its metrics.json}, spend_s?}")
        names.add(c["name"])
    return verifiers, env, cands
