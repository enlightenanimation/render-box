"""``sensor.simulate``: what a robot's sensors would report, not what the simulator knows. The model's own sensors are
read at every sample of a ``physics.run`` trace (or at the model's initial state), then a seeded measurement model is
laid over the ideal numbers: a constant bias a sensor, white noise, a quantisation step, a transport delay and samples
that fail to arrive. A lidar is a fan of rays cast from a site with MuJoCo's own ray caster (``mj_multiRay``), with
range limits, range noise and beams that give no return. The ideal and the measured readings are both written, so
the error is always known. MuJoCo C and numpy only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
SAMPLES_MAX = 20_000
BEAMS_MAX = 4096
RINGS_MAX = 64
RAYS_MAX = 40_000_000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The model or its trace gave no result worth using."""


def _mujoco() -> Any:
    try:
        import mujoco
    except ImportError:
        raise Absent("sensor.simulate needs MuJoCo, which this image does not carry") from None
    return mujoco


def load_states(model: Any, params: Mapping[str, Any]) -> tuple[Any, Any, Any]:
    """``(t, qpos, qvel)`` by sample: one row of a ``physics.run`` trace, or the model's initial state alone."""
    import numpy as np

    trace = params.get("trace")
    if not trace:
        return np.zeros(1), np.asarray(model.qpos0, dtype=np.float64)[None], np.zeros((1, model.nv))
    try:
        with np.load(trace) as held:
            rows = {name: np.asarray(held[name]) for name in ("t", "qpos", "qvel")}
    except (OSError, KeyError, ValueError):
        raise Failure(f"{trace} is not a trace with t, qpos and qvel (out/rows.npz of physics.run)") from None
    qpos, qvel, t = rows["qpos"], rows["qvel"], rows["t"]
    row = int(params.get("row", 0))
    if qpos.ndim != 3 or qvel.ndim != 3 or not 0 <= row < len(qpos):
        raise Refusal(f"params.row is a row of the trace, 0 to {max(len(qpos) - 1, 0)}")
    t = t[row] if t.ndim == 2 else t
    if qpos.shape[2] != model.nq or qvel.shape[2] != model.nv or len(t) != qpos.shape[1]:
        raise Failure(f"the trace holds {qpos.shape[2]} positions a sample and the model {model.nq}: it is another model's")
    if len(t) > SAMPLES_MAX:
        raise Refusal(f"the row holds {len(t)} samples; at most {SAMPLES_MAX} a call (raise physics.run's stride)")
    return t.astype(np.float64), qpos[row].astype(np.float64), qvel[row].astype(np.float64)


def sensor_table(mujoco: Any, model: Any, wanted: Any) -> list[dict[str, Any]]:
    """The model's sensors by name, in the order asked (default every one), each with its place in ``sensordata``."""
    table = {}
    for index in range(model.nsensor):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_SENSOR, index) or f"sensor{index}"
        table[name] = {"name": name, "type": mujoco.mjtSensor(int(model.sensor_type[index])).name[len("mjSENS_"):].lower(),
                       "adr": int(model.sensor_adr[index]), "dim": int(model.sensor_dim[index])}
    names = list(wanted) if wanted else list(table)
    missing = [name for name in names if name not in table]
    if missing or len(set(names)) != len(names):
        raise Refusal(f"params.sensors names the model's sensors once each; it has {', '.join(table) or 'none'}")
    return [table[name] for name in names]


def _per_sensor(params: Mapping[str, Any], key: str, count: int) -> list[float]:
    values = [float(v) for v in params.get(key) or ()]
    if len(values) == 1:
        values = values * count
    if values and len(values) != count:
        raise Refusal(f"params.{key} is one number, or one a sensor in the order of params.sensors ({count})")
    return values or [0.0] * count


def measure(ideal: Any, t: Any, sensors: list[dict[str, Any]], params: Mapping[str, Any], rng: Any) -> tuple[Any, list[dict[str, Any]]]:
    """The ideal readings ``[sample, number]`` as a sensor reports them: delayed, biased, noisy, quantised and with
    lost samples holding the last one that arrived. The order is the order a real chain applies them in."""
    import numpy as np

    delay = float(params.get("delay_s", 0.0))
    sigma = _per_sensor(params, "noise_std", len(sensors))
    bias_sigma = _per_sensor(params, "bias_std", len(sensors))
    step = float(params.get("quantise", 0.0))
    lost = float(params.get("dropout", 0.0))
    out = np.empty_like(ideal)
    facts = []
    column = 0
    for sensor, noise, drift in zip(sensors, sigma, bias_sigma):
        wide = sensor["dim"]
        block = ideal[:, column:column + wide]
        if delay > 0 and len(t) > 1:
            block = np.stack([np.interp(t - delay, t, block[:, k]) for k in range(wide)], axis=1)
        bias = rng.normal(0.0, drift, wide) if drift > 0 else np.zeros(wide)
        block = block + bias + (rng.normal(0.0, noise, block.shape) if noise > 0 else 0.0)
        if step > 0:
            block = np.round(block / step) * step
        if lost > 0:
            gone = rng.random(len(block)) < lost
            gone[0] = False
            for k in np.flatnonzero(gone):
                block[k] = block[k - 1]
            held = int(gone.sum())
        else:
            held = 0
        out[:, column:column + wide] = block
        facts.append({**sensor, "column": column, "noise_std": noise, "bias": [round(float(b), 9) for b in bias],
                      "held_samples": held})
        column += wide
    return out, facts


def lidar_rays(params: Mapping[str, Any]) -> tuple[Any, Any, Any]:
    """Unit directions ``[ring, beam, 3]`` in the site's frame (x ahead, z up), and the azimuths and elevations in
    degrees. A full turn leaves out its last beam, which would repeat the first."""
    import numpy as np

    beams, rings = int(params.get("beams", 360)), int(params.get("rings", 1))
    fov, tall = float(params.get("fov_deg", 360.0)), float(params.get("vertical_fov_deg", 30.0))
    azimuth = np.linspace(-fov / 2, fov / 2, beams, endpoint=fov < 360.0) if beams > 1 else np.zeros(1)
    elevation = np.linspace(-tall / 2, tall / 2, rings) if rings > 1 else np.zeros(1)
    a, e = np.meshgrid(np.radians(azimuth), np.radians(elevation))
    return np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], axis=-1), azimuth, elevation


def simulate(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    import numpy as np

    mujoco = _mujoco()
    try:
        model = mujoco.MjModel.from_xml_path(str(params["model"]))
    except ValueError as error:
        raise Failure(f"MuJoCo cannot load the model: {str(error)[:300]}") from None
    data = mujoco.MjData(model)
    t, qpos, qvel = load_states(model, params)
    sensors = sensor_table(mujoco, model, params.get("sensors"))
    ctrl = [float(v) for v in params.get("ctrl") or ()]
    if ctrl and len(ctrl) != model.nu:
        raise Refusal(f"params.ctrl is one number an actuator ({model.nu})")
    site = params.get("lidar_site")
    scan = None
    if site:
        site_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, site)
        if site_id < 0:
            raise Refusal(f"params.lidar_site {site} is not a site of the model")
        local, azimuth, elevation = lidar_rays(params)
        if len(t) * local.shape[0] * local.shape[1] > RAYS_MAX:
            raise Refusal(f"samples x rings x beams is at most {RAYS_MAX}")
        low, high = float(params.get("range_min", 0.05)), float(params.get("range_max", 30.0))
        if low >= high:
            raise Refusal("params.range_min is below params.range_max")
        count = local.shape[0] * local.shape[1]
        scan = {"ideal": np.zeros((len(t), *local.shape[:2])), "geom": np.full((len(t), *local.shape[:2]), -1, np.int32)}
        geom, dist = np.zeros(count, np.int32), np.zeros(count)
        body = int(model.site_bodyid[site_id])
    ideal = np.zeros((len(t), sum(s["dim"] for s in sensors)))
    for k in range(len(t)):
        data.time, data.qpos[:], data.qvel[:] = t[k], qpos[k], qvel[k]
        if ctrl:
            data.ctrl[:] = ctrl
        mujoco.mj_forward(model, data)
        ideal[k] = np.concatenate([data.sensordata[s["adr"]:s["adr"] + s["dim"]] for s in sensors] or [np.zeros(0)])
        if scan:
            world = local.reshape(-1, 3) @ data.site_xmat[site_id].reshape(3, 3).T
            mujoco.mj_multiRay(model, data, data.site_xpos[site_id], world.reshape(-1), None, 1, body, geom, dist, None,
                               count, high)
            seen = (dist >= low) & (dist <= high)
            scan["ideal"][k] = np.where(seen, dist, 0.0).reshape(local.shape[:2])
            scan["geom"][k] = np.where(seen, geom, -1).reshape(local.shape[:2])
    if not np.isfinite(ideal).all():
        raise Failure("a sensor reading is not finite: the trace holds a diverged state")
    rng = np.random.default_rng(int(params.get("seed", 0)))
    measured, facts = measure(ideal, t, sensors, params, rng)
    arrays = {"t": t, "ideal": ideal, "measured": measured}
    lidar = None
    if scan:
        hit = scan["ideal"] > 0
        ranges = scan["ideal"] + (rng.normal(0.0, float(params["range_std"]), hit.shape) if params.get("range_std") else 0.0)
        kept = hit & (rng.random(hit.shape) >= float(params.get("dropout", 0.0)))
        ranges = np.where(kept, np.clip(ranges, low, high), 0.0)
        arrays.update(lidar_ideal=scan["ideal"], lidar=ranges, lidar_geom=scan["geom"], lidar_azimuth_deg=azimuth,
                      lidar_elevation_deg=elevation)
        lidar = {"site": site, "beams": int(local.shape[1]), "rings": int(local.shape[0]), "range_min": low,
                 "range_max": high, "range_std": float(params.get("range_std", 0.0)),
                 "frame": "the site's: x ahead, y left, z up; azimuth turns from x toward y",
                 "no_return": 0.0, "returns_share": round(float(hit.mean()), 6),
                 "returns_kept_share": round(float(kept.mean()), 6)}
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(OUT / "sensors.npz", **arrays)
    digest = hashlib.sha256()
    for name in sorted(arrays):
        digest.update(name.encode() + np.ascontiguousarray(arrays[name]).tobytes())
    error = measured - ideal
    report = {"schema": "render.sensors.v1", "op": "sensor.simulate", "samples": int(len(t)),
              "seed": int(params.get("seed", 0)), "delay_s": float(params.get("delay_s", 0.0)),
              "quantise": float(params.get("quantise", 0.0)), "dropout": float(params.get("dropout", 0.0)),
              "sensors": facts, "lidar": lidar,
              "error_rms": [round(float(v), 9) for v in np.sqrt((error ** 2).mean(axis=0))] if error.size else [],
              "arrays": {name: list(value.shape) for name, value in arrays.items()},
              "note": "readings are computed from the stored positions and velocities"
                      + ("" if ctrl else " with every actuator at zero") + ": an accelerometer, a force or a torque "
                      "sensor is right only when params.ctrl is the control that was held",
              "versions": {"mujoco": mujoco.__version__, "numpy": np.__version__}, "output_hash": digest.hexdigest()}
    (OUT / "sensors.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"samples": int(len(t)), "sensors": len(sensors), "lidar": bool(scan)}
