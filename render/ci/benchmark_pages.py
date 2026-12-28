"""Writes what ``ci/benchmark_run.py`` measured into the benchmark pages: a "Run in Render Box" section on each suite's page and one
table, ``results.md`` in the skill's folder, both from ``docs/benchmarks/runs.json``.

    python ci/benchmark_pages.py <folder of result files> --date YYYY-MM-DD --call <the hosted call, or where else it ran> [--version v]   adds or replaces those rows
    python ci/benchmark_pages.py                                                                    writes the pages again
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

PAGES = Path(__file__).resolve().parents[1] / "docs/benchmarks"
EXAMPLES = "render-box-benchmark-environments"
SUITES = PAGES.parents[1] / "skills" / EXAMPLES / "examples"
START, END = "<!-- runs: written by ci/benchmark_pages.py -->", "<!-- /runs -->"
KINDS = {"steps": "a scripted hand", "route": "the shortest way through the maze", "sampling": "a planner that tries plans in the simulator",
         "expert": "the scripted policy the suite itself ships",
         "policy": "a trained network that ships with MuJoCo Playground"}


def row(result: dict[str, Any], date: str, call: str, version: str) -> dict[str, Any]:
    """What is kept of one result file."""
    slug, _, task = result["suite"].partition(".")
    robot = result.get("robot") or {}
    keep = ("episodes", "successes", "success_rate", "success_interval_95", "mean_return", "mean_steps", "diverged", "also", "error")
    return {"suite": slug, "task": task, "date": date, "call": call, "render_box": version, "version": result.get("version"), "own_code": not result["env"].get("package"),
            "controller": result["controller"]["kind"], "distinct_starts": result["distinct_starts"], "horizon": result.get("horizon"),
            "threshold": result.get("threshold"), "robot": robot.get("ran"), "robot_model": robot.get("model") or robot.get("stands_for"),
            "shims": result.get("shims") or [], "differs": result["differs"], "first": result.get("first"), "fingerprint": result.get("fingerprint"),
            "runs": {name: {k: one[k] for k in keep if k in one} for name, one in result["runs"].items()}}


FIXED = "Every setting was fixed before the run, which used starts it was not chosen on."
ONE = "one fixed start, run again and again: it says little more than one run, and the settings were chosen on that same start"
BEFORE = "Settings were still being chosen while watching some of the scored starts, so a fresh set may go worse."


def counted(r: dict[str, Any]) -> bool:
    """The run came after the settings were fixed, on starts of its own: its result names its first start."""
    return bool(r.get("first"))


def alone(r: dict[str, Any]) -> bool:
    """A task that always starts the same: twenty runs of it are no twenty tries, so it gets no interval."""
    return r["distinct_starts"] == 1


def weak(r: dict[str, Any]) -> bool:
    """A check of ours that doing nothing or acting at random passes: it gets no success rate until it is repaired."""
    return not r["own_code"] and any(r["runs"][name].get("successes") for name in ("zero", "random"))


def _figure(one: dict[str, Any]) -> str:
    if "error" in one:
        return "did not run"
    also = "".join(f", {name} {value:.3g}" for name, value in one.get("also", {}).items())
    return f"{one['successes']} of {one['episodes']}" if "successes" in one else f"return {one['mean_return']:.4g}{also}"


def _line(r: dict[str, Any]) -> str:
    ours, still, chance = (_figure(r["runs"][name]) for name in ("controller", "zero", "random"))
    return " | ".join(("its check is too weak" if weak(r) else ours, still, chance))


def _name(r: dict[str, Any]) -> str:
    """Only the suite's own code goes by the task's bare name."""
    return r["task"].removeprefix("own-") if r["own_code"] else f"{r['task']} (our equivalent)"


def section(rows: list[dict[str, Any]]) -> str:
    """The suite's page: what ran, how it went and what is not as in the original."""
    out = [START, "## Run in Render Box", "",
           *(["The network below is learned; it reads the robot's speed and joints from the simulator, and the reward is ours, so its figure compares with no published one."] if {r["controller"] for r in rows} == {"policy"} else
             ["The controllers below are written or planned, not learned, and read the simulator's own state, so no figure here compares with a learned policy's."]),
           *([FIXED] if any(counted(r) and not alone(r) for r in rows) else []), *([f"{BEFORE} That holds for: {', '.join(_name(r) for r in rows if not counted(r))}."] if not all(map(counted, rows)) else []), "",
           "| Task | With a controller | Doing nothing | Random | Starts | Date |", "|---|---|---|---|---|---|"]
    out += [f"| {_name(r)} | {_line(r)} | {r['distinct_starts']} | {r['date']} |" for r in rows]
    for r in rows:
        ours = r["runs"]["controller"]
        said = [f"{KINDS.get(r['controller'], r['controller'])}, on {r['version']}, Render Box {r['render_box']}, " + (f"call `{r['call']}`" if r["call"].startswith("rc_") else r["call"])]
        if weak(r):
            said.append("no success rate: its check is too weak")
        elif "success_interval_95" in ours and alone(r):
            said.append(ONE)
        elif "success_interval_95" in ours:
            low, high = (round(100 * v) for v in ours["success_interval_95"])
            said.append(f"success {100 * ours['success_rate']:.0f}% (95% interval {low} to {high}%)")
        if r["threshold"] is not None:
            said.append(f"mean return {ours['mean_return']:.4g}; the suite itself calls the task solved at {r['threshold']:g}")
        if r["robot"] == "real":
            said.append(f"robot: the real `{r['robot_model']}` model")
        elif r["robot"] == "stand_in":
            said.append("robot: a stand-in of simple shapes")
        out += ["", f"**{_name(r)}**: " + "; ".join(said) + ".", ""]
        shims = [f"To load it on this machine: {'; '.join(r['shims'])}."] if r["shims"] else []
        out += [f"- {line}" for line in r["differs"] + shims]
        if told := r.get("published"):
            out.append(f"- Published: {told['figure']} ({told['source']})." + ("" if told["comparable"] else " Not measured the way ours is, so not to be compared."))
        out += [f"- What was seen: {r['seen']}."] if r.get("seen") else []
        chance = r["runs"]["random"]
        if chance.get("successes"):
            out.append(f"- Acting at random also succeeds in {_figure(chance)} runs{', by the check the suite itself ships' if r['own_code'] else ''}.")
        if chance.get("diverged"):
            out.append(f"- Acting at random broke the simulation in {chance['diverged']} of {chance['episodes']} runs; those count as failed.")
        still = r["runs"]["zero"]
        if _gainless(r):
            out.append(f"- No gain: doing nothing returns {still['mean_return']:.4g}, ours {ours['mean_return']:.4g}.")
    late = [_name(r) for r in rows if waits(r)]
    out += ["", f"To run it again: `ci/benchmark_run.py` on `examples/{rows[0]['suite']}/run.json` of the skill `{EXAMPLES}`."
            + (f" Not yet for {', '.join(late)}: that needs the next machine image." if late else ""), END]
    return "\n".join(out)


def waits(r: dict[str, Any]) -> bool:
    """The worker files of this tree cannot run it yet: they change only together with a new machine image, and a page may be there first."""
    held = SUITES / r["suite"] / "run.json"
    if not held.is_file():
        return False
    task = json.loads(held.read_text())["tasks"][r["task"]]
    worlds, kinds = ((PAGES.parents[1] / "worker" / name).read_text() for name in ("env_native.py", "env_controllers.py"))
    named = set(task["env"]) - {"package", "robosuite", "released", "options"}
    return any(f'"{key}"' not in worlds for key in named) or f'"{task["controller"]["kind"]}"' not in kinds


def _gainless(r: dict[str, Any]) -> bool:
    """Doing nothing does as well: by the check where there is one, and by the return."""
    ours, still = r["runs"]["controller"], r["runs"]["zero"]
    return "error" not in ours and "error" not in still and ours.get("successes", 0) <= still.get("successes", 0) and still["mean_return"] >= ours["mean_return"]


def _seen(r: dict[str, Any]) -> str:
    """What a reader of the row alone must know."""
    return "; ".join((["before the settings were fixed"] if not counted(r) else []) + (["one fixed start"] if alone(r) else []) + (["no gain over doing nothing"] if _gainless(r) else []) + ([f"**repeats {r['repeats']}**, no second result"] if r.get("repeats") else []) + ([r["seen"]] if r.get("seen") else []))


def _rows(rows: list[dict[str, Any]]) -> list[str]:
    out = ["| Suite | Task | Robot | Controller | With a controller | Doing nothing | Random | Mean return | Return doing nothing | Solved at | What was seen |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    where = os.path.relpath(PAGES, SUITES.parent)
    robots = {"real": "real model", "stand_in": "stand-in", "scene": "in the scene", None: "the suite's"}
    for r in rows:
        ours = r["runs"]["controller"]
        whose = "the suite's script" if r["controller"] == "expert" else r["controller"]
        plain = "error" not in ours and ("successes" not in ours or r["threshold"] is not None)     # beside a success rate a return misleads: success ends the episode
        out.append(f"| [{r['suite']}]({where}/{r['suite']}.md) | {_name(r)} | {robots[r['robot']]} | {whose} | {_line(r)} | "
                   f"{format(ours['mean_return'], '.4g') if plain else ''} | {format(r['runs']['zero']['mean_return'], '.4g') if plain else ''} | {'' if r['threshold'] is None else format(r['threshold'], 'g')} | {_seen(r)} |")
    return out


def table(rows: list[dict[str, Any]], reasons: dict[str, str], own_not: dict[str, str] | None = None) -> str:
    """The one overview: the suites' own code first, our equivalent tasks apart from it."""
    own, ours = [r for r in rows if r["own_code"]], [r for r in rows if not r["own_code"]]
    repeats = sorted({r["suite"] for r in ours if r.get("repeats")})
    pages = sorted({r["suite"] for r in own})
    makers = sorted({re.sub(r"^(\S+).*", r"\1", r["version"]).replace("_", "-") for r in own if r["version"]})
    rebuilt = sorted({r["suite"] for r in ours} - set(repeats))
    out = ["# Robot suites in Render Box: what ran and how it went", "",
           f"**{len(pages)} suites ran in their own code**, {len(own)} tasks, from {len(makers)} released packages: {', '.join(makers)}. One package can hold several suites: Fetch, the mazes, Franka Kitchen and Adroit are",
           f"pages of their own here and all come from gymnasium-robotics. For {len(rebuilt)} suites we rebuilt one task each on MuJoCo; that is **our equivalent**, not the suite.", "",
           "Each task ran over the same starts three times: with a controller, doing nothing, and acting at random. The Controller column says whose: `the suite's script` is the suite's own, every other is ours.",
           "Every setting was fixed and committed before the run, which used starts it was not chosen on; nothing was tuned afterwards. Rows marked \"one fixed start\" are the exception: their task always starts the same, so their runs count as one. The `first` start and a fingerprint of the settings stand in `docs/benchmarks/runs.json`.",
           *(["Rows marked \"before the settings were fixed\" are older: their settings were chosen while watching some of the scored starts, and they are to run again."] if not all(map(counted, rows)) else []), "",
           "**Do not compare these with published results.** The controllers are written or planned (`policy` alone is a trained network) and read the simulator's own state; a learned policy sees only pictures or",
           "sensors. Two things are measured alike: the Solved at column, Gymnasium's own mark on its own environment and reward, and Meta-World, whose own test asks its scripts for 80% of a task's goals.",
           "What else the authors publish stands on the suite's page.", "",
           "Beside a success rate the return is left out, because a success ends the episode and cuts the return short. **A return is not a gait.** A robot that falls can still be paid; the last column says what was seen.", "",
           "## The suite's own code", "", "The released package with its own robot, scene, starts, reward and check. Its file, version, licence and hash are in the suite's `run.json`, or it is part of Render Box.",
           "What was needed to load it on this machine, such as an empty module in place of a drawing library, is named on each suite's page. Where doing nothing or acting at random also succeeds, that is by the check the suite ships; we changed none.", "",
           *_rows(own), "", "## Our equivalent task", "", "One task of the suite written again by us: our scene, our reward and our check. A figure here must not be given under the suite's name alone.",
           f"Where doing nothing or acting at random also passes, our check is too weak and the task gets no success rate. {len(repeats)} rows repeat the package of another suite and add no result.", "", *_rows(ours)]
    out += ["", "## Did not run", "", "| Suite | Why |", "|---|---|"] + [f"| {slug} | {why} |" for slug, why in sorted(reasons.items())]
    if own_not:
        out += ["", "## Own code that could not run", "", "Tried or read for these runs, and left out for this reason. Some of these suites have a row of ours above.", "", "| Suite | Why |", "|---|---|"] + [f"| {slug} | {why} |" for slug, why in sorted(own_not.items())]
    return "\n".join(out) + "\n"


def described(rows: list[dict[str, Any]], examples: Path = SUITES) -> None:
    """What differs, what was seen and what the authors publish are words, not a measurement: they come from the suite's ``run.json`` as it reads now."""
    for r in rows:
        path = examples / r["suite"] / "run.json"
        if path.is_file():
            task = json.loads(path.read_text())["tasks"][r["task"]]
            r.update(differs=task["differs"], seen=task.get("seen", ""), repeats=task.get("repeats", ""))
            r.pop("published", None)
            if task.get("published"):
                r["published"] = task["published"]


def write(kept: dict[str, Any], pages: Path = PAGES, overview: Path = SUITES.parent / "results.md") -> list[str]:
    """Every page and the table from the kept rows; the pages it changed."""
    by: dict[str, list[dict[str, Any]]] = {}
    for r in kept["rows"]:
        by.setdefault(r["suite"], []).append(r)
    changed = []
    for slug, rows in by.items():
        page = pages / f"{slug}.md"
        text = re.sub(re.escape(START) + ".*?" + re.escape(END) + "\n\n?", "", page.read_text(), flags=re.S)
        text = text.replace("Written from the suite's files, not run.", "Written from the suite's files; what has run since is under Run in Render Box.")
        before = re.search(r"^## (Checks|Sources)$", text, flags=re.M)
        at = before.start() if before else len(text)
        new = text[:at] + section(rows) + "\n\n" + text[at:]
        if new != page.read_text():
            page.write_text(new)
            changed.append(slug)
    overview.write_text(table(kept["rows"], kept["did_not_run"], kept.get("own_code_not_run")))
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", type=Path, nargs="?")
    parser.add_argument("--date", default="")
    parser.add_argument("--call", default="")
    parser.add_argument("--version", default="")
    args = parser.parse_args(argv)
    store = PAGES / "runs.json"
    kept = json.loads(store.read_text()) if store.is_file() else {"kind": "render.benchmark_runs.v1", "rows": [], "did_not_run": {}}
    if args.results:
        if not (args.date and args.call and args.version):
            parser.error("results need --date, --call and --version")
        rows = {(r["suite"], r["task"]): r for r in kept["rows"]}
        for path in sorted(args.results.glob("*.json")):
            new = row(json.loads(path.read_text()), args.date, args.call, args.version)
            rows[new["suite"], new["task"]] = new
        kept["rows"] = [rows[key] for key in sorted(rows)]
    described(kept["rows"])
    store.write_text(json.dumps(kept, indent=1) + "\n")
    print("changed", ", ".join(write(kept)) or "nothing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
