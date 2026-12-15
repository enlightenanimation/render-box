"""``orbit.transfer`` and ``orbit.tle``: the planning and the seeding around ``orbit.run``.

    python orbit_plan.py transfer <spec json>
    python orbit_plan.py tle <spec json>

``transfer`` plans a two-burn transfer between two bodies of an ``orbit.json`` (``render.orbit.v1``): each body's
state is carried to its time by two-body Kepler motion about ``center`` (the most massive body unless named), and
Lambert's problem (universal variables, one revolution, prograde unless ``retrograde``) gives the transfer orbit
from ``body`` at ``depart`` to ``target``'s position ``tof`` seconds later. ``tof_values`` scans several flight
times (a cut of a porkchop plot) and keeps the cheapest. It writes ``out/orbit.json``, the input with the departure
burn (and with ``rendezvous`` the arrival burn that matches the target's velocity) appended to ``burns``, ready for
``orbit.run`` to check the plan against the full many-body system, and ``out/transfer.json`` (``dv1``, ``dv2``,
``dv_total_mps``, the transfer orbit's ``a_m`` and ``e``, ``miss_two_body_m`` and one row per scanned flight time).

``tle`` reads two-line element sets (a .txt of TLEs, an optional name line before each pair, as CelesTrak and
Space-Track serve them) with SGP4 (python-sgp4, the Vallado et al. 2006 reference code) at one moment: the latest
epoch in the file plus ``offset_s``. It writes ``out/orbit.json``, Earth at the origin and each satellite's position
and velocity in metres in the TEME frame (quasi-inertial: right for ``orbit.run``'s point-mass Earth over hours; it
leaves out drag, J2 and the Moon, which SGP4 includes), and ``out/states.json`` (each satellite's epoch, age of its
elements in days and SGP4 error code). A satellite SGP4 rejects is named, not dropped silently.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

MU_EARTH = 3.986004418e14
R_EARTH = 6.371e6
G_SI = 6.674e-11
TOF_MAX = 64
SATS_MAX = 2_000


def stumpff(z: float) -> tuple[float, float]:
    """Stumpff's C(z) and S(z)."""
    if z > 1e-8:
        s = math.sqrt(z)
        return (1 - math.cos(s)) / z, (s - math.sin(s)) / s ** 3
    if z < -1e-8:
        s = math.sqrt(-z)
        return (math.cosh(s) - 1) / -z, (math.sinh(s) - s) / s ** 3
    return 0.5 - z / 24 + z * z / 720, 1 / 6 - z / 120 + z * z / 5040


def kepler(r0: np.ndarray, v0: np.ndarray, dt: float, mu: float) -> tuple[np.ndarray, np.ndarray]:
    """Two-body state after ``dt`` by the universal variable (Newton on chi)."""
    if dt == 0:
        return r0.copy(), v0.copy()
    r0n = float(np.linalg.norm(r0))
    vr0 = float(r0 @ v0) / r0n
    alpha = 2 / r0n - float(v0 @ v0) / mu
    sm = math.sqrt(mu)
    chi = sm * abs(alpha) * dt if abs(alpha) > 1e-12 else sm * dt / r0n
    for _ in range(200):
        z = alpha * chi * chi
        c, s = stumpff(z)
        f = r0n * vr0 / sm * chi * chi * c + (1 - alpha * r0n) * chi ** 3 * s + r0n * chi - sm * dt
        df = r0n * vr0 / sm * chi * (1 - alpha * chi * chi * s) + (1 - alpha * r0n) * chi * chi * c + r0n
        step = f / df
        chi -= step
        if abs(step) < 1e-10 * max(1.0, abs(chi)):
            break
    z = alpha * chi * chi
    c, s = stumpff(z)
    f = 1 - chi * chi / r0n * c
    g = dt - chi ** 3 / sm * s
    r = f * r0 + g * v0
    rn = float(np.linalg.norm(r))
    fdot = sm / (rn * r0n) * (alpha * chi ** 3 * s - chi)
    gdot = 1 - chi * chi / rn * c
    return r, fdot * r0 + gdot * v0


def lambert(r1: np.ndarray, r2: np.ndarray, tof: float, mu: float, prograde: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """Velocities at r1 and r2 of the single-revolution conic from r1 to r2 in ``tof`` (universal variables)."""
    n1, n2 = float(np.linalg.norm(r1)), float(np.linalg.norm(r2))
    cos_t = max(-1.0, min(1.0, float(r1 @ r2) / (n1 * n2)))
    theta = math.acos(cos_t)
    if (np.cross(r1, r2)[2] < 0) == prograde:
        theta = 2 * math.pi - theta
    if abs(1 - math.cos(theta)) < 1e-12 or abs(math.sin(theta)) < 1e-9:
        P.fail("the two positions are 0 or 180 degrees apart, where Lambert's plane is undefined: shift depart or tof")
    a = math.sin(theta) * math.sqrt(n1 * n2 / (1 - math.cos(theta)))

    def y(z: float) -> float:
        c, s = stumpff(z)
        return n1 + n2 + a * (z * s - 1) / math.sqrt(c)

    def big_f(z: float) -> float:
        c, s = stumpff(z)
        yz = y(z)
        return (yz / c) ** 1.5 * s + a * math.sqrt(yz) - math.sqrt(mu) * tof

    lo = -4 * math.pi ** 2
    while y(lo) < 0:
        lo += 0.1
    hi = 4 * math.pi ** 2 - 1e-6
    if big_f(lo) > 0 or big_f(hi) < 0:
        P.fail("no single-revolution transfer takes this flight time: lengthen or shorten tof")
    for _ in range(300):
        mid = (lo + hi) / 2
        if big_f(mid) < 0:
            lo = mid
        else:
            hi = mid
    yz = y((lo + hi) / 2)
    f = 1 - yz / n1
    g = a * math.sqrt(yz / mu)
    gdot = 1 - yz / n2
    return (r2 - f * r1) / g, (gdot * r2 - r1) / g


def elements(r: np.ndarray, v: np.ndarray, mu: float) -> tuple[float | None, float]:
    """Semi-major axis (None when unbound) and eccentricity."""
    rn = float(np.linalg.norm(r))
    energy = float(v @ v) / 2 - mu / rn
    e_vec = ((float(v @ v) - mu / rn) * r - float(r @ v) * v) / mu
    return (-mu / (2 * energy) if energy < 0 else None), float(np.linalg.norm(e_vec))


def transfer(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    import orbit as O  # noqa: PLC0415 - orbit.run's own reader, so the plan reads the file the run will
    params = spec["params"]
    path = params["orbit"]
    sys_ = O.read_orbit(path)
    ids = sys_["ids"]
    for key in ("body", "target"):
        if params[key] not in ids:
            P.fail(f"params.{key} names one of the bodies: {', '.join(ids[:20])}")
    center = params.get("center") or ids[int(np.argmax(sys_["mass"]))]
    if center not in ids or center in (params["body"], params["target"]):
        P.fail("params.center names a third body, the one both orbit")
    ib, it, ic = ids.index(params["body"]), ids.index(params["target"]), ids.index(center)
    mu = sys_["G"] * float(sys_["mass"][ic] + sys_["mass"][ib])
    rel = lambda i: (sys_["pos"][i] - sys_["pos"][ic], sys_["vel"][i] - sys_["vel"][ic])  # noqa: E731
    depart = float(params.get("depart", 0.0))
    tofs = [float(x) for x in params.get("tof_values", [])] or [float(params["tof"])]
    prograde = not params.get("retrograde", False)
    r1, vb = kepler(*rel(ib), depart, mu)
    rows = []
    for tof in tofs:
        r2, vt = kepler(*rel(it), depart + tof, mu)
        v1, v2 = lambert(r1, r2, tof, mu, prograde)
        dv1, dv2 = v1 - vb, vt - v2
        total = float(np.linalg.norm(dv1) + (np.linalg.norm(dv2) if params.get("rendezvous") else 0.0))
        rows.append({"tof_s": tof, "dv1": dv1, "dv2": dv2, "v1": v1, "r2": r2, "dv_total_mps": total})
    best = min(rows, key=lambda r: r["dv_total_mps"])
    end, _ = kepler(r1, best["v1"], best["tof_s"], mu)
    a_m, ecc = elements(r1, best["v1"], mu)
    doc = json.loads(Path(path).read_text())
    burns = list(doc.get("burns", []))
    burns.append({"body": params["body"], "t": depart, "dv": [P._f(x) for x in best["dv1"]]})
    if params.get("rendezvous"):
        burns.append({"body": params["body"], "t": depart + best["tof_s"], "dv": [P._f(x) for x in best["dv2"]]})
    doc["burns"] = burns
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "orbit.json").write_text(json.dumps(doc, indent=1))
    out = {"body": params["body"], "target": params["target"], "center": center, "depart_s": depart,
           "tof_s": best["tof_s"], "dv1": [P._f(x) for x in best["dv1"]], "dv2": [P._f(x) for x in best["dv2"]],
           "dv_total_mps": P._f(best["dv_total_mps"]), "a_m": None if a_m is None else P._f(a_m), "e": P._f(ecc),
           "miss_two_body_m": P._f(float(np.linalg.norm(end - best["r2"]))), "rendezvous": bool(params.get("rendezvous")),
           "scan": [{"tof_s": r["tof_s"], "dv_total_mps": P._f(r["dv_total_mps"])} for r in rows]}
    (P.OUT / "transfer.json").write_text(json.dumps(out, sort_keys=True, indent=1))
    report = {"op": "orbit.transfer", "engine": "numpy universal-variable Lambert and Kepler", "dv_total_mps":
              out["dv_total_mps"], "tof_s": out["tof_s"], "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def read_tles(text: str) -> list[tuple[str, str, str]]:
    """(name, line1, line2) for each set; a set without a name line is named by its catalogue number."""
    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip()]
    sets, name, i = [], None, 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("1 ") and i + 1 < len(lines) and lines[i + 1].startswith("2 "):
            sets.append((name or ln[2:7].strip(), ln, lines[i + 1]))
            name, i = None, i + 2
        else:
            name, i = ln.strip()[:64], i + 1
    return sets


def tle(spec: Mapping[str, Any], api: Any = None) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    if api is None:
        from sgp4 import api  # noqa: PLC0415 - the image's python-sgp4; a test passes a stand-in
    try:
        sets = read_tles(Path(params["tle"]).read_text(errors="replace"))
    except OSError as e:
        P.fail(f"tle cannot be read: {e}")
    if not 1 <= len(sets) <= SATS_MAX:
        P.fail(f"tle holds 1 to {SATS_MAX:,} two-line element sets (lines starting 1 and 2)")
    sats = [(n, api.Satrec.twoline2rv(l1, l2)) for n, l1, l2 in sets]
    jd_at = max(s.jdsatepoch + s.jdsatepochF for _, s in sats) + float(params.get("offset_s", 0.0)) / 86400
    jd, fr = math.floor(jd_at - 0.5) + 0.5, jd_at - (math.floor(jd_at - 0.5) + 0.5)
    mass = float(params.get("mass", 500.0))
    bodies = [{"id": "earth", "mass": MU_EARTH / G_SI, "pos": [0, 0, 0], "vel": [0, 0, 0], "radius": R_EARTH}]
    states, failed, used = [], [], set()
    for name, sat in sats:
        err, r, v = sat.sgp4(jd, fr)
        bid = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name)[:60] or "sat"
        while bid in used:
            bid += "_"
        age = jd_at - (sat.jdsatepoch + sat.jdsatepochF)
        states.append({"id": bid, "name": name, "sgp4_error": int(err), "elements_age_days": P._f(age)})
        if err:
            failed.append(name)
            continue
        used.add(bid)
        bodies.append({"id": bid, "mass": mass, "pos": [P._f(x * 1000) for x in r], "vel": [P._f(x * 1000) for x in v],
                       "radius": 1.0})
    if len(bodies) == 1:
        P.fail(f"SGP4 rejected every satellite (errors: {', '.join(str(s['sgp4_error']) for s in states[:10])}); "
               "the elements may be decayed or the offset too long")
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "orbit.json").write_text(json.dumps({"schema": "render.orbit.v1", "G": G_SI, "frame": "TEME",
                                                  "jd": P._f(jd_at), "bodies": bodies, "burns": []}, indent=1))
    (P.OUT / "states.json").write_text(json.dumps({"jd": P._f(jd_at), "satellites": states, "rejected": failed},
                                                  sort_keys=True, indent=1))
    report = {"op": "orbit.tle", "engine": "python-sgp4", "satellites": len(bodies) - 1, "rejected": len(failed),
              "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("transfer", "tle"):
        print("usage: orbit_plan.py transfer|tle <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: (transfer if argv[0] == "transfer" else tle)(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
