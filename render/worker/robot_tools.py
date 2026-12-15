"""Three robotics tools in NumPy: ``labels.points``, ``filter.state`` and ``export.fmu``.

``labels.points`` (``labels``) writes labels from positions, for any simulator: ``points.npz`` (``points`` [frame,
point, 3] in metres, optional ``groups`` [point] whole numbers and ``names`` [point]) or a MuJoCo ``model.xml`` with
``states.npz`` (``qpos`` [frame, nq], or ``states`` [episode, step, nq + nv] as ``env.rollout`` records them), whose
sites become named points and whose bodies become groups. Through a pinhole ``camera`` ({pos, look_at, up, fov_deg,
width, height}) it writes, a frame at a time, each point's pixel position, depth and whether it is in view
(keypoints); each group's oriented 3D box (eight corners: from the body's geoms on a model, from the points' own spread
otherwise) and the 2D box around the projected corners; a MOT-format track file whose ids stay the group ids in every
frame; and a height map on a ``grid`` ([x0, y0, x1, y1, cell]): MuJoCo rays straight down on a model, the highest point
in each cell otherwise. ``particle_volume`` adds each group's volume as its point count times that volume.

``filter.state`` (``filter_state``) filters a table of measurements (a ``log.read`` series CSV, ``t`` then columns):
``model`` constant_velocity runs a Kalman filter and a Rauch-Tung-Striebel smoother on each named column (position and
rate); ``model`` planar_odometry runs an extended Kalman filter on [x, y, heading, speed] driven by a speed column and a
yaw-rate column (wheel odometry and a gyro) and corrected by position columns where a row has them (GPS or
localisation). Writes ``out/filtered.csv`` and ``out/report.json`` (innovation RMS and mean normalised innovation
squared, which is near the measurement count when the noise settings are right).

``export.fmu`` (``export_fmu``) writes a linear state-space model ``model.json`` ({A, B, C, D, dt or continuous with
dt, inputs, outputs, x0}) as an FMI 2.0 co-simulation FMU with C sources (``out/model.fmu``: modelDescription.xml and
sources/model.c, which declares its own FMI types and compiles alone; FMPy compiles a source FMU), the zero-order-hold
discretisation of a continuous model done here, and ``out/reference.csv``, the same model's step response in NumPy to
check the FMU against."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any, Mapping

KIND_LABELS = "render.labels_points.v1"
KIND_FILTER = "render.filter_state.v1"
KIND_FMU = "render.export_fmu.v1"
FRAMES_MAX = 100_000
LABEL_PARAMS = {"points", "model", "states", "camera", "grid", "particle_volume", "sites", "class_names"}
FILTER_PARAMS = {"series", "model", "columns", "speed", "yaw_rate", "x", "y", "q", "r", "r_position"}
FMU_PARAMS = {"model", "name", "steps"}


class Absent(Exception):
    pass


class Refusal(Exception):
    pass


class Failure(Exception):
    pass


def _np() -> Any:
    import numpy  # noqa: PLC0415

    return numpy


def _unknown(params: Mapping[str, Any], allowed: set[str], op: str) -> None:
    extra = sorted(set(params) - allowed)
    if extra:
        raise Refusal(f"params.{extra[0]} is not one of {op}'s")


def _json(path: Any, what: str) -> Any:
    try:
        return json.loads(Path(str(path)).read_text())
    except (OSError, ValueError) as error:
        raise Refusal(f"params.{what} is a .json file ({type(error).__name__})") from None


# --- labels.points --------------------------------------------------------------------------------------------

class Camera:
    """A pinhole camera looking from ``pos`` at ``look_at``: pixels from the top left, depth along the view."""

    def __init__(self, spec: Mapping[str, Any]) -> None:
        np = _np()
        try:
            self.pos, target = np.asarray(spec["pos"], dtype=float), np.asarray(spec["look_at"], dtype=float)
            self.width, self.height = int(spec.get("width", 640)), int(spec.get("height", 480))
            fov = math.radians(float(spec.get("fov_deg", 60.0)))
        except (KeyError, TypeError, ValueError):
            raise Refusal("params.camera is {pos, look_at, up, fov_deg, width, height}") from None
        forward = target - self.pos
        if np.linalg.norm(forward) == 0:
            raise Refusal("params.camera look_at equals pos")
        forward /= np.linalg.norm(forward)
        up = np.asarray(spec.get("up", [0, 0, 1]), dtype=float)
        right = np.cross(forward, up)
        if np.linalg.norm(right) < 1e-9:
            raise Refusal("params.camera up is parallel to the view")
        right /= np.linalg.norm(right)
        self.rows = np.stack([right, np.cross(right, forward), forward])     # x right, y up, z forward
        self.focal = (self.height / 2) / math.tan(fov / 2)

    def project(self, points: Any) -> tuple[Any, Any]:
        np = _np()
        local = (points - self.pos) @ self.rows.T
        depth = local[..., 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            u = self.width / 2 + self.focal * local[..., 0] / depth
            v = self.height / 2 - self.focal * local[..., 1] / depth
        return np.stack([u, v], axis=-1), depth

    def inside(self, uv: Any, depth: Any) -> Any:
        return (depth > 0) & (uv[..., 0] >= 0) & (uv[..., 0] < self.width) & (uv[..., 1] >= 0) & (uv[..., 1] < self.height)


SIGNS = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]


def box_corners(np: Any, points: Any) -> Any:
    """The eight corners of the oriented box of a cloud (principal axes of its spread), in ``SIGNS`` order."""
    centre = points.mean(axis=0)
    if len(points) < 3:
        axes = np.eye(3)
    else:
        _, _, axes = np.linalg.svd(points - centre, full_matrices=True)
    local = (points - centre) @ axes.T
    low, high = local.min(axis=0), local.max(axis=0)
    mid, half = (low + high) / 2, (high - low) / 2
    return centre + (mid + np.asarray(SIGNS) * half) @ axes


def _model_frames(params: Mapping[str, Any], np: Any) -> tuple[Any, list[str], list[int], list[str], Any, Any]:
    """Sites as points and the eight corners of every named body's geoms, frame by frame, from a MuJoCo model."""
    try:
        import mujoco  # noqa: PLC0415
    except ImportError:
        raise Absent("labels.points on a MuJoCo model needs mujoco, which this interpreter lacks") from None
    try:
        model = mujoco.MjModel.from_xml_path(str(params["model"]))
    except Exception as error:  # noqa: BLE001 - MuJoCo's compile error is the answer
        raise Failure(f"the model did not compile: {error}") from None
    with np.load(str(params["states"])) as columns:
        if "qpos" in columns.files:
            qpos = np.asarray(columns["qpos"], dtype=float)
        elif "states" in columns.files:
            states = np.asarray(columns["states"], dtype=float)
            qpos = states.reshape(-1, states.shape[-1])[:, :model.nq]
            qpos = qpos[~np.isnan(qpos).any(axis=1)]
        else:
            raise Refusal("params.states holds qpos [frame, nq] or states [episode, step, nq + nv]")
    if qpos.ndim != 2 or qpos.shape[1] != model.nq:
        raise Refusal(f"params.states is {list(qpos.shape)}: the model has nq {model.nq}")
    data = mujoco.MjData(model)
    name = lambda kind, k: mujoco.mj_id2name(model, kind, k) or f"{k}"  # noqa: E731
    wanted = params.get("sites")
    sites = [k for k in range(model.nsite) if not wanted or name(mujoco.mjtObj.mjOBJ_SITE, k) in wanted]
    site_names = [name(mujoco.mjtObj.mjOBJ_SITE, k) for k in sites]
    site_groups = [int(model.site_bodyid[k]) for k in sites]
    bodies = sorted({int(model.geom_bodyid[g]) for g in range(model.ngeom) if model.geom_bodyid[g] > 0})
    body_names = [name(mujoco.mjtObj.mjOBJ_BODY, b) for b in bodies]
    points, corners = np.zeros((len(qpos), len(sites), 3)), np.zeros((len(qpos), len(bodies), 8, 3))
    for f, row in enumerate(qpos):
        data.qpos[:] = row
        mujoco.mj_kinematics(model, data)
        points[f] = data.site_xpos[sites]
        for k, body in enumerate(bodies):
            cloud = []
            for g in np.flatnonzero(model.geom_bodyid == body):
                centre, half = model.geom_aabb[g, :3], model.geom_aabb[g, 3:]
                local = centre + np.asarray(SIGNS) * half
                cloud.append(data.geom_xpos[g] + local @ data.geom_xmat[g].reshape(3, 3).T)
            cloud = np.concatenate(cloud)
            frame, origin = data.xmat[body].reshape(3, 3), data.xpos[body]
            inside = (cloud - origin) @ frame
            low, high = inside.min(axis=0), inside.max(axis=0)
            corners[f, k] = origin + ((low + high) / 2 + np.asarray(SIGNS) * (high - low) / 2) @ frame.T
    grid = params.get("grid")
    heights = None
    if grid:
        xs, ys = _grid(grid, np)
        heights = np.full((len(ys), len(xs)), np.nan)
        data.qpos[:] = qpos[0]
        mujoco.mj_forward(model, data)
        top = float(model.stat.center[2] + 4 * model.stat.extent)
        down, hit = np.array([0.0, 0.0, -1.0]), np.zeros(1, dtype=np.int32)
        for i, y in enumerate(ys):
            for j, x in enumerate(xs):
                dist = mujoco.mj_ray(model, data, np.array([x, y, top]), down, None, 1, -1, hit)
                if dist >= 0:
                    heights[i, j] = top - dist
    return points, site_names, site_groups, body_names, corners, heights


def grid_spec(spec: Any) -> dict[str, float]:
    """``[x0, y0, x1, y1, cell]`` (or the same keys) in metres."""
    if isinstance(spec, (list, tuple)) and len(spec) == 5:
        spec = dict(zip(("x0", "y0", "x1", "y1", "cell"), spec))
    if not isinstance(spec, Mapping):
        raise Refusal("params.grid is [x0, y0, x1, y1, cell] in metres")
    return spec


def _grid(spec: Any, np: Any) -> tuple[Any, Any]:
    spec = grid_spec(spec)
    try:
        x0, y0, x1, y1, cell = (float(spec[key]) for key in ("x0", "y0", "x1", "y1", "cell"))
    except (KeyError, TypeError, ValueError):
        raise Refusal("params.grid is {x0, y0, x1, y1, cell} in metres") from None
    if cell <= 0 or x1 <= x0 or y1 <= y0 or (x1 - x0) / cell * (y1 - y0) / cell > 4_000_000:
        raise Refusal("params.grid spans x0 < x1 and y0 < y1 in at most 4,000,000 cells of cell > 0")
    return np.arange(x0 + cell / 2, x1, cell), np.arange(y0 + cell / 2, y1, cell)


def labels(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/labels.json``, ``out/tracks.txt``, ``out/heightmap.npz`` (with a grid) and ``out/report.json``."""
    _unknown(params, LABEL_PARAMS, "labels.points")
    np = _np()
    if "camera" not in params:
        raise Refusal("params.camera is a .json of {pos, look_at, up, fov_deg, width, height}")
    camera = Camera(_json(params["camera"], "camera"))
    corners = heights = None
    if "model" in params:
        if "states" not in params:
            raise Refusal("params.model needs params.states, the joint positions frame by frame")
        points, names, groups, group_names, corners, heights = _model_frames(params, np)
        source = "mujoco"
    elif "points" in params:
        with np.load(str(params["points"])) as columns:
            if "points" not in columns.files:
                raise Refusal("params.points holds points [frame, point, 3]")
            points = np.asarray(columns["points"], dtype=float)
            groups = columns["groups"].astype(int).tolist() if "groups" in columns.files else list(range(points.shape[1]))
            names = [str(n) for n in columns["names"]] if "names" in columns.files else [str(k) for k in range(points.shape[1])]
        if points.ndim != 3 or points.shape[2] != 3 or len(groups) != points.shape[1]:
            raise Refusal("params.points is [frame, point, 3] with one group a point")
        group_names = None
        source = "points"
    else:
        raise Refusal("give params.points (points.npz) or params.model with params.states")
    if len(points) > FRAMES_MAX:
        raise Refusal(f"at most {FRAMES_MAX:,} frames a call")
    ids = sorted(set(groups))
    if corners is None:
        corners = np.stack([np.stack([box_corners(np, frame[np.asarray(groups) == g]) for g in ids]) for frame in points]) \
            if len(points) else np.zeros((0, len(ids), 8, 3))
        group_names = [str(g) for g in ids]
    classes = params.get("class_names") or {}
    volume = params.get("particle_volume")
    frames, tracks = [], []
    for f in range(len(points)):
        uv, depth = camera.project(points[f])
        seen = camera.inside(uv, depth)
        keys = [{"name": names[k], "group": int(groups[k]), "uv": [round(float(uv[k, 0]), 3), round(float(uv[k, 1]), 3)],
                 "depth": round(float(depth[k]), 6), "visible": bool(seen[k])} for k in range(len(names))]
        boxes = []
        for k, g in enumerate(range(corners.shape[1])):
            cuv, cdepth = camera.project(corners[f, k])
            entry = {"id": k + 1, "name": group_names[k], "class": classes.get(group_names[k], group_names[k]),
                     "corners3d": np.round(corners[f, k], 6).tolist()}
            if (cdepth > 0).all():
                x0, y0 = np.clip(cuv.min(axis=0), 0, [camera.width, camera.height])
                x1, y1 = np.clip(cuv.max(axis=0), 0, [camera.width, camera.height])
                if x1 > x0 and y1 > y0:
                    entry["box2d"] = [round(float(x0), 3), round(float(y0), 3), round(float(x1), 3), round(float(y1), 3)]
                    tracks.append(f"{f + 1},{k + 1},{x0:.3f},{y0:.3f},{x1 - x0:.3f},{y1 - y0:.3f},1,-1,-1,-1")
            if volume is not None and source == "points":
                entry["volume"] = float(volume) * int(sum(1 for gg in groups if gg == ids[k]))
            boxes.append(entry)
        frames.append({"frame": f, "keypoints": keys, "boxes": boxes})
    if params.get("grid") and heights is None:
        xs, ys = _grid(params["grid"], np)
        heights = np.full((len(ys), len(xs)), np.nan)
        spec = grid_spec(params["grid"])
        cell = float(spec["cell"])
        last = points[-1] if len(points) else np.zeros((0, 3))
        j = np.floor((last[:, 0] - float(spec["x0"])) / cell).astype(int)
        i = np.floor((last[:, 1] - float(spec["y0"])) / cell).astype(int)
        for a, b, z in zip(i, j, last[:, 2]):
            if 0 <= a < len(ys) and 0 <= b < len(xs) and not z <= heights[a, b]:
                heights[a, b] = z
    out = Path("out")
    out.mkdir(exist_ok=True)
    text = json.dumps({"kind": KIND_LABELS, "source": source, "camera": {"width": camera.width, "height": camera.height},
                       "corner_order": SIGNS, "frames": frames}, separators=(",", ":"))
    (out / "labels.json").write_text(text + "\n")
    (out / "tracks.txt").write_text("".join(line + "\n" for line in tracks))
    if heights is not None:
        xs, ys = _grid(params["grid"], np)
        np.savez(out / "heightmap.npz", heights=heights, x=xs, y=ys)
    report = {"kind": KIND_LABELS, "source": source, "frames": len(points), "points": len(names), "groups": corners.shape[1],
              "track_rows": len(tracks), "heightmap": heights is not None,
              "output_hash": hashlib.sha256(text.encode()).hexdigest()}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"frames": len(points), "groups": corners.shape[1]}


# --- filter.state ---------------------------------------------------------------------------------------------

def _table(path: Any, np: Any) -> tuple[Any, dict[str, Any]]:
    with open(str(path), newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or "t" not in rows[0]:
        raise Refusal("params.series is a CSV whose first column is t (as log.read writes)")
    cols = {key: np.array([float(row[key]) if row[key] not in ("", None) else np.nan for row in rows]) for key in rows[0]}
    return cols.pop("t"), cols


def kalman_cv(np: Any, t: Any, z: Any, q: float, r: float) -> tuple[Any, Any, list[float], list[float]]:
    """Constant velocity on one column: filtered then RTS-smoothed [position, rate]; innovations and their NIS."""
    n = len(t)
    xs, ps, xp, pp = np.zeros((n, 2)), np.zeros((n, 2, 2)), np.zeros((n, 2)), np.zeros((n, 2, 2))
    first = int(np.flatnonzero(~np.isnan(z))[0])
    x, p = np.array([z[first], 0.0]), np.diag([r, 1e3])
    innov, nis, prev = [], [], t[0]
    fs = []
    for k in range(n):
        dt = max(float(t[k] - prev), 0.0)
        prev = t[k]
        f = np.array([[1.0, dt], [0.0, 1.0]])
        qk = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
        x, p = f @ x, f @ p @ f.T + qk
        xp[k], pp[k] = x, p
        fs.append(f)
        if not np.isnan(z[k]):
            s = p[0, 0] + r
            y = z[k] - x[0]
            gain = p[:, 0] / s
            x, p = x + gain * y, p - np.outer(gain, p[0, :])
            innov.append(float(y))
            nis.append(float(y * y / s))
        xs[k], ps[k] = x, p
    smooth = xs.copy()
    for k in range(n - 2, -1, -1):
        c = ps[k] @ fs[k + 1].T @ np.linalg.inv(pp[k + 1])
        smooth[k] = xs[k] + c @ (smooth[k + 1] - xp[k + 1])
    return xs, smooth, innov, nis


def odometry_ekf(np: Any, t: Any, speed: Any, yaw_rate: Any, px: Any, py: Any, q: float, r_pos: float) -> tuple[Any, list, list]:
    """[x, y, heading, speed]: heading follows the gyro, speed the wheels; position rows correct both."""
    n = len(t)
    out = np.zeros((n, 4))
    x, p = np.zeros(4), np.diag([1.0, 1.0, 0.1, 1.0])
    if px is not None and not np.isnan(px[0]):
        x[0], x[1] = px[0], py[0]
    innov, nis, prev = [], [], t[0]
    for k in range(n):
        dt = max(float(t[k] - prev), 0.0)
        prev = t[k]
        w = 0.0 if np.isnan(yaw_rate[k]) else yaw_rate[k]
        c, s = math.cos(x[2]), math.sin(x[2])
        f = np.array([[1, 0, -x[3] * s * dt, c * dt], [0, 1, x[3] * c * dt, s * dt], [0, 0, 1, 0], [0, 0, 0, 1]])
        x = x + np.array([x[3] * c * dt, x[3] * s * dt, w * dt, 0.0])
        p = f @ p @ f.T + q * np.diag([dt, dt, dt, dt]) + 1e-12
        if not np.isnan(speed[k]):
            s_ = p[3, 3] + 0.01
            gain = p[:, 3] / s_
            x, p = x + gain * (speed[k] - x[3]), p - np.outer(gain, p[3, :])
        if px is not None and not (np.isnan(px[k]) or np.isnan(py[k])):
            h = np.zeros((2, 4))
            h[0, 0] = h[1, 1] = 1
            y = np.array([px[k] - x[0], py[k] - x[1]])
            sm = h @ p @ h.T + np.eye(2) * r_pos
            gain = p @ h.T @ np.linalg.inv(sm)
            x, p = x + gain @ y, (np.eye(4) - gain @ h) @ p
            innov.append(float(np.hypot(*y)))
            nis.append(float(y @ np.linalg.inv(sm) @ y))
        out[k] = x
    return out, innov, nis


def filter_state(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/filtered.csv`` and ``out/report.json``."""
    _unknown(params, FILTER_PARAMS, "filter.state")
    np = _np()
    t, cols = _table(params["series"], np)
    model, q = params.get("model", "constant_velocity"), float(params.get("q", 1.0))

    def need(name: str) -> Any:
        if name not in cols:
            raise Refusal(f"column {name} is not in the table (it holds {', '.join(sorted(cols))})")
        return cols[name]

    header, table, quality = ["t"], [t], {}
    if model == "constant_velocity":
        names = list(params.get("columns") or [])
        if not names:
            raise Refusal("model constant_velocity needs params.columns, the columns to filter")
        for name in names:
            z = need(name)
            if np.isnan(z).all():
                raise Failure(f"column {name} holds no number")
            filtered, smooth, innov, nis = kalman_cv(np, t, z, q, float(params.get("r", 0.01)))
            header += [f"{name}", f"{name}.rate", f"{name}.smooth", f"{name}.smooth_rate"]
            table += [filtered[:, 0], filtered[:, 1], smooth[:, 0], smooth[:, 1]]
            quality[name] = {"innovation_rms": float(np.sqrt(np.mean(np.square(innov)))),
                             "nis_mean": float(np.mean(nis)), "measurements": len(innov), "nis_expected": 1}
    elif model == "planar_odometry":
        speed, yaw = need(str(params.get("speed", "speed"))), need(str(params.get("yaw_rate", "yaw_rate")))
        px = need(str(params["x"])) if "x" in params else None
        py = need(str(params["y"])) if "y" in params else None
        if (px is None) != (py is None):
            raise Refusal("params.x and params.y name the position columns together")
        state, innov, nis = odometry_ekf(np, t, speed, yaw, px, py, q, float(params.get("r_position", 0.25)))
        header += ["x", "y", "heading", "speed"]
        table += [state[:, k] for k in range(4)]
        quality["position"] = {"innovation_rms": float(np.sqrt(np.mean(np.square(innov)))) if innov else None,
                               "nis_mean": float(np.mean(nis)) if nis else None, "measurements": len(innov),
                               "nis_expected": 2}
    else:
        raise Refusal("params.model is constant_velocity or planar_odometry")
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    for row in zip(*table):
        writer.writerow([repr(float(v)) for v in row])
    out = Path("out")
    out.mkdir(exist_ok=True)
    (out / "filtered.csv").write_text(buffer.getvalue())
    report = {"kind": KIND_FILTER, "model": model, "rows": len(t), "quality": quality,
              "output_hash": hashlib.sha256(buffer.getvalue().encode()).hexdigest()}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"model": model, "rows": len(t)}


# --- export.fmu -----------------------------------------------------------------------------------------------

def expm(np: Any, a: Any) -> Any:
    """The matrix exponential by scaling, a Taylor series and squaring (exact enough for a step's ZOH)."""
    norm = max(float(np.abs(a).sum(axis=1).max()), 1e-300)
    k = max(0, int(math.ceil(math.log2(norm))) + 1)
    m = a / 2 ** k
    term, total = np.eye(len(a)), np.eye(len(a))
    for i in range(1, 20):
        term = term @ m / i
        total = total + term
    for _ in range(k):
        total = total @ total
    return total


def _c_array(values: Any) -> str:
    flat = [repr(float(v)) for v in values]
    return "{" + ", ".join(flat or ["0.0"]) + "}"


C_SOURCE = r"""/* FMI 2.0 co-simulation of a discrete linear state-space model, written by Render Box export.fmu.
   It declares the FMI types it uses, so it compiles alone. x[k+1] = A x[k] + B u[k], y = C x + D u. */
#include <stdlib.h>
#include <string.h>
typedef void* fmi2Component; typedef void* fmi2ComponentEnvironment; typedef void* fmi2FMUstate;
typedef unsigned int fmi2ValueReference; typedef double fmi2Real; typedef int fmi2Integer; typedef int fmi2Boolean;
typedef char fmi2Char; typedef const fmi2Char* fmi2String; typedef char fmi2Byte;
typedef enum { fmi2OK, fmi2Warning, fmi2Discard, fmi2Error, fmi2Fatal, fmi2Pending } fmi2Status;
typedef enum { fmi2ModelExchange, fmi2CoSimulation } fmi2Type;
typedef enum { fmi2DoStepStatus, fmi2PendingStatus, fmi2LastSuccessfulTime, fmi2Terminated } fmi2StatusKind;
#define EXPORT __attribute__((visibility("default")))
#define NX @NX@
#define NU @NU@
#define NY @NY@
static const double A_[] = @A@; static const double B_[] = @B@;
static const double C_[] = @C@; static const double D_[] = @D@;
static const double X0_[] = @X0@; static const double DT = @DT@;
typedef struct { double x[NX + 1]; double u[NU + 1]; double y[NY + 1]; double t; } Model;
static void outputs(Model* m) { for (int i = 0; i < NY; i++) { double s = 0; for (int j = 0; j < NX; j++) s += C_[i * NX + j] * m->x[j];
  for (int j = 0; j < NU; j++) s += D_[i * NU + j] * m->u[j]; m->y[i] = s; } }
static void step(Model* m) { double n[NX + 1]; for (int i = 0; i < NX; i++) { double s = 0;
  for (int j = 0; j < NX; j++) s += A_[i * NX + j] * m->x[j]; for (int j = 0; j < NU; j++) s += B_[i * NU + j] * m->u[j]; n[i] = s; }
  memcpy(m->x, n, sizeof(double) * NX); m->t += DT; }
EXPORT const char* fmi2GetTypesPlatform(void) { return "default"; }
EXPORT const char* fmi2GetVersion(void) { return "2.0"; }
EXPORT fmi2Status fmi2SetDebugLogging(fmi2Component c, fmi2Boolean l, size_t n, const fmi2String k[]) { return fmi2OK; }
EXPORT fmi2Component fmi2Instantiate(fmi2String name, fmi2Type type, fmi2String guid, fmi2String loc, const void* f,
                                     fmi2Boolean visible, fmi2Boolean logging) {
  if (type != fmi2CoSimulation || strcmp(guid, "@GUID@") != 0) return NULL;
  Model* m = (Model*)calloc(1, sizeof(Model)); memcpy(m->x, X0_, sizeof(double) * NX); outputs(m); return m; }
EXPORT void fmi2FreeInstance(fmi2Component c) { free(c); }
EXPORT fmi2Status fmi2SetupExperiment(fmi2Component c, fmi2Boolean tol, fmi2Real t, fmi2Real t0, fmi2Boolean stop, fmi2Real t1) {
  ((Model*)c)->t = t0; return fmi2OK; }
EXPORT fmi2Status fmi2EnterInitializationMode(fmi2Component c) { return fmi2OK; }
EXPORT fmi2Status fmi2ExitInitializationMode(fmi2Component c) { outputs((Model*)c); return fmi2OK; }
EXPORT fmi2Status fmi2Terminate(fmi2Component c) { return fmi2OK; }
EXPORT fmi2Status fmi2Reset(fmi2Component c) { Model* m = (Model*)c; memset(m, 0, sizeof(Model));
  memcpy(m->x, X0_, sizeof(double) * NX); outputs(m); return fmi2OK; }
EXPORT fmi2Status fmi2GetReal(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2Real v[]) { Model* m = (Model*)c;
  for (size_t i = 0; i < n; i++) { unsigned r = vr[i]; if (r < NU) v[i] = m->u[r]; else if (r < NU + NY) v[i] = m->y[r - NU];
    else if (r < NU + NY + NX) v[i] = m->x[r - NU - NY]; else return fmi2Error; } return fmi2OK; }
EXPORT fmi2Status fmi2SetReal(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Real v[]) { Model* m = (Model*)c;
  for (size_t i = 0; i < n; i++) { if (vr[i] >= NU) return fmi2Error; m->u[vr[i]] = v[i]; } outputs(m); return fmi2OK; }
EXPORT fmi2Status fmi2GetInteger(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2Integer v[]) { return n ? fmi2Error : fmi2OK; }
EXPORT fmi2Status fmi2GetBoolean(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2Boolean v[]) { return n ? fmi2Error : fmi2OK; }
EXPORT fmi2Status fmi2GetString(fmi2Component c, const fmi2ValueReference vr[], size_t n, fmi2String v[]) { return n ? fmi2Error : fmi2OK; }
EXPORT fmi2Status fmi2SetInteger(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Integer v[]) { return n ? fmi2Error : fmi2OK; }
EXPORT fmi2Status fmi2SetBoolean(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Boolean v[]) { return n ? fmi2Error : fmi2OK; }
EXPORT fmi2Status fmi2SetString(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2String v[]) { return n ? fmi2Error : fmi2OK; }
EXPORT fmi2Status fmi2DoStep(fmi2Component c, fmi2Real t, fmi2Real h, fmi2Boolean noSetPrior) { Model* m = (Model*)c;
  long n = (long)(h / DT + 0.5); if (n < 1 || (n * DT - h) > 1e-9 * (h > 1 ? h : 1) || (h - n * DT) > 1e-9 * (h > 1 ? h : 1)) return fmi2Discard;
  for (long k = 0; k < n; k++) step(m); outputs(m); return fmi2OK; }
EXPORT fmi2Status fmi2CancelStep(fmi2Component c) { return fmi2Error; }
EXPORT fmi2Status fmi2GetStatus(fmi2Component c, const fmi2StatusKind s, fmi2Status* v) { return fmi2Discard; }
EXPORT fmi2Status fmi2GetRealStatus(fmi2Component c, const fmi2StatusKind s, fmi2Real* v) {
  if (s != fmi2LastSuccessfulTime) return fmi2Discard; *v = ((Model*)c)->t; return fmi2OK; }
EXPORT fmi2Status fmi2GetIntegerStatus(fmi2Component c, const fmi2StatusKind s, fmi2Integer* v) { return fmi2Discard; }
EXPORT fmi2Status fmi2GetBooleanStatus(fmi2Component c, const fmi2StatusKind s, fmi2Boolean* v) { return fmi2Discard; }
EXPORT fmi2Status fmi2GetStringStatus(fmi2Component c, const fmi2StatusKind s, fmi2String* v) { return fmi2Discard; }
EXPORT fmi2Status fmi2GetFMUstate(fmi2Component c, fmi2FMUstate* s) { return fmi2Error; }
EXPORT fmi2Status fmi2SetFMUstate(fmi2Component c, fmi2FMUstate s) { return fmi2Error; }
EXPORT fmi2Status fmi2FreeFMUstate(fmi2Component c, fmi2FMUstate* s) { return fmi2Error; }
EXPORT fmi2Status fmi2SerializedFMUstateSize(fmi2Component c, fmi2FMUstate s, size_t* n) { return fmi2Error; }
EXPORT fmi2Status fmi2SerializeFMUstate(fmi2Component c, fmi2FMUstate s, fmi2Byte b[], size_t n) { return fmi2Error; }
EXPORT fmi2Status fmi2DeSerializeFMUstate(fmi2Component c, const fmi2Byte b[], size_t n, fmi2FMUstate* s) { return fmi2Error; }
EXPORT fmi2Status fmi2GetDirectionalDerivative(fmi2Component c, const fmi2ValueReference u[], size_t nu,
  const fmi2ValueReference z[], size_t nz, const fmi2Real dv[], fmi2Real dz[]) { return fmi2Error; }
EXPORT fmi2Status fmi2SetRealInputDerivatives(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Integer o[], const fmi2Real v[]) { return fmi2Error; }
EXPORT fmi2Status fmi2GetRealOutputDerivatives(fmi2Component c, const fmi2ValueReference vr[], size_t n, const fmi2Integer o[], fmi2Real v[]) { return fmi2Error; }
"""


def export_fmu(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/model.fmu``, ``out/reference.csv`` and ``out/report.json``."""
    _unknown(params, FMU_PARAMS, "export.fmu")
    np = _np()
    spec = _json(params["model"], "model")
    try:
        a = np.atleast_2d(np.asarray(spec["A"], dtype=float))
        b = np.asarray(spec["B"], dtype=float).reshape(len(a), -1)
        c = np.asarray(spec["C"], dtype=float).reshape(-1, len(a))
        d = np.asarray(spec.get("D", np.zeros((len(c), b.shape[1]))), dtype=float).reshape(len(c), b.shape[1])
        dt = float(spec["dt"])
    except (KeyError, TypeError, ValueError):
        raise Refusal("params.model is {A, B, C, D, dt, continuous, inputs, outputs, x0} with matching sizes") from None
    if a.shape[0] != a.shape[1] or dt <= 0 or not np.isfinite(a).all():
        raise Refusal("A is square and finite, dt above 0")
    nx, nu, ny = len(a), b.shape[1], len(c)
    if spec.get("continuous"):
        block = np.zeros((nx + nu, nx + nu))
        block[:nx, :nx], block[:nx, nx:] = a * dt, b * dt
        e = expm(np, block)
        a, b = e[:nx, :nx], e[:nx, nx:]
    x0 = np.asarray(spec.get("x0", np.zeros(nx)), dtype=float).reshape(nx)
    inputs = list(spec.get("inputs") or [f"u{k}" for k in range(nu)])
    outputs = list(spec.get("outputs") or [f"y{k}" for k in range(ny)])
    if len(inputs) != nu or len(outputs) != ny:
        raise Refusal(f"inputs names {nu} and outputs {ny} variables")
    name = str(params.get("name", spec.get("name", "linear_model")))
    if not name.replace("_", "").isalnum():
        raise Refusal("params.name is letters, digits and underscores")
    guid = "{" + hashlib.sha256(json.dumps([a.tolist(), b.tolist(), c.tolist(), d.tolist(), dt]).encode()).hexdigest()[:32] + "}"
    source = (C_SOURCE.replace("@NX@", str(nx)).replace("@NU@", str(nu)).replace("@NY@", str(ny))
              .replace("@A@", _c_array(a.ravel())).replace("@B@", _c_array(b.ravel())).replace("@C@", _c_array(c.ravel()))
              .replace("@D@", _c_array(d.ravel())).replace("@X0@", _c_array(x0)).replace("@DT@", repr(dt)).replace("@GUID@", guid))
    variables, structure = [], []
    for k, var in enumerate(inputs):
        variables.append(f'  <ScalarVariable name="{var}" valueReference="{k}" causality="input" variability="continuous">'
                         f'<Real start="0.0"/></ScalarVariable>')
    for k, var in enumerate(outputs):
        variables.append(f'  <ScalarVariable name="{var}" valueReference="{nu + k}" causality="output" '
                         f'variability="continuous" initial="calculated"><Real/></ScalarVariable>')
        structure.append(f'   <Unknown index="{nu + k + 1}"/>')
    for k in range(nx):
        variables.append(f'  <ScalarVariable name="x[{k}]" valueReference="{nu + ny + k}" causality="local" '
                         f'variability="continuous" initial="exact"><Real start="{float(x0[k])!r}"/></ScalarVariable>')
    xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<fmiModelDescription fmiVersion="2.0" modelName="{name}" '
           f'guid="{guid}" generationTool="Render Box export.fmu" numberOfEventIndicators="0">\n'
           f' <CoSimulation modelIdentifier="{name}" canHandleVariableCommunicationStepSize="true" '
           f'canBeInstantiatedOnlyOncePerProcess="false">\n  <SourceFiles><File name="model.c"/></SourceFiles>\n </CoSimulation>\n'
           f' <DefaultExperiment startTime="0.0" stepSize="{float(dt)!r}"/>\n <ModelVariables>\n' + "\n".join(variables) +
           "\n </ModelVariables>\n <ModelStructure>\n  <Outputs>\n" + "\n".join(structure) +
           "\n  </Outputs>\n  <InitialUnknowns>\n" + "\n".join(structure) + "\n  </InitialUnknowns>\n </ModelStructure>\n"
           "</fmiModelDescription>\n")
    out = Path("out")
    out.mkdir(exist_ok=True)
    blob = io.BytesIO()
    with zipfile.ZipFile(blob, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path, text in (("modelDescription.xml", xml), ("sources/model.c", source)):
            info = zipfile.ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
            bundle.writestr(info, text)
    (out / "model.fmu").write_bytes(blob.getvalue())
    steps = int(params.get("steps", 100))
    x, rows = x0.copy(), []
    u = np.ones(nu)
    for k in range(steps + 1):
        rows.append([k * dt, *(c @ x + d @ u)])
        x = a @ x + b @ u
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["t", *outputs])
    writer.writerows([[repr(float(v)) for v in row] for row in rows])
    (out / "reference.csv").write_text(buffer.getvalue())
    report = {"kind": KIND_FMU, "fmi": "2.0", "type": "co-simulation, C sources", "name": name, "guid": guid, "dt": dt,
              "states": nx, "inputs": inputs, "outputs": outputs, "discretised": bool(spec.get("continuous")),
              "reference": "unit step on every input", "sha256": hashlib.sha256(blob.getvalue()).hexdigest()}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"name": name, "states": nx}


if __name__ == "__main__":  # pragma: no cover - the worker calls the functions through tool_run
    sys.exit("run through tool_run.py")
