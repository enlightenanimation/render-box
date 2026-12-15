"""``measure.odometry``: odometry and IMU residuals of a differential-drive (wheeled or tracked) base, and the wheel
radii, track width and gyro scale and bias that remove them. The log is a CSV with a header: ``t``, the wheel angles
``left`` and ``right`` in radians (encoder ticks over ticks per turn, times 2 pi), the true pose ``x``, ``y``, ``yaw``
(motion capture, or physics.run's rows), and optionally ``gyro_z`` in rad/s. Per interval the true travel and turn are
fitted by least squares: travel = (r_r d_right + r_l d_left) / 2 and turn = (r_r d_right - r_l d_left) / b. Dead
reckoning is replayed with the nominal and the fitted values, and their end and RMS position errors are reported.
Standard library only."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
ROWS_MIN, ROWS_MAX = 10, 2_000_000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The log gave no result worth using."""


def _lsq2(a: list[tuple[float, float]], y: list[float]) -> tuple[float, float]:
    """Least squares for y = p a0 + q a1, by the 2x2 normal equations."""
    s00 = sum(r[0] * r[0] for r in a)
    s01 = sum(r[0] * r[1] for r in a)
    s11 = sum(r[1] * r[1] for r in a)
    t0 = sum(r[0] * v for r, v in zip(a, y))
    t1 = sum(r[1] * v for r, v in zip(a, y))
    det = s00 * s11 - s01 * s01
    if abs(det) < 1e-12 * max(s00 * s11, 1e-30):
        raise Failure("the log does not excite both wheels apart (drive straight and turn, both ways)")
    return (t0 * s11 - t1 * s01) / det, (s00 * t1 - s01 * t0) / det


def _wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def _replay(rows, r_l: float, r_r: float, b: float) -> dict[str, float]:
    x, y, th = rows[0]["x"], rows[0]["y"], rows[0]["yaw"]
    errs = []
    for prev, cur in zip(rows, rows[1:]):
        dl, dr = cur["left"] - prev["left"], cur["right"] - prev["right"]
        ds, dth = (r_r * dr + r_l * dl) / 2, (r_r * dr - r_l * dl) / b
        x += ds * math.cos(th + dth / 2)
        y += ds * math.sin(th + dth / 2)
        th += dth
        errs.append(math.hypot(x - cur["x"], y - cur["y"]))
    return {"end_error_m": round(errs[-1], 6), "rms_error_m": round(math.sqrt(sum(e * e for e in errs) / len(errs)), 6),
            "end_yaw_error_rad": round(abs(_wrap(th - rows[-1]["yaw"])), 6)}


def fit(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"log", "wheel_radius", "track_width"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    r0, b0 = float(params["wheel_radius"]), float(params["track_width"])
    with open(str(params["log"]), newline="") as handle:
        reader = csv.DictReader(handle)
        need = {"t", "left", "right", "x", "y", "yaw"}
        if not need <= set(reader.fieldnames or ()):
            raise Refusal(f"the log's header names {', '.join(sorted(need))} (and optionally gyro_z)")
        try:
            rows = [{k: float(v) for k, v in r.items() if k in need | {"gyro_z"} and v not in ("", None)} for r in reader]
        except ValueError as error:
            raise Refusal(f"the log holds a value that is not a number: {error}") from None
    if not ROWS_MIN <= len(rows) <= ROWS_MAX:
        raise Refusal(f"the log has {len(rows)} rows; {ROWS_MIN} to {ROWS_MAX}")
    a_s, y_s, a_t, y_t, gyro = [], [], [], [], []
    for prev, cur in zip(rows, rows[1:]):
        dl, dr = cur["left"] - prev["left"], cur["right"] - prev["right"]
        dx, dy, dth = cur["x"] - prev["x"], cur["y"] - prev["y"], _wrap(cur["yaw"] - prev["yaw"])
        heading = prev["yaw"] + dth / 2
        a_s.append((dr / 2, dl / 2))
        y_s.append(dx * math.cos(heading) + dy * math.sin(heading))
        a_t.append((dr, -dl))
        y_t.append(dth)
        dt = cur["t"] - prev["t"]
        if "gyro_z" in cur and dt > 0:
            gyro.append((cur["gyro_z"], dth / dt))
    r_r, r_l = _lsq2(a_s, y_s)
    k_r, k_l = _lsq2(a_t, y_t)
    b = (r_r / k_r + r_l / k_l) / 2
    nominal, fitted = _replay(rows, r0, r0, b0), _replay(rows, r_l, r_r, b)
    report = {"op": "measure.odometry", "rows": len(rows),
              "nominal": {"wheel_radius_left": r0, "wheel_radius_right": r0, "track_width": b0, **nominal},
              "fitted": {"wheel_radius_left": round(r_l, 6), "wheel_radius_right": round(r_r, 6), "track_width": round(b, 6),
                         **fitted},
              "improvement": round(1 - fitted["rms_error_m"] / nominal["rms_error_m"], 4) if nominal["rms_error_m"] else 0.0}
    if len(gyro) >= ROWS_MIN:
        n = len(gyro)
        mg, mt = sum(g for g, _ in gyro) / n, sum(t for _, t in gyro) / n
        var = sum((g - mg) ** 2 for g, _ in gyro)
        scale = sum((g - mg) * (t - mt) for g, t in gyro) / var if var > 1e-12 else 1.0
        bias = mt - scale * mg
        before = math.sqrt(sum((g - t) ** 2 for g, t in gyro) / n)
        after = math.sqrt(sum((scale * g + bias - t) ** 2 for g, t in gyro) / n)
        report["imu"] = {"gyro_scale": round(scale, 6), "gyro_bias_rad_s": round(bias, 6),
                         "rms_residual_before_rad_s": round(before, 6), "rms_residual_after_rad_s": round(after, 6)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "odometry.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"rms_before": nominal["rms_error_m"], "rms_after": fitted["rms_error_m"], "track_width": round(b, 6)}
