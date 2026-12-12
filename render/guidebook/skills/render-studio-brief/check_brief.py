"""Deterministic checks for the brief stage (render-studio-brief): schema.brief and budget.sum.

Run it in sandbox.run (runtime python) from the film's world, or on your own machine:
    check_brief.py brief.json [--today YYYY-MM-DD]
It writes out/report.json in the studio.report.v1 envelope (kind "brief") and exits 0 on pass, 1 on fail.
Standard library only; runs on Python 3.11 and 3.12.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

THRESHOLDS = {"spoken_share_max_ceiling": 0.70, "lufs_range": [-24, -14], "true_peak_max_dbtp": -1,
              "cards_total_s_max": 8, "total_tolerance": 0.01, "reserve_share_min": 0.4, "price_age_days_max": 14,
              "shot_s_range": [3, 5]}
CONTENT_TYPES = ("short-vertical", "youtube-long", "short-drama", "documentary", "science-explainer", "advertisement")
ROUTES = ("A", "B", "C", "E", "2D")
OUTSIDE_ROUTES = ("B", "C")              # generators outside the image: each needs its own priced line
HUMAN_GATES = ("animatic", "mix", "grade-deliver")
REFUSED = re.compile(r"(^|[-_ ])(NC|ND|SA)([-_ ]|$)", re.I)
TYPES = {"schema": str, "title": str, "content_type": str, "variant": str, "logline_hint": str, "runtime_s": (int, float),
         "runtime_tolerance": (int, float), "fps": int, "frames": int, "resolution": list, "card_s": (int, float),
         "shot_cap": int, "routes_allowed": list, "spoken_share_max": (int, float), "audio": dict, "delivery": list,
         "budget": dict, "machine": dict, "voters": dict, "human_gates": list, "frames_are_film": dict,
         "assumptions": list, "approvals": list, "allowed_licences": list, "licence_ledger": list}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical(doc: object) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def row(cid: str, problems: list, limit: str) -> dict:
    return {"id": cid, "kind": "blocker", "status": "fail" if problems else "pass", "value": problems,
            "limit": limit, "where": [], "tool": "check_brief.py"}


def schema_problems(b: dict, today: dt.date) -> list[str]:
    p: list[str] = []
    for key, typ in TYPES.items():
        if key not in b:
            p.append(f"missing {key}")
        elif not isinstance(b[key], typ) or isinstance(b[key], bool):
            p.append(f"{key}: wrong type")
    if p:
        return p
    if b["schema"] != "studio.brief.v1":
        p.append("schema is not studio.brief.v1")
    if b["content_type"] not in CONTENT_TYPES:
        p.append(f"content_type {b['content_type']!r} not one of {list(CONTENT_TYPES)}")
    if b["variant"] not in ("3d", "2d"):
        p.append("variant is not 3d or 2d")
    if b["frames"] != round(b["runtime_s"] * b["fps"]) or abs(b["frames"] - b["runtime_s"] * b["fps"]) > 1e-6:
        p.append(f"frames {b['frames']} != runtime_s x fps {b['runtime_s'] * b['fps']}")
    story_s = b["runtime_s"] - b["card_s"]
    lo, hi = story_s / THRESHOLDS["shot_s_range"][1], story_s / THRESHOLDS["shot_s_range"][0]
    if not lo <= b["shot_cap"] <= hi:
        p.append(f"shot_cap {b['shot_cap']} outside {lo:.1f} to {hi:.1f}")
    if not 0 < b["spoken_share_max"] <= THRESHOLDS["spoken_share_max_ceiling"]:
        p.append("spoken_share_max outside (0, 0.70]")
    a = b["audio"]
    if not a.get("silent"):
        if a.get("sample_rate") != 48000:
            p.append("audio.sample_rate is not 48000")
        lufs = a.get("target_lufs")
        if not isinstance(lufs, (int, float)) or not THRESHOLDS["lufs_range"][0] <= lufs <= THRESHOLDS["lufs_range"][1]:
            p.append("audio.target_lufs outside -24 to -14")
        if not isinstance(a.get("true_peak_dbtp"), (int, float)) or a["true_peak_dbtp"] > THRESHOLDS["true_peak_max_dbtp"]:
            p.append("audio.true_peak_dbtp above -1")
        lra = a.get("lra")
        if not (isinstance(lra, list) and len(lra) == 2 and lra[0] < lra[1]):
            p.append("audio.lra is not [low, high] with low < high")
    bad_routes = [r for r in b["routes_allowed"] if r not in ROUTES]
    if bad_routes or not b["routes_allowed"]:
        p.append(f"routes_allowed must be a non-empty subset of {list(ROUTES)}: {bad_routes}")
    fams = b["voters"].get("families", [])
    if len(fams) != 3 or len(set(fams)) != 3:
        p.append("voters.families must hold 3 distinct names")
    missing_gates = [g for g in HUMAN_GATES if g not in b["human_gates"]]
    if missing_gates:
        p.append(f"human_gates missing {missing_gates}")
    f = b["frames_are_film"]
    if f.get("title_cards_max", 9) > 1 or f.get("credit_cards_max", 9) > 1:
        p.append("frames_are_film allows more than 1 title or 1 credit card")
    if f.get("cards_total_s_max", 99) > THRESHOLDS["cards_total_s_max"] or b["card_s"] > THRESHOLDS["cards_total_s_max"]:
        p.append("cards over 8 s")
    for lic in b["allowed_licences"]:
        if REFUSED.search(lic) or "GPL" in lic.upper():
            p.append(f"allowed_licences holds a refused licence {lic!r}")
    for i, item in enumerate(b["licence_ledger"]):
        lic = str(item.get("licence", ""))
        if not item.get("credit"):
            p.append(f"licence_ledger[{i}] has no credit")
        if "GPL" in lic.upper():
            if item.get("flag") != "separate program":
                p.append(f"licence_ledger[{i}] is GPL without flag 'separate program'")
        elif lic not in b["allowed_licences"]:
            p.append(f"licence_ledger[{i}] licence {lic!r} not in allowed_licences")
    checked = b["budget"].get("prices_checked_on")
    try:
        day = dt.date.fromisoformat(str(checked))
        age = (today - day).days
        if age < 0 or age > THRESHOLDS["price_age_days_max"]:
            p.append(f"prices_checked_on {checked} is {age} days old (0 to 14 allowed)")
    except ValueError:
        p.append(f"prices_checked_on {checked!r} is not an ISO date")
    return p


def budget_problems(b: dict) -> list[str]:
    p: list[str] = []
    bud = b.get("budget") if isinstance(b.get("budget"), dict) else {}
    lines = bud.get("lines", [])
    for i, ln in enumerate(lines):
        try:
            if abs(ln["unit_cost"] * ln["count"] - ln["total"]) > THRESHOLDS["total_tolerance"]:
                p.append(f"line {i} ({ln.get('item')}): total {ln['total']} != {ln['unit_cost']} x {ln['count']}")
            if ln.get("spent", 0) > 0 and ln.get("approved") is not True:
                p.append(f"line {i} ({ln.get('item')}): spent before approval")
        except (KeyError, TypeError):
            p.append(f"line {i}: needs numeric unit_cost, count and total")
    try:
        subtotal = sum(ln["total"] for ln in lines if ln.get("paid"))
        share, cap = bud["reserve_share"], bud["cap"]
        if share < THRESHOLDS["reserve_share_min"]:
            p.append(f"reserve_share {share} under 0.4")
        if subtotal * (1 + share) > cap + THRESHOLDS["total_tolerance"]:
            p.append(f"subtotal {subtotal:.2f} plus reserve {subtotal * share:.2f} over cap {cap}")
    except (KeyError, TypeError):
        p.append("budget needs cap, reserve_share and numeric totals")
    for route in OUTSIDE_ROUTES:
        if route in b.get("routes_allowed", []) and not any(ln.get("route") == route for ln in lines):
            p.append(f"route {route} allowed but no budget line has route {route}")
    if b.get("voters", {}).get("paid_approved") and not b.get("approvals"):
        p.append("voters.paid_approved is true with no recorded approval")
    return p


def run(path: Path, today: dt.date) -> dict:
    raw = path.read_bytes()
    try:
        brief = json.loads(raw)
        checks = [row("schema.brief", schema_problems(brief, today), "every rule in render-studio-brief"),
                  row("budget.sum", budget_problems(brief), "totals, reserve and cap, a line per outside route")]
    except (ValueError, AttributeError) as exc:
        checks = [row("schema.brief", [f"brief.json does not parse: {exc}"], "parses"),
                  row("budget.sum", ["not_measured"], "parses")]
    failed = [c["id"] for c in checks if c["status"] == "fail"]
    th = dict(THRESHOLDS, today=today.isoformat())
    return {"schema": "studio.report.v1", "kind": "brief", "inputs": {path.name: sha256_bytes(raw)},
            "code_digest": sha256_bytes(Path(__file__).read_bytes()), "thresholds": th,
            "thresholds_sha256": sha256_bytes(canonical(th)), "checks": checks, "blockers_failed": failed,
            "warnings_raised": [], "verdict": "fail" if failed else "pass"}


def main(argv: list[str]) -> int:
    if not argv or len(argv) not in (1, 3) or (len(argv) == 3 and argv[1] != "--today"):
        print(__doc__)
        return 2
    today = dt.date.fromisoformat(argv[2]) if len(argv) == 3 else dt.datetime.now(dt.timezone.utc).date()
    report = run(Path(argv[0]), today)
    Path("out").mkdir(exist_ok=True)
    Path("out/report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps({"verdict": report["verdict"], "blockers_failed": report["blockers_failed"]}))
    return 0 if report["verdict"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
