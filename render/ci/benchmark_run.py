"""Runs known robot benchmarks as data: ``run.json`` beside each package says what runs, and one program runs them all.

``run.json`` (``render.benchmark_run.v1``) holds ``tasks``, by name; each has ``env`` (``{"package": true}``, the folder's own ``env/`` and ``hidden/``;
``{"gymnasium": id}`` or ``{"robosuite": task, "options": {..}}``, the suite's own code), ``controller`` (a kind of
``worker/env_controllers.py``), ``episodes`` (how many starts), ``first`` (the seed of the first; a package then draws a new list from its own
``reset.json`` with it, so a run counts on starts no setting was chosen on; without it the frozen list runs), ``one_start`` (the suite always starts alike), ``view`` (the picture's camera), ``differs`` (what is not as in the original) and
``published`` (a figure of the suite with its source, and whether it may be compared). ``fingerprint`` covers all that decides a run, not the words. Three controllers run over the
same starts: the file's own, ``zero`` and ``random``; the last two show that the check does not pass by itself. A package goes through
``env.rollout``'s own code, a native environment through the same loop here.

    python ci/benchmark_run.py <examples folder> <out folder> [slug | slug/task ...] [--episodes N] [--workers N] [--films]

Writes ``<slug>.<task>.json`` (``render.benchmark_result.v1``: success rate with its Wilson interval, returns, distinct starts, versions),
with ``--films``, ``<slug>.<task>.jpg`` (four moments of the first start) and ``.mp4``. Runs in the image's MuJoCo
interpreter; episodes run side by side, one process each.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing
import os
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
import zipfile
from pathlib import Path
from typing import Any

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "worker"), str(Path(__file__).resolve().parent)]      # the jobs find both by name
KIND, RESULT = "render.benchmark_run.v1", "render.benchmark_result.v1"
CONTROLS = ("controller", "zero", "random")


def fingerprint(spec: dict[str, Any], root: Path) -> str:
    """One hash of all that decides a run: the environment, the controller, the starts, and a package's own files or the released ones'.
    A setting changed after the run no longer fits the hash its result carries."""
    held: dict[str, Any] = {key: spec.get(key) for key in ("controller", "episodes", "first", "metric", "one_start")}
    held["env"] = {k: v for k, v in spec["env"].items() if k not in ("packages", "folder")}
    held["released"] = [row["sha256"] for row in spec["env"].get("packages", [])]
    if spec["env"].get("package"):
        held["files"] = {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                         for part in ("env", "hidden") for path in sorted((root / part).rglob("*")) if path.is_file() and path.name != "README.md"}
    return hashlib.sha256(json.dumps(held, sort_keys=True).encode()).hexdigest()


def fresh(root: Path, count: int, seed: int, into: Path) -> Path:
    """A copy of the package whose list of starts is drawn anew from ``seed``."""
    import numpy as np  # noqa: PLC0415
    import rbenv  # noqa: PLC0415

    shutil.copytree(root, into, ignore=shutil.ignore_patterns("episodes.json", "episodes.npz"))
    np.savez(into / "hidden/episodes.npz", **rbenv.episodes(into, count, seed))
    return into


def _native(env: dict[str, Any]) -> Any:
    if env.get("folder"):
        sys.path.insert(0, env["folder"])           # the released packages of this suite before the machine's own
    import env_native  # noqa: PLC0415 - its stand-ins belong in this worker process only
    import mujoco  # noqa: PLC0415

    for row in env.get("packages", []):
        if row["name"] == "mujoco" and mujoco.__version__ != row["version"]:
            raise RuntimeError(f"the run names MuJoCo {row['version']} and {mujoco.__version__} was loaded")
    if "robosuite" not in env and not any(f'"{key}"' in Path(env_native.__file__).read_text() for key in env if key not in ("released", "packages", "folder", "options")):
        raise RuntimeError(f"this machine's worker/env_native.py is older than the run file: it does not know {', '.join(sorted(set(env) - {'released', 'packages', 'folder', 'options'}))}")
    return env_native.world(env)


def unpack(rows: list[dict[str, Any]], packages: Path, into: Path) -> Path:
    """The released files a run names (name, version, licence, url, sha256, bytes), each proved by its hash, in one folder of their own.
    ``into`` puts a repository's archive, without its outer folder, where the suite looks for it. ``wheel`` names what was built from a
    released source that has no build for this Python: the source is proved, and the wheel must lie beside it."""
    folder = into / hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()[:16]
    if folder.is_dir():
        return folder
    opened = []
    for row in rows:
        path = packages / row["url"].rsplit("/", 1)[1]
        if not path.is_file():
            raise SystemExit(f"{row['name']} {row['version']} is not in {packages}: give {row['url']} to the call as an input")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise SystemExit(f"{path.name} is not the file the run names: its hash differs")
        if row.get("wheel"):
            source, path = path.name, packages / row["wheel"]
            if not path.is_file():
                raise SystemExit(f"{row['name']} {row['version']} has no released build for this Python: put {path.name} beside {source}, built with `pip wheel --no-deps {source}`")
        opened.append((row, path))
    part = Path(tempfile.mkdtemp(prefix="part-", dir=_made(into)))     # a folder under its own name is a whole one
    for row, path in opened:
        with zipfile.ZipFile(path) as files:
            for entry in files.infolist():
                if row.get("into"):
                    entry.filename = f"{row['into']}/{entry.filename.partition('/')[2]}"
                files.extract(entry, part)
    part.rename(folder)
    return folder


def _made(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _play(env: dict[str, Any], doc: dict[str, Any], rows: list[int], record: bool, view: dict[str, Any]) -> dict[str, Any]:
    """The native loop: the same order of calls as ``env.rollout``'s."""
    world = _native(env)                            # first: what is imported before it takes the machine's MuJoCo, not the run's
    import env_controllers  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    out: dict[str, Any] = {"success": [], "returns": [], "steps": [], "diverged": [], "states": [], "version": world.version,
                           "shims": world.shims + [f"{row['name']}: built from its released source" for row in env.get("packages", []) if row.get("wheel")],
                           "threshold": world.threshold, "horizon": world.horizon, "also": []}
    for row in rows:
        world.reset(row)
        control = env_controllers.build(doc, world)
        control.reset(row)
        path = []
        for t in range(world.horizon):
            _, ended = world.step(control.act(t))
            if record and world.data is not None:
                path.append(np.array(world.data.qpos))
            if ended:
                break
        finite = not getattr(world, "broke", False) and (world.data is None or bool(np.all(np.isfinite(world.data.qpos))))
        for key, value in (("success", world.success()), ("returns", world.total), ("steps", t + 1), ("diverged", not finite), ("states", path), ("also", dict(getattr(world, "also", {})))):
            out[key].append(value)
    if record and world.data is not None and path:
        _draw(world.model, out["states"][0], record_to=Path("film"), fps=1 / world.control_s, prepare=lambda: world.reset(rows[0]), live=lambda: (world.model, world.data), view=view)
    del out["states"]
    return out


def _package(root: Path, doc: dict[str, Any], rows: list[int], record: bool, view: dict[str, Any]) -> dict[str, Any]:
    """``env.rollout``'s own code on the folder's package."""
    import env_rollout  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    with zipfile.ZipFile("package.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
        for part in ("env", "hidden"):
            for path in sorted((root / part).rglob("*")):
                if path.is_file():
                    bundle.write(path, path.relative_to(root).as_posix())
    Path("policy.json").write_text(json.dumps(doc))
    env_rollout.rollout({"package": "package.zip", "policy": "policy.json", "episodes": rows, "record": "states" if record else "none"}, {})
    report, columns = json.loads(Path("out/report.json").read_text()), np.load("out/rollouts.npz")
    if record:
        import rbenv  # noqa: PLC0415

        core = rbenv.Core(root)
        core.reset(episode=rows[0])
        states = columns["states"][0]
        states = states[np.isfinite(states[:, 0])][:, :core.model.nq]
        _draw(core.model, states, record_to=Path("film"), fps=core.env["control_hz"], prepare=lambda: core.reset(episode=rows[0]), live=lambda: (core.model, core.data), view=view)
    return {"success": columns["success"].tolist(), "returns": columns["returns"].tolist(), "steps": columns["steps"].tolist(),
            "diverged": columns["diverged"].tolist(), "version": f"rbenv, MuJoCo {report['mujoco']}", "robot": report["robot_model"],
            "horizon": report["horizon"], "shims": [], "threshold": None}


def _draw(model: Any, states: Any, record_to: Path, fps: float, prepare: Any, live: Any, view: dict[str, Any]) -> None:
    """Four moments side by side and a clip, by MuJoCo's own renderer; the camera follows what moves. ``view``: ``azimuth`` and
    ``elevation`` of that camera, ``lookat`` and ``distance`` for one that stands still, or ``camera``, one of the scene's own; ``groups``, the geom groups drawn."""
    import mujoco  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    record_to.mkdir(exist_ok=True)
    prepare()
    model, data = live()
    wide, high = 640, 480
    model.vis.global_.offwidth, model.vis.global_.offheight = max(model.vis.global_.offwidth, wide), max(model.vis.global_.offheight, high)
    camera = mujoco.MjvCamera()
    moving = [b for b in range(1, model.nbody) if model.body_weldid[b] != 0]
    seen = []
    for state in (states[0], states[len(states) // 2], states[-1]):
        data.qpos[:] = state
        mujoco.mj_forward(model, data)
        seen.append(data.xpos[moving].copy())
    middle, spans = [np.median(s, axis=0) for s in seen], [np.linalg.norm(s.max(axis=0) - s.min(axis=0)) for s in seen]
    travel = float(np.linalg.norm(middle[-1] - middle[0]))
    follow = travel > 1.5 * max(spans)
    camera.lookat[:] = np.mean(middle, axis=0)
    camera.distance = 1.9 * max(max(spans), 0.35)
    camera.azimuth, camera.elevation = view.get("azimuth", 130), view.get("elevation", -22)
    if "lookat" in view:                                             # a camera that stands still
        camera.lookat[:], camera.distance, follow = view["lookat"], view["distance"], False
    if "camera" in view:                                             # by number: the renderer's look-up by name fails on env_native's plain enums
        camera.type = mujoco.mjtCamera.mjCAMERA_FIXED
        camera.fixedcamid, follow = mujoco.mj_name2id(model, int(mujoco.mjtObj.mjOBJ_CAMERA), view["camera"]), False
        if camera.fixedcamid < 0:
            raise ValueError(f"the scene holds no camera {view['camera']!r}")
    drawn = mujoco.MjvOption()
    if "groups" in view:
        drawn.geomgroup[:] = [k in view["groups"] for k in range(len(drawn.geomgroup))]
    every = max(1, round(fps / 25))
    frames = list(range(0, len(states), every))[:750]
    stills = set(np.linspace(0, len(frames) - 1, 4).round().astype(int).tolist())
    pictures = []
    with mujoco.Renderer(model, high, wide) as renderer:
        for k, at in enumerate(frames):
            data.qpos[:] = states[at]
            mujoco.mj_forward(model, data)
            if follow:
                camera.lookat[:] = np.median(data.xpos[moving], axis=0)
            renderer.update_scene(data, camera, drawn)
            image = Image.fromarray(renderer.render())
            image.save(record_to / f"{k:05d}.jpg", quality=92)
            if k in stills:
                pictures.append(image)
    sheet = Image.new("RGB", (wide * len(pictures), high))
    for k, image in enumerate(pictures):
        sheet.paste(image, (k * wide, 0))
    sheet.save("sheet.jpg", quality=88)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", f"{fps / every:.3f}", "-i", str(record_to / "%05d.jpg"), "-c:v", "libx264", "-crf", "23",
                    "-pix_fmt", "yuv420p", "film.mp4"], check=False)


def _job(job: tuple[str, str, str, dict[str, Any], list[int], bool, str]) -> dict[str, Any]:
    slug, root, name, spec, rows, record, keep = job
    started, home = time.time(), os.getcwd()
    doc = spec["controller"] if name == "controller" else {"kind": name}
    with tempfile.TemporaryDirectory(prefix="bench-") as folder:
        os.chdir(folder)
        try:
            out = _package(Path(root), doc, rows, record, spec.get("view", {})) if spec["env"].get("package") else _play(spec["env"], doc, rows, record, spec.get("view", {}))
            for made, ending in (("sheet.jpg", "jpg"), ("film.mp4", "mp4")):
                if record and Path(made).is_file():
                    shutil.copy(made, Path(keep) / f"{slug}.{ending}")
        except Exception as error:  # noqa: BLE001 - a suite that cannot run is a result with its reason
            out = {"error": f"{type(error).__name__}: {error}"[:400], "trace": traceback.format_exc()[-1200:]}
        finally:
            os.chdir(home)
    return {"slug": slug, "name": name, "rows": rows, "wall_s": round(time.time() - started, 1), **out}


def _starts(root: Path, spec: dict[str, Any], wanted: int) -> tuple[list[int], int]:
    """The rows to run, and how many of them differ: a suite with one fixed start has one, whatever the count."""
    if not spec["env"].get("package"):
        first = int(spec.get("first", 0))
        return list(range(first, first + wanted)), 1 if spec.get("one_start") else wanted
    import numpy as np  # noqa: PLC0415

    frozen = root / "hidden/episodes.json"
    table = json.loads(frozen.read_text()) if frozen.is_file() else {k: v.tolist() for k, v in np.load(root / "hidden/episodes.npz").items()}
    count = min(wanted, len(table["states"]))
    distinct = {json.dumps([np.round(column[k], 6).tolist() for column in table.values()]) for k in range(count)}
    return list(range(count)), len(distinct)


def summary(slug: str, spec: dict[str, Any], distinct: int, jobs: list[dict[str, Any]]) -> dict[str, Any]:
    """The result file of one suite, from its jobs."""
    from env_rollout import wilson  # noqa: PLC0415

    out: dict[str, Any] = {"kind": RESULT, "suite": slug, "env": spec["env"], "controller": spec["controller"], "differs": spec.get("differs", []),
                           "published": spec.get("published"), "fingerprint": spec["fingerprint"], "first": int(spec.get("first", 0)),
                           "distinct_starts": distinct, "runs": {}}
    for name in CONTROLS:
        mine = sorted((j for j in jobs if j["name"] == name), key=lambda j: j["rows"][0])
        failed = [j for j in mine if "error" in j]
        if failed or not mine:
            out["runs"][name] = {"error": failed[0]["error"] if failed else "nothing ran", "trace": failed[0]["trace"] if failed else ""}
            continue
        joined = {key: [v for j in mine for v in j[key]] for key in ("success", "returns", "steps", "diverged")}
        n = len(joined["returns"])
        checked = all(v is not None for v in joined["success"]) and (not spec["env"].get("package") or spec.get("metric") != "mean_return")
        run: dict[str, Any] = {"episodes": n, "mean_return": sum(joined["returns"]) / n, "returns": [round(v, 4) for v in joined["returns"]],
                               "mean_steps": sum(joined["steps"]) / n, "diverged": sum(map(bool, joined["diverged"])), "compute_s": round(sum(j["wall_s"] for j in mine), 1)}
        also = [row for j in mine for row in j.get("also", [])]
        if also and also[0]:
            run["also"] = {key: sum(row[key] for row in also) / n for key in also[0]}
        if checked:
            wins = sum(map(bool, joined["success"]))
            run.update(successes=wins, success_rate=wins / n, success_interval_95=[round(v, 4) for v in wilson(wins, n)])
        out["runs"][name] = run
        for key in ("version", "shims", "threshold", "horizon", "robot"):
            if key in mine[0]:
                out[key] = mine[0][key]
    main = out["runs"]["controller"]
    out["ran"] = "error" not in main and not main["diverged"]
    return out


def read(examples: Path, suites: list[str]) -> list[tuple[str, Path, dict[str, Any]]]:
    """``(<slug>.<task>, folder, task)`` for the suites or ``slug/task`` names asked for; every ``run.json`` when none is."""
    found = []
    for asked in suites or sorted(p.parent.name for p in examples.glob("*/run.json")):
        slug, _, only = asked.partition("/")
        doc = json.loads((examples / slug / "run.json").read_text())
        if doc.get("kind") != KIND or not doc.get("tasks"):
            raise SystemExit(f"{slug}/run.json is not {KIND} with tasks")
        if only and only not in doc["tasks"]:
            raise SystemExit(f"{slug}/run.json holds no task {only}: {', '.join(doc['tasks'])}")
        for task in doc["tasks"].values():
            if task["env"].get("released"):
                task["env"]["packages"] = doc["packages"]
            task["fingerprint"] = fingerprint(task, examples / slug)
        found += [(f"{slug}.{name}", (examples / slug).resolve(), task) for name, task in doc["tasks"].items() if only in ("", name)]
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("examples", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("suites", nargs="*")
    parser.add_argument("--episodes", type=int, default=0)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--films", action="store_true")
    parser.add_argument("--packages", type=Path, default=Path("in/pkg"), help="the folder with the released files the runs name")
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    specs, distinct, queue = {}, {}, []
    drawn = Path(tempfile.mkdtemp(prefix="starts-"))
    for slug, root, spec in read(args.examples, args.suites):
        specs[slug] = spec
        if spec["env"].get("packages"):
            spec = {**spec, "env": {**spec["env"], "folder": str(unpack(spec["env"]["packages"], args.packages, Path(tempfile.gettempdir()) / "suite-packages").resolve())}}
        if spec["env"].get("package") and "first" in spec:
            root = fresh(root, args.episodes or int(spec.get("episodes", 20)), int(spec["first"]), drawn / slug)
        rows, distinct[slug] = _starts(root, spec, args.episodes or int(spec.get("episodes", 20)))
        size = 1 if spec["controller"]["kind"] == "sampling" else 4
        queue += [(slug, str(root), "controller", spec, rows[k:k + size], args.films and k == 0 and spec.get("film", True), str(args.out.resolve())) for k in range(0, len(rows), size)]
        size = len(rows) if spec["env"].get("package") else 4       # a suite's own step can be slow: some draw pictures in every one
        queue += [(slug, str(root), name, spec, rows[k:k + size], False, str(args.out.resolve())) for name in CONTROLS[1:] for k in range(0, len(rows), size)]
    queue.sort(key=lambda job: job[2] != "controller")
    done: list[dict[str, Any]] = []
    # spawn, not fork: drawing the starts of a package loads the machine's MuJoCo here, and a forked job would keep it
    with multiprocessing.get_context("spawn").Pool(args.workers, maxtasksperchild=1) as pool:
        for job in pool.imap_unordered(_job, queue):
            done.append(job)
            mine = [j for j in done if j["slug"] == job["slug"]]
            if len(mine) == sum(q[0] == job["slug"] for q in queue):
                result = summary(job["slug"], specs[job["slug"]], distinct[job["slug"]], mine)
                (args.out / f"{job['slug']}.json").write_text(json.dumps(result, indent=1) + "\n")
                print(job["slug"], " | ".join(f"{n} " + (r["error"][:160] if "error" in r else f"{r.get('successes', '-')}/{r['episodes']} return {r['mean_return']:.4g} steps {r['mean_steps']:.0f} {r['compute_s']:.0f}s"
                                                          + (f" DIVERGED {r['diverged']}" if r["diverged"] else "")) for n, r in result["runs"].items())
                      + (f" STAND-IN ROBOT, not to be compared: {result['robot'].get('why', '')}" if (result.get("robot") or {}).get("ran") == "stand_in" else ""), flush=True)
    shutil.rmtree(drawn)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
