"""An OpenEnv-compatible env over one ``render.env.v1`` of the inverse-render set (``studio/inverse.py``): ``reset``,
``step`` and ``state``, with the Gymnasium split of ``terminated`` (the render matched) and ``truncated`` (the env's
call budget is spent), and the rollout it leaves as a ``render.trajectory.v1`` (``trajectory``).

Render Box expansion map, part 1 section 6: a step renders the action's program in one call and grades it in a fresh
``measure.visual`` call, never inside the agent's own session; a program the rules refuse makes no call and scores 0.
The reward is the report's own computed score. ``render`` and ``measure`` are the caller's (the public API, or fakes
in tests), so this module sits outside the engine and holds no key. An OpenEnv server wraps it as its environment:
its ``reset``/``step``/``state`` answers are this class's dictionaries.

Standard library only; travels with the kit.
"""
from __future__ import annotations

import itertools
from collections.abc import Mapping
from typing import Any

from . import harness, inverse
from .canon import digest, sha256_bytes

#: A render whose likeness reaches this ends the episode as solved (``terminated``).
DONE_AT = 0.99
_episodes = itertools.count(1)


class RenderEnv:
    """One env's episodes. ``model`` is ``{family, id, sampling?}``; ``model_licence`` the licence row of what the
    model writes (``{subject, kind: output, spdx | terms_allow_training}``), which joins the env's rows when
    ``licence.trainable`` is computed."""

    def __init__(self, env: Mapping[str, Any], target: bytes, *, render: inverse.Render, measure: inverse.Measure,
                 model: Mapping[str, Any], model_licence: Mapping[str, Any], done_at: float = DONE_AT) -> None:
        problems = harness.env_problems(env)
        if problems:
            raise ValueError(f"the env is not admitted: {problems[0]['message']} ({problems[0]['where']})")
        if sha256_bytes(target) != env["reference"]["files"][0]["sha256"]:
            raise ValueError("the target's bytes are not the env's reference")
        self.env, self.target, self.render, self.measure = dict(env), target, render, measure
        self.family = env["family"].partition(".")[0]
        self.model, self.model_licence, self.done_at = dict(model), dict(model_licence), done_at
        self.programs: dict[str, str] = {}
        self._fresh()

    def _fresh(self) -> None:
        self.episode = f"e{next(_episodes):05d}"
        self.turns: list[dict[str, Any]] = []
        self.calls = 0
        self.machine_s = 0.0
        self.last: dict[str, Any] | None = None
        self.ended: str | None = None

    def _observation(self, **extra: Any) -> dict[str, Any]:
        return {"brief": self.env["brief"], "shown": self.env["shown"], "turn": len(self.turns),
                "calls_left": self.env["budget"]["calls"] - self.calls, **extra}

    def reset(self, seed: int | None = None) -> dict[str, Any]:
        """A new episode. The seed is the env's own: a rollout is reproducible from the env and the model's
        sampling, and another seed is refused rather than silently ignored."""
        if seed is not None and seed != self.env["seed"]:
            raise ValueError(f"this env's seed is {self.env['seed']}")
        self._fresh()
        return {"observation": self._observation(), "reward": 0.0, "done": False, "terminated": False,
                "truncated": False, "info": {"env_id": self.env["id"], "episode": self.episode}}

    @property
    def state(self) -> dict[str, Any]:
        return {"env_id": self.env["id"], "episode": self.episode, "turn": len(self.turns), "calls": self.calls,
                "machine_s": round(self.machine_s, 3), "last_score": (self.last or {}).get("score"),
                "ended": self.ended}

    def step(self, action: Mapping[str, Any]) -> dict[str, Any]:
        """One program: ``{program}``. Refused programs make no call; a rendered one costs one render and one
        measure call against the env's budget."""
        if self.ended:
            raise RuntimeError(f"the episode ended ({self.ended}): reset first")
        program = action.get("program") if isinstance(action, Mapping) else None
        scored = inverse.score_program(self.family, program, self.target, render=self.render, measure=self.measure,
                                       cap=self.env.get("program_cap"))
        text = program if isinstance(program, str) else ""
        sha = sha256_bytes(text.encode())
        self.programs[sha] = text
        if scored["calls"]:
            self.calls += 1
            self.machine_s += scored["machine_s"]
            self.last = scored
        report = scored["report"]
        critique = (f"refused: {'; '.join(scored['problems'])}" if scored["problems"] else
                    f"likeness {scored['score']}" + (f"; failed {', '.join(report.get('blockers_failed') or [])}"
                                                    if report and report.get("blockers_failed") else ""))
        path = f"rollouts/{self.env['id']}/{self.episode}/turn-{len(self.turns) + 1}.{inverse.EXTENSION[self.family]}"
        self.turns.append({"program": {"path": path, "sha256": sha, "world_version": None},
                           "calls": [c for c in scored["calls"] if c], "report_sha256": digest(report) if report else None,
                           "critique": critique, "score": scored["score"], "per_lane": scored["per_lane"],
                           "blockers_failed": scored["blockers_failed"]})
        terminated = bool(scored["calls"]) and scored["score"] >= self.done_at
        truncated = not terminated and self.calls >= self.env["budget"]["calls"]
        if terminated or truncated:
            self.ended = "solved" if terminated else "call budget spent"
        return {"observation": self._observation(critique=critique, score=scored["score"]),
                "reward": scored["score"], "done": terminated or truncated, "terminated": terminated,
                "truncated": truncated, "info": {"env_id": self.env["id"], "episode": self.episode,
                                                 "refused": scored["problems"], "calls": self.calls}}

    def trajectory(self, *, end: str | None = None) -> dict[str, Any]:
        """The episode as ``render.trajectory.v1``. The final program is the last turn's; its score is the rollout's.
        An episode still open is closed as ``truncated`` with ``end`` (say, the model stopped)."""
        ended = self.ended or end
        if not ended:
            raise ValueError("the episode is open: name why it ends (end=...)")
        final = self.turns[-1] if self.turns else None
        lanes = inverse.lanes_of(final["per_lane"] if final and final["calls"] else {}, self.env["verifiers"])
        report = (self.last or {}).get("report") or {}
        rows = [*self.env["licence"]["spdx_in"], self.model_licence]
        trainable = harness.trainable(rows)[0]
        doc = {
            "schema": harness.TRAJECTORY_SCHEMA, "env_id": self.env["id"], "env_sha256": digest(self.env),
            "model": self.model,
            "turns": [{k: t[k] for k in ("program", "calls", "report_sha256", "critique")} for t in self.turns],
            "final": final["program"] if final else None,
            "scores": {"per_lane": lanes["per_lane"], "blockers_failed": lanes["blockers_failed"],
                       "total": lanes["total"] if final and final["calls"] else 0.0,
                       "failure_codes": list(report.get("blockers_failed") or [])},
            "replay": None,
            "cost": {"machine_s": round(self.machine_s, 3), "quote_ids": []},
            "terminated": ended == "solved", "truncated": ended != "solved", "reason": ended,
            "licence": {"spdx_in": [self.model_licence], "trainable": trainable},
        }
        problems = harness.trajectory_problems(doc, self.env)
        if problems:
            raise ValueError(f"the rollout breaks its record's rules: {problems[0]['message']} ({problems[0]['where']})")
        return doc

    def rollout_files(self, end: str | None = None) -> dict[str, bytes]:
        """The rollout's world files: every turn's program and the trajectory, for a fork of the env's world."""
        doc = self.trajectory(end=end)
        files = {t["program"]["path"]: self.programs[t["program"]["sha256"]].encode() for t in self.turns}
        files[f"rollouts/{self.env['id']}/{self.episode}/trajectory.json"] = inverse._json(doc)
        return files
