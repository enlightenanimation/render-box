"""``measure.dynamics``: the joint torques, joint power, contact forces and the base reaction a recorded motion needs,
by MuJoCo's inverse dynamics on each sample of a ``physics.run`` or ``physics.batch`` trace (or a motion of joint
angles over time).

    python dynamics.py measure <spec json>

For each sample the trace gives ``qpos`` and ``qvel``; ``qacc`` is the central difference of ``qvel`` over ``t``.
``mj_inverse`` returns the generalised force the motion needs (``qfrc_inverse``: gravity, inertia, passive springs and
damping, and the soft contacts the pose implies), which is read per joint; ``mj_rnePostConstraint`` gives each
body's interaction force with its parent, read for the bodies attached to the world (the base reaction). A torque
limit is the actuator's ``forcerange`` (or ``ctrlrange`` times ``gear`` for a motor) on the joint it drives, or a
``limits`` .json {"<joint>": newton-metres}.

Outputs: ``out/dynamics.npz`` (``t``, ``torque`` [sample, dof], ``power`` [sample, dof], ``contact_normal_N``
[sample], ``base_force`` [sample, 3], ``base_torque`` [sample, 3], ``dof_names``), ``out/metrics.json`` (per joint
``peak_Nm``, ``rms_Nm``, ``work_J``, ``limit_Nm`` and ``over_limit_share``; ``contact_normal_peak_N``,
``base_force_peak_N``, ``within_limits`` the blocker) and ``out/report.json``.

**A second engine checks the first.** Pinocchio (BSD-3-Clause, in the image beside MuJoCo) reads the same MJCF and
computes the rigid-body torque of every sample by its recursive Newton-Euler algorithm (``pinocchio.rnea``); MuJoCo's
own rigid-body part is ``M(q) qacc + qfrc_bias`` without the rotor armature (contacts, springs and damping are left
out of both). ``cross_check`` in the metrics gives the largest gap a joint and over all (``max_gap_Nm``) and the
gap relative to the largest torque (``relative_gap``), a warning above 1e-3: two engines that agree on one motion
make a model fault (a wrong inertia, axis or frame) show as a gap instead of a believed number. Hinge and slide
joints are compared by name; a model with a free or ball joint, or one Pinocchio cannot read, is skipped with the
reason.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

SAMPLES_MAX = 200_000


def limits_from_model(m: Any, mujoco: Any) -> dict[int, float]:
    """The torque each driven joint may give: forcerange when limited, else |ctrlrange| x gear for a motor."""
    out: dict[int, float] = {}
    for a in range(m.nu):
        if m.actuator_trntype[a] != mujoco.mjtTrn.mjTRN_JOINT:
            continue
        j = int(m.actuator_trnid[a, 0])
        gear = abs(float(m.actuator_gear[a, 0]))
        if m.actuator_forcelimited[a]:
            lim = float(np.max(np.abs(m.actuator_forcerange[a])))
        elif m.actuator_ctrllimited[a]:
            lim = float(np.max(np.abs(m.actuator_ctrlrange[a]))) * gear
        else:
            continue
        out[j] = out.get(j, 0.0) + lim
    return out


CROSS_WARN = 1e-3


def cross_check(model_path: str, m: Any, mujoco: Any, qpos: np.ndarray, qvel: np.ndarray, qacc: np.ndarray,
                pin: Any = None) -> dict[str, Any]:
    """Pinocchio's RNEA torque against MuJoCo's rigid-body torque over every sample, joint by joint."""
    if any(int(m.jnt_type[j]) in (0, 1) for j in range(m.njnt)):
        return {"engine": "pinocchio.rnea", "skipped": "a free or ball joint: the two engines write its "
                "orientation and velocity in different frames; hinge and slide models are compared"}
    if pin is None:
        try:
            import pinocchio as pin  # noqa: PLC0415 - the image's Pinocchio
        except ImportError:
            return {"engine": "pinocchio.rnea", "skipped": "Pinocchio is not in this image"}
    try:
        pm = pin.buildModelFromMJCF(model_path)
    except Exception as e:  # noqa: BLE001 - Pinocchio's own parser message names what it cannot read
        return {"engine": "pinocchio.rnea", "skipped": f"Pinocchio could not read the model: {str(e)[:200]}"}
    pm.gravity.linear = np.asarray(m.opt.gravity, dtype=np.float64)
    if hasattr(pm, "armature"):
        pm.armature = np.zeros(pm.nv)
    pd = pm.createData()
    pairs = []
    for j in range(m.njnt):
        name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j)
        if name and pm.existJointName(name):
            pj = pm.joints[pm.getJointId(name)]
            pairs.append((name, int(m.jnt_qposadr[j]), int(m.jnt_dofadr[j]), int(pj.idx_q), int(pj.idx_v)))
    if not pairs or len(pairs) != pm.njoints - 1 or pm.nq != pm.nv:
        return {"engine": "pinocchio.rnea", "skipped": f"Pinocchio read {pm.njoints - 1} joints of which {len(pairs)} "
                f"match the model's {m.njnt} by name"}
    d = mujoco.MjData(m)
    mj_tau, pin_tau = np.zeros((len(qpos), len(pairs))), np.zeros((len(qpos), len(pairs)))
    mqacc = np.zeros(m.nv)
    for s in range(len(qpos)):
        d.qpos[:], d.qvel[:] = qpos[s], qvel[s]
        mujoco.mj_forward(m, d)
        mujoco.mj_mulM(m, d, mqacc, qacc[s])
        rigid = mqacc - m.dof_armature * qacc[s] + d.qfrc_bias
        q, v, a = np.zeros(pm.nq), np.zeros(pm.nv), np.zeros(pm.nv)
        for _, mq, mv, pq, pv in pairs:
            q[pq], v[pv], a[pv] = qpos[s][mq], qvel[s][mv], qacc[s][mv]
        tau = np.asarray(pin.rnea(pm, pd, q, v, a))
        mj_tau[s] = [rigid[mv] for _, _, mv, _, _ in pairs]
        pin_tau[s] = [tau[pv] for _, _, _, _, pv in pairs]
    gap = np.abs(mj_tau - pin_tau)
    scale = max(float(np.abs(mj_tau).max()), 1e-9)
    worst = float(gap.max())
    return {"engine": "pinocchio.rnea", "version": str(getattr(pin, "__version__", "")),
            "joints": {name: P._f(gap[:, k].max()) for k, (name, *_rest) in enumerate(pairs)},
            "max_gap_Nm": P._f(worst), "relative_gap": P._f(worst / scale),
            "agree": bool(worst / scale <= CROSS_WARN), "warn_above": CROSS_WARN}


def measure(spec: Mapping[str, Any], mujoco: Any = None) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    if mujoco is None:
        import mujoco  # noqa: PLC0415 - the image's MuJoCo; a test passes a stand-in
    try:
        m = mujoco.MjModel.from_xml_path(params["model"])
    except Exception as e:  # noqa: BLE001 - MuJoCo's own compile message names the fault
        P.fail(f"model does not compile: {str(e)[:300]}")
    trace = P.read_trace(Path(params["trace"]))
    row = int(params.get("row", 0))
    if not 0 <= row < len(trace["row_id"]):
        P.fail(f"params.row is a row index below {len(trace['row_id'])}")
    qpos, qvel, t = trace["qpos"][row], trace["qvel"][row], np.asarray(trace["t"], dtype=np.float64)
    if qpos.shape[-1] != m.nq or qvel.shape[-1] != m.nv:
        P.fail(f"the trace has {qpos.shape[-1]} positions and {qvel.shape[-1]} velocities where the model has "
               f"{m.nq} and {m.nv}: name the model the trace was run in")
    n = len(t)
    if not 3 <= n <= SAMPLES_MAX or np.any(np.diff(t) <= 0):
        P.fail(f"the trace has 3 to {SAMPLES_MAX:,} samples with rising times")
    qacc = np.gradient(qvel, t, axis=0)
    d = mujoco.MjData(m)
    torque = np.zeros((n, m.nv))
    contact = np.zeros(n)
    base_f = np.zeros((n, 3))
    base_t = np.zeros((n, 3))
    roots = [b for b in range(1, m.nbody) if int(m.body_parentid[b]) == 0]
    force6 = np.zeros(6)
    for s in range(n):
        d.qpos[:], d.qvel[:], d.qacc[:] = qpos[s], qvel[s], qacc[s]
        mujoco.mj_inverse(m, d)
        torque[s] = d.qfrc_inverse
        total = 0.0
        for c in range(d.ncon):
            mujoco.mj_contactForce(m, d, c, force6)
            total += abs(float(force6[0]))
        contact[s] = total
        mujoco.mj_rnePostConstraint(m, d)
        for b in roots:
            base_t[s] += d.cfrc_int[b, :3]
            base_f[s] += d.cfrc_int[b, 3:]
    power = torque * qvel
    names = []
    for j in range(m.njnt):
        name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, j) or f"joint{j}"
        width = {0: 6, 1: 3}.get(int(m.jnt_type[j]), 1)
        names += [name] if width == 1 else [f"{name}[{k}]" for k in range(width)]
    from_model = limits_from_model(m, mujoco)
    given = {}
    if "limits" in params:
        try:
            given = json.loads(Path(params["limits"]).read_text())
        except (OSError, ValueError) as e:
            P.fail(f"limits is not JSON: {str(e)[:200]}")
        if not isinstance(given, dict) or not all(isinstance(v, (int, float)) and v > 0 for v in given.values()):
            P.fail("limits is {\"<joint>\": a torque limit in newton-metres above 0}")
    joints, ok = {}, True
    for j in range(m.njnt):
        if int(m.jnt_type[j]) not in (2, 3):     # hinge and slide joints carry one torque
            continue
        dof = int(m.jnt_dofadr[j])
        name = names[dof]
        lim = given.get(name, from_model.get(j))
        tau = torque[:, dof]
        over = float(np.mean(np.abs(tau) > lim)) if lim else None
        ok = ok and (over is None or over == 0.0)
        joints[name] = {"peak_Nm": P._f(np.abs(tau).max()), "rms_Nm": P._f(np.sqrt(np.mean(tau ** 2))),
                        "work_J": P._f(np.trapezoid(power[:, dof], t) if hasattr(np, "trapezoid")
                                       else np.trapz(power[:, dof], t)),
                        "limit_Nm": P._f(lim) if lim else None, "over_limit_share": P._f(over) if over is not None else None}
    metrics = {"joints": joints, "contact_normal_peak_N": P._f(contact.max()),
               "base_force_peak_N": P._f(np.linalg.norm(base_f, axis=1).max()), "within_limits": bool(ok),
               "samples": n, "row": row,
               "cross_check": cross_check(params["model"], m, mujoco, qpos, qvel, qacc)
               if hasattr(mujoco, "mj_mulM") else {"engine": "pinocchio.rnea", "skipped": "no MuJoCo mass matrix"}}
    P.OUT.mkdir(exist_ok=True)
    P.write_trace({"t": t, "torque": torque, "power": power, "contact_normal_N": contact, "base_force": base_f,
                   "base_torque": base_t, "dof_names": np.asarray(names)}, P.OUT / "dynamics.npz")
    (P.OUT / "metrics.json").write_text(json.dumps(metrics, sort_keys=True, indent=1))
    report = {"op": "measure.dynamics", "engine": "MuJoCo mj_inverse", "versions": {"mujoco": getattr(mujoco, "__version__", "")},
              "units": {"torque": "N m", "force": "N", "power": "W", "work": "J"}, "samples": n,
              "within_limits": metrics["within_limits"], "cross_check": metrics["cross_check"].get("agree"),
              "s_call": round(time.perf_counter() - started, 4)}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "measure":
        print("usage: dynamics.py measure <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: measure(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
