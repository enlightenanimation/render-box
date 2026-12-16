"""The export adapter: finished env worlds and their rollouts become training data (Render Box expansion map, part 1
section 6). A reader only: it takes a world's files (``world_files`` reads, or an extracted ``world_export`` bundle)
as ``{path: bytes}`` and never sits in a call's path.

- ``verifiers_rows`` writes one dataset row per env for a verifiers environment (MIT): the brief as the prompt, the
  shown picture by hash, and the env's rubric (its ``measure.*`` verifiers, which a reward function calls through the
  public API, as ``openenv.RenderEnv.step`` does).
- ``sft_rows`` writes one JSONL row per rollout: input, program, output, score and ``licence.trainable``.
- ``preference_pairs`` pairs rollouts of one env by measured score margin, chosen above rejected.

Only what may train is exported. A rollout is skipped, with its reason, when its env is an eval env, the env or the
rollout breaks its record's rules (``harness``: a typed score, a claimed licence), ``licence.trainable`` is not true
as computed from the env's rows and the rollout's, or a program's bytes are not the ones its turn names. Every row
carries the set's canary and the env's ``-vN`` id. Standard library only; travels with the kit.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from typing import Any

from . import harness, inverse
from .canon import digest, sha256_bytes

EXPORT_SCHEMA = "render.export.v1"
#: A preference pair needs this much measured score between chosen and rejected.
PAIR_MARGIN = 0.1
_ENV = re.compile(r"envs/([^/]+)/env\.json")
_ROLLOUT = re.compile(r"rollouts/([^/]+)/([^/]+)/trajectory\.json")


def _load(files: Mapping[str, bytes], path: str) -> Any:
    try:
        return json.loads(files[path])
    except (KeyError, ValueError):
        return None


def envs_of(files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
    """The world's admitted envs by id; an env that breaks its rules is left out."""
    found = {}
    for path in sorted(files):
        match = _ENV.fullmatch(path)
        doc = _load(files, path) if match else None
        if isinstance(doc, dict) and doc.get("id") == match.group(1) and not harness.env_problems(doc):
            found[doc["id"]] = doc
    return found


def verifiers_rows(files: Mapping[str, bytes], *, splits: Iterable[str] = ("train",)) -> list[dict[str, Any]]:
    """One verifiers dataset row an env: ``{prompt, info, task}``. The reference never enters a row; the shown
    picture is named by hash, and the rubric by the env's verifiers and allowed ops."""
    keep = set(splits)
    rows = []
    for eid, env in envs_of(files).items():
        if env.get("split", "train") not in keep:
            continue
        rows.append({"prompt": [{"role": "user", "content": env["brief"]}], "task": env["family"],
                     "info": {"env_id": eid, "env_sha256": digest(env), "shown": env.get("shown") or [],
                              "allowed_ops": env["allowed_ops"], "verifiers": env["verifiers"],
                              "budget": env["budget"], "canary": env.get("canary"),
                              "trainable": env["licence"]["trainable"]}})
    return rows


def sft_rows(files: Mapping[str, bytes]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """``(rows, skipped)``: one row a trainable train-split rollout, and each skipped rollout's path and reason."""
    envs = envs_of(files)
    rows, skipped = [], []
    for path in sorted(files):
        match = _ROLLOUT.fullmatch(path)
        if not match:
            continue
        why, row = _row(files, path, match.group(1), envs)
        if why:
            skipped.append({"path": path, "why": why})
        else:
            rows.append(row)
    return rows, skipped


def _row(files: Mapping[str, bytes], path: str, eid: str, envs: Mapping[str, Mapping[str, Any]]
         ) -> tuple[str | None, dict[str, Any] | None]:
    env = envs.get(eid)
    if env is None:
        return f"no admitted env {eid} in the world", None
    if env.get("split", "train") != "train":
        return f"{eid} is an {env.get('split')} env: eval seeds never train", None
    doc = _load(files, path)
    problems = harness.trajectory_problems(doc, env)
    if problems:
        return f"the rollout breaks its rules: {problems[0]['message']} ({problems[0]['where']})", None
    rows_in = [*env["licence"]["spdx_in"], *(doc["licence"].get("spdx_in") or [])]
    trainable, reasons = harness.trainable(rows_in)
    if not trainable or doc["licence"]["trainable"] is not True:
        return f"licence.trainable is false: {reasons[0] if reasons else 'the rollout says so'}", None
    final = doc.get("final") or (doc["turns"][-1]["program"] if doc["turns"] else None)
    if not final:
        return "the rollout has no program", None
    text = files.get(final["path"])
    if text is None or sha256_bytes(text) != final["sha256"]:
        return f"{final['path']} is not the program its turn names", None
    turn = next((t for t in reversed(doc["turns"]) if t["program"]["sha256"] == final["sha256"]), {})
    for verifier in env["verifiers"]:   # a rule lane is recomputed from the program's own bytes, never trusted
        if verifier["op"] == inverse.RULE["op"] and doc["scores"]["total"] > 0:
            want = inverse.compactness(env["family"].partition(".")[0], text.decode(), env["program_cap"])
            if abs(float(doc["scores"]["per_lane"].get(verifier["id"], -1)) - want) > 1e-4:
                return f"the {verifier['id']} lane is not its program's ({want})", None
    return None, {
        "schema": EXPORT_SCHEMA, "env_id": eid, "env_sha256": doc["env_sha256"], "canary": env.get("canary"),
        "task": env["family"], "model": doc["model"],
        "input": {"brief": env["brief"], "shown": env.get("shown") or []},
        "program": text.decode(), "program_sha256": final["sha256"],
        "output": {"calls": turn.get("calls") or [], "report_sha256": turn.get("report_sha256")},
        "score": doc["scores"]["total"], "per_lane": doc["scores"]["per_lane"],
        "ending": "terminated" if doc["terminated"] else "truncated", "turns": len(doc["turns"]),
        "licence": {"trainable": True}, "trajectory_sha256": sha256_bytes(files[path]),
    }


def preference_pairs(rows: Iterable[Mapping[str, Any]], margin: float = PAIR_MARGIN) -> list[dict[str, Any]]:
    """Chosen and rejected rollouts of one env, picked by measured score: each rejected row is paired with the env's
    best row when the best leads it by at least ``margin``. A program twice (same hash) pairs once."""
    by_env: dict[str, list[Mapping[str, Any]]] = {}
    for row in rows:
        by_env.setdefault(row["env_id"], []).append(row)
    pairs = []
    for eid in sorted(by_env):
        seen, unique = set(), []
        for row in sorted(by_env[eid], key=lambda r: (-r["score"], r["program_sha256"])):
            if row["program_sha256"] not in seen:
                seen.add(row["program_sha256"])
                unique.append(row)
        best = unique[0] if unique else None
        for worse in unique[1:]:
            if best["score"] - worse["score"] >= margin:
                pairs.append({"schema": EXPORT_SCHEMA, "env_id": eid, "canary": best.get("canary"),
                              "prompt": best["input"], "chosen": best["program"], "rejected": worse["program"],
                              "chosen_score": best["score"], "rejected_score": worse["score"],
                              "margin": round(best["score"] - worse["score"], 4), "licence": {"trainable": True}})
    return pairs


def jsonl(rows: Iterable[Mapping[str, Any]]) -> str:
    """Rows as JSON lines, keys sorted, so the same export writes the same bytes."""
    return "".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in rows)
