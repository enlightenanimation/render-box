"""``motion.spring``: follow-through for capes, straps, skirts, tails, hair and ears, as chains of links on springs.

A chain hangs from an anchor that the animation moves. Each link has a fixed length and a rest direction; every step
each node keeps its velocity (less ``damping``), falls with ``gravity``, is pulled toward its rest pose by
``stiffness``; the links are then relaxed toward their lengths, each pair of nodes sharing the correction, and last
every node is put at exactly its link's length from the node before it. So the chain lags when the anchor
starts, swings past when it stops and settles, and no link ever stretches. It is plain numpy on the frame clock, eight
steps a frame, and the same file always gives the same motion.

The input file (``render.spring_chains.v1``), in screen pixels with y down:

    {"schema": "render.spring_chains.v1", "fps": 24, "frames": 96, "gravity": [0, 980], "warmup": 1.0,
     "chains": [{"id": "cape", "anchor": [[f, x, y] or [f, x, y, rot], ...], "links": [60, 60, 50],
                 "rest_angle": 90, "rest"?: [90, 95, 100], "stiffness": 0.1, "damping": 0.6,
                 "parts"?: ["cape1", "cape2", "cape3"]}]}

``anchor`` keys are linear between frames and held past the ends; ``rot`` is the degrees the body carrying the anchor
is turned (clockwise on screen), which turns the rest pose with it. An angle is degrees clockwise on screen from
pointing right, so 90 hangs straight down. ``stiffness`` (0 to 1) is the share of the way to the rest pose a node moves
in a sixtieth of a second: 0 is a rope, 0.5 a stiff ear. ``damping`` (0 to 1) is the share of velocity lost a second.
``warmup`` seconds run before frame 0 with the anchor held at its first key, so the chain starts settled.

``out/spring.json`` (``render.spring_motion.v1``) holds every node of every chain each frame and each link's screen
angle. With ``parts`` (one puppet part a link, each the child of the one before), ``out/spring.curves.jsonl`` holds
``puppet.render``'s ``rot`` rows: each link's turn from its rest, less its parent link's (the first less the anchor's).
"""
from __future__ import annotations

import json
import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
SCHEMA, MOTION_SCHEMA = "render.spring_chains.v1", "render.spring_motion.v1"
MOST_CHAINS, MOST_LINKS, MOST_FRAMES, STEPS, RELAX = 32, 16, 7200, 8, 6
KNOWN = {"chains"}


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The inputs gave no result worth using."""


def wrap(degrees: float) -> float:
    """``degrees`` in -180 (exclusive) to 180."""
    return (degrees + 180.0) % 360.0 - 180.0 if (degrees + 180.0) % 360.0 else 180.0


def anchor_track(keys: Any, frames: int) -> Any:
    """The anchor's x, y and rot at every frame from its keys."""
    import numpy as np  # noqa: PLC0415

    rows = sorted((float(k[0]), float(k[1]), float(k[2]), float(k[3]) if len(k) > 3 else 0.0) for k in keys)
    at = np.arange(frames, dtype=np.float64)
    f = np.array([r[0] for r in rows])
    return np.stack([np.interp(at, f, np.array([r[i] for r in rows])) for i in (1, 2, 3)], axis=1)


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Every chain of ``spec`` simulated: the report ``out/spring.json`` holds."""
    import numpy as np  # noqa: PLC0415

    if spec.get("schema") != SCHEMA:
        raise Failure(f"the chains file's schema is not {SCHEMA}")
    fps, frames = float(spec.get("fps") or 24), int(spec.get("frames") or 0)
    chains = spec.get("chains")
    if not (1 <= fps <= 240 and 1 <= frames <= MOST_FRAMES and isinstance(chains, list) and 1 <= len(chains) <= MOST_CHAINS):
        raise Failure(f"the chains file needs fps 1 to 240, frames 1 to {MOST_FRAMES} and 1 to {MOST_CHAINS} chains")
    gravity = np.array([float(v) for v in (spec.get("gravity") or (0, 980))][:2])
    warmup = min(10.0, max(0.0, float(spec.get("warmup", 1.0))))
    dt = 1.0 / (fps * STEPS)
    done, seen = [], set()
    for chain in chains:
        name, links = str(chain.get("id") or ""), [float(v) for v in chain.get("links") or ()]
        keys = chain.get("anchor") or ()
        if not name or name in seen or not 1 <= len(links) <= MOST_LINKS or min(links) <= 0 or not keys \
                or any(len(k) not in (3, 4) for k in keys):
            raise Failure(f"chain {name or '?'} needs its own id, 1 to {MOST_LINKS} positive links and anchor keys [f, x, y] or [f, x, y, rot]")
        seen.add(name)
        rest = [float(v) for v in chain.get("rest") or [chain.get("rest_angle", 90.0)] * len(links)]
        parts = chain.get("parts")
        if len(rest) != len(links) or (parts is not None and len(parts) != len(links)):
            raise Failure(f"chain {name}: rest and parts each list one value a link")
        stiffness, damping = float(chain.get("stiffness", 0.1)), float(chain.get("damping", 0.6))
        if not (0 <= stiffness <= 1 and 0 <= damping <= 1):
            raise Failure(f"chain {name}: stiffness and damping are 0 to 1")
        pull = 1.0 - (1.0 - stiffness) ** (dt * 60.0)
        keep = (1.0 - damping) ** dt
        track = anchor_track(keys, frames)
        lengths = np.array(links)

        def pose(root: Any, turn: float, rest: list[float] = rest, lengths: Any = lengths) -> Any:
            nodes = [np.array(root, np.float64)]
            for angle, length in zip(rest, lengths, strict=True):
                a = math.radians(angle + turn)
                nodes.append(nodes[-1] + length * np.array([math.cos(a), math.sin(a)]))
            return np.array(nodes)

        def step(now: Any, before: Any, root: Any, turn: float, rest: list[float] = rest, lengths: Any = lengths,
                 pull: float = pull, keep: float = keep) -> tuple[Any, Any]:
            new = now + (now - before) * keep + gravity * dt * dt
            new[0] = root
            for i in range(1, len(new)):
                if pull > 0:
                    a = math.radians(rest[i - 1] + turn)
                    target = new[i - 1] + lengths[i - 1] * np.array([math.cos(a), math.sin(a)])
                    new[i] += (target - new[i]) * pull
            for _ in range(RELAX):
                for i in range(1, len(new)):
                    gap = new[i] - new[i - 1]
                    size = float(np.hypot(*gap))
                    if size > 1e-12:
                        fix = gap * (1.0 - lengths[i - 1] / size)
                        if i == 1:
                            new[i] -= fix
                        else:
                            new[i - 1] += fix * 0.5
                            new[i] -= fix * 0.5
            for i in range(1, len(new)):
                gap = new[i] - new[i - 1]
                size = float(np.hypot(*gap))
                gap = gap / size if size > 1e-12 else np.array([math.cos(math.radians(rest[i - 1])), math.sin(math.radians(rest[i - 1]))])
                new[i] = new[i - 1] + gap * lengths[i - 1]
            return new, now

        now = pose(track[0, :2], track[0, 2])
        before = now.copy()
        for _ in range(round(warmup * fps * STEPS)):
            now, before = step(now, before, track[0, :2], track[0, 2])
        nodes, angles, lag = [], [], 0.0
        for frame in range(frames):
            if frame:
                for sub in range(1, STEPS + 1):
                    mix = sub / STEPS
                    here = track[frame - 1] * (1 - mix) + track[frame] * mix
                    now, before = step(now, before, here[:2], here[2])
            gaps = np.diff(now, axis=0)
            nodes.append([[round(float(x), 3), round(float(y), 3)] for x, y in now])
            angles.append([round(math.degrees(math.atan2(float(g[1]), float(g[0]))), 3) for g in gaps])
            lag = max(lag, float(np.hypot(*(now[-1] - pose(track[frame, :2], track[frame, 2])[-1]))))
        final = np.array(nodes[-1])
        stretch = float(np.abs(np.hypot(*np.diff(final, axis=0).T) - lengths).max())
        tail = np.array(nodes[max(0, frames - max(2, int(fps // 4))):])
        done.append({"id": name, "links": links, "rest": rest, "stiffness": stiffness, "damping": damping,
                     "parts": list(parts) if parts else None, "nodes": nodes, "angles": angles,
                     "anchor_rot": [round(float(v), 3) for v in track[:, 2]],
                     "max_lag_px": round(lag, 2), "stretch_px": round(stretch, 4),
                     "settled": bool(np.ptp(tail[:, -1, :], axis=0).max() < 0.5)})
    return {"schema": MOTION_SCHEMA, "op": "motion.spring", "fps": fps, "frames": frames,
            "gravity": [float(gravity[0]), float(gravity[1])], "warmup": warmup, "steps_per_frame": STEPS, "chains": done}


def curve_rows(report: Mapping[str, Any]) -> list[dict[str, Any]]:
    """``puppet.render`` ``rot`` rows for every chain that names its parts."""
    rows = []
    for chain in report["chains"]:
        if not chain["parts"]:
            continue
        for frame, angles in enumerate(chain["angles"]):
            before = chain["anchor_rot"][frame]
            for part, angle, rest in zip(chain["parts"], angles, chain["rest"], strict=True):
                turn = wrap(angle - rest)
                rows.append({"part": part, "ch": "rot", "f": frame, "v": round(wrap(turn - before), 3)})
                before = turn
    return rows


def spring(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/spring.json`` and, when a chain names its parts, ``out/spring.curves.jsonl``."""
    try:
        import numpy  # noqa: F401, PLC0415
    except ImportError:
        raise Absent("this image lacks numpy") from None
    unknown = sorted(set(params) - KNOWN)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not a setting of motion.spring")
    name = str(params.get("chains") or "")
    try:
        spec = json.loads(Path(name).read_text())
    except (OSError, ValueError):
        raise Failure(f"{name} is not a JSON file") from None
    if not isinstance(spec, dict):
        raise Failure(f"{name} is not a {SCHEMA} object")
    try:
        report = simulate(spec)
    except (TypeError, ValueError, IndexError, AttributeError) as error:
        raise Failure(f"{name} is not a {SCHEMA} file: {error}") from None
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "spring.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")
    rows = curve_rows(report)
    if rows:
        (OUT / "spring.curves.jsonl").write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows))
    return {"schema": MOTION_SCHEMA, "op": "motion.spring", "frames": report["frames"], "fps": report["fps"],
            "curves": "out/spring.curves.jsonl" if rows else None,
            "chains": [{k: c[k] for k in ("id", "max_lag_px", "stretch_px", "settled")} for c in report["chains"]]}
