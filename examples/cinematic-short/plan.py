"""Check the cinematic short's swarm plan against this engine, and price it in machine time before anyone runs it.

``python3 examples/cinematic-short/plan.py`` reads ``world/plan.json`` (``render.short_plan.v1``) beside it and the
engine's op table (``render/ops.py``, found beside ``examples/``), and prints each stage, each call's machine time
and the total. It exits 1 when the plan breaks a rule:

- every call of a ``ready`` stage names an op the table holds, with only that op's params, every required one, an
  allowed value for each enum, and every ``input`` param naming one of the call's inputs;
- every input is a file of the template (``world/``) or a file a call saves earlier in the same stage or in a stage
  it needs, so nothing reads a path no step writes;
- every saved path belongs to the stage's own branch (``owners.json``: ``<group>.<stage>``), so the merges never
  meet a ``PATH_NOT_OWNED``;
- a ``pending`` stage names in ``pending_on`` the ops it waits for, and the table does not hold one of them yet (when
  it does, the stage is ready to be written, and this check says so); a ready stage never needs a pending one except
  through ``optional_needs``;
- the stages have no cycle.

The price is each call's op estimate (``Estimate``: ``start_s`` plus ``run_s`` per unit), with the call's ``units``
in that estimate's unit, or the call's own ``estimate`` where the op's does not fit (a lit frame), plus each
``compare`` (one ``measure.visual`` call through ``world_render_diff``, after the clay keys are rendered again).
Machine time is not wall time: calls of one stage run side by side, and a warm machine skips most of a start.
Pending stages are priced too, as their declared calls, and listed apart.

Standard library only; ``--json`` prints the same as one JSON document.
"""
from __future__ import annotations

import importlib
import json
import sys
import types
from pathlib import Path
from typing import Any, Mapping

HERE = Path(__file__).resolve().parent
WORLD = HERE / "world"
SCHEMA = "render.short_plan.v1"
#: The studio kit's entry, one of the inputs ``kit.kit_inputs()`` adds to a call marked ``"kit": true``.
KIT_ENTRY = "studio_main.py"


def engine_module(name: str, render: Path | None = None) -> Any:
    """One of the engine's modules (``ops``, ``worldmerge``), imported as part of a package named for the engine so
    its relative imports resolve."""
    render = render or HERE.parents[1]
    package = "render_box_engine"
    if package not in sys.modules:
        module = types.ModuleType(package)
        module.__path__ = [str(render)]
        sys.modules[package] = module
    return importlib.import_module(f"{package}.{name}")


def engine_ops(render: Path | None = None) -> Any:
    return engine_module("ops", render)


def template_files(world: Path = WORLD) -> set[str]:
    return {p.relative_to(world).as_posix() for p in world.rglob("*") if p.is_file()}


def owner_of(path: str, owners: Mapping[str, Any]) -> str | None:
    """The branch ``owners.json`` gives ``path``, by the engine's own rule (``worldmerge.owner_of``: the first
    matching glob, ``*`` crossing folders), so this check and a branch's ``PATH_NOT_OWNED`` agree."""
    return engine_module("worldmerge").owner_of(path, engine_module("worldmerge").owners_of(json.dumps(owners).encode()))


def _saved(call: Mapping[str, Any]) -> list[str]:
    """The world paths a call saves; a folder (``out/frames/`` to ``render/clay/frames/``) stands for every file the
    plan reads under it."""
    return list(call.get("save", {}).values())


def _made(path: str, made: set[str]) -> bool:
    return path in made or any(m.endswith("/") and path.startswith(m) for m in made)


def order(stages: list[Mapping[str, Any]]) -> list[str]:
    ids = {s["id"]: s for s in stages}
    done: list[str] = []
    seen: set[str] = set()

    def visit(sid: str, trail: tuple[str, ...]) -> None:
        if sid in trail:
            raise ValueError(f"the stages need each other in a cycle: {' > '.join((*trail, sid))}")
        if sid in seen:
            return
        for need in (*ids[sid].get("needs", []), *ids[sid].get("optional_needs", [])):
            if need not in ids:
                raise ValueError(f"stage {sid} needs {need}, which the plan does not hold")
            visit(need, (*trail, sid))
        seen.add(sid)
        done.append(sid)
    for s in stages:
        visit(s["id"], ())
    return done


def check_call(ops: Any, call: Mapping[str, Any], where: str) -> list[str]:
    spec = ops.OPS.get(call["op"])
    if spec is None:
        return [f"{where}: op {call['op']} is not in this engine's table"]
    problems = []
    params, inputs = call.get("params") or {}, set(call.get("inputs") or [])
    if call.get("kit"):   # the studio kit's files go in beside the world's (render/studio/kit.py: kit_inputs)
        inputs.add(KIT_ENTRY)
    for key, value in params.items():
        rule = spec.params.get(key)
        if rule is None:
            problems.append(f"{where}: {call['op']} has no param {key}")
            continue
        if rule.kind == "input" and value not in inputs:
            problems.append(f"{where}: params.{key} {value!r} is not one of the call's inputs")
        if rule.kind == "enum" and rule.choices and value not in rule.choices:
            problems.append(f"{where}: params.{key} {value!r} is not one of {list(rule.choices)}")
    for key, rule in spec.params.items():
        if rule.required and key not in params:
            problems.append(f"{where}: {call['op']} needs params.{key}")
    return problems


def machine_s(ops: Any, call: Mapping[str, Any]) -> tuple[float, str]:
    """``(seconds, basis)`` for one call: its own estimate where it gives one, else its op's."""
    own = call.get("estimate")
    spec = ops.OPS.get(call["op"])
    start = spec.estimate.start_s if spec is not None and spec.estimate else 45.0
    if own:
        return start + own["run_s"] * call.get("units", 1), own["basis"]
    if spec is None or spec.estimate is None:
        return 0.0, "no estimate: the op is not in this engine yet"
    est = spec.estimate
    return est.start_s + est.run_s * call.get("units", 1), f"{est.run_s} s a {est.unit} ({est.basis})"


def check(plan: Mapping[str, Any], ops: Any, files: set[str], owners: Mapping[str, Any]) -> dict[str, Any]:
    """The plan's problems, the order it runs in, and its price."""
    problems: list[str] = []
    if plan.get("schema") != SCHEMA:
        problems.append(f"plan.json is {SCHEMA}")
    stages = plan.get("stages") or []
    try:
        run_order = order(stages)
    except ValueError as error:
        return {"problems": [str(error)], "order": [], "stages": [], "total_s": 0.0}
    by_id = {s["id"]: s for s in stages}
    makes: dict[str, set[str]] = {s["id"]: {p for c in s.get("calls", []) for p in _saved(c)} for s in stages}

    def upstream(sid: str, optional: bool) -> set[str]:
        out: set[str] = set()
        stage = by_id[sid]
        for need in (*stage.get("needs", []), *(stage.get("optional_needs", []) if optional else [])):
            out |= makes[need] | upstream(need, optional)
        return out

    priced = []
    total = pending_total = 0.0
    for sid in run_order:
        stage = by_id[sid]
        group = plan.get("group", "")
        branch = f"{group}.{sid}"
        pending = stage.get("status") == "pending"
        if pending:
            waits = stage.get("pending_on") or []
            if not waits:
                problems.append(f"stage {sid} is pending and names no op it waits for")
            landed = [op for op in waits if op in ops.OPS]
            if landed:
                problems.append(f"stage {sid} waits for {', '.join(landed)}, which this engine now holds: write it")
        elif stage.get("status") != "ready":
            problems.append(f"stage {sid} is ready or pending")
        for need in stage.get("needs", []):
            if by_id[need].get("status") == "pending" and not pending:
                problems.append(f"ready stage {sid} needs pending stage {need}: make it an optional need")
        made = set(files) | upstream(sid, optional=False)
        calls = []
        for call in stage.get("calls", []):
            where = f"{sid}.{call['id']}"
            if not pending:
                problems += check_call(ops, call, where)
                for name in call.get("inputs") or []:
                    if not _made(name, made):
                        problems.append(f"{where}: input {name} is neither a template file nor saved by an earlier step")
            for out, path in call.get("save", {}).items():
                if not out.startswith("out/"):
                    problems.append(f"{where}: saves {out}, which is not under out/")
                probe = path + "x" if path.endswith("/") else path
                if owner_of(probe, owners) != branch:
                    problems.append(f"{where}: {path} does not belong to {branch} in owners.json")
            made |= set(_saved(call))
            seconds, basis = machine_s(ops, call)
            calls.append({"id": call["id"], "op": call["op"], "units": call.get("units", 1),
                          "machine_s": round(seconds, 1), "basis": basis})
        stage_s = sum(c["machine_s"] for c in calls)
        if pending:
            pending_total += stage_s
        else:
            total += stage_s
        priced.append({"id": sid, "branch": branch, "status": stage.get("status"),
                       "pending_on": stage.get("pending_on", []), "machine_s": round(stage_s, 1), "calls": calls})
    for k, comp in enumerate(plan.get("compare") or []):
        if comp.get("after") not in by_id:
            problems.append(f"compare[{k}] runs after {comp.get('after')}, which the plan does not hold")
        rerender = next((c for s in stages for c in s.get("calls", []) if c["id"] == comp.get("rerender")), None)
        if rerender is None:
            problems.append(f"compare[{k}] renders again call {comp.get('rerender')}, which the plan does not hold")
            continue
        again, _ = machine_s(ops, rerender)
        diff, basis = machine_s(ops, {"op": "measure.visual", "units": comp.get("units", 1)})
        priced.append({"id": f"compare_{k + 1}", "branch": None, "status": "ready", "pending_on": [],
                       "machine_s": round(again + diff, 1),
                       "calls": [{"id": f"rerender_{rerender['id']}", "op": rerender["op"], "units": rerender.get("units", 1),
                                  "machine_s": round(again, 1), "basis": "the same call again on the promoted head"},
                                 {"id": "world_render_diff", "op": "measure.visual", "units": comp.get("units", 1),
                                  "machine_s": round(diff, 1), "basis": basis}]})
        total += again + diff
    return {"problems": problems, "order": run_order, "stages": priced, "total_s": round(total, 1),
            "pending_s": round(pending_total, 1)}


def main(argv: list[str]) -> int:
    plan = json.loads((WORLD / "plan.json").read_text())
    owners = json.loads((WORLD / "owners.json").read_text())
    result = check(plan, engine_ops(), template_files(), owners)
    if "--json" in argv:
        print(json.dumps(result, indent=1))
    else:
        for stage in result["stages"]:
            note = f"  pending on {', '.join(stage['pending_on'])}" if stage["status"] == "pending" else ""
            print(f"{stage['id']:<10} {stage['machine_s']:>8.0f} s{note}")
            for call in stage["calls"]:
                print(f"  {call['id']:<14} {call['op']:<18} {call['machine_s']:>7.0f} s")
        print(f"ready stages: {result['total_s']:.0f} machine-seconds ({result['total_s'] / 60:.1f} machine-minutes); "
              f"pending stages: {result['pending_s']:.0f} more once their ops land")
        for problem in result["problems"]:
            print("PROBLEM", problem)
    return 1 if result["problems"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
