"""Opt-in Render Box pack for robotics control, sim crosscheck, industrial engineering, and metrology.

Stdlib-only and cloud-free: imports no ``numpy``, ``scipy``, ``mujoco``, cloud SDK, or
private runtime module. Callers add ``V029_ENGINEERING_PACK`` explicitly via
``ops.build_table((ops.CORE, V029_ENGINEERING_PACK))``.
"""
from __future__ import annotations

import os
from typing import Any

from .. import ops
from ..protocol import Param
from .call_inputs import one_input, refuse, refuse_overwrite, tool

_WORKER_DIR = os.path.dirname(os.path.abspath(__file__))
ROBOTICS_CONTROL_PY = os.path.join(_WORKER_DIR, "robotics_control.py")
SIM_CROSSCHECK_PY = os.path.join(_WORKER_DIR, "sim_crosscheck.py")
MJX_AUDIT_PY = os.path.join(_WORKER_DIR, "mjx_audit.py")
ENGINEERING_SIM_PY = os.path.join(_WORKER_DIR, "engineering_sim.py")
MESH_METROLOGY_PY = os.path.join(_WORKER_DIR, "mesh_metrology.py")

TRAJECTORY_VERBS = ("scurve", "toppra")
CONTROL_SYNTH_VERBS = ("dlqr", "mpc")
CROSSCHECK_VERBS = ("convergence", "compare", "margins")
STRUCTURAL_VERBS = ("section", "truss", "beam")
MULTIPHYSICS_VERBS = ("heat1d", "heat2d", "pipe_network", "mna_dc", "mna_transient")
METROLOGY_VERBS = ("quality", "deviation")

_RESULT_OUTS = ("out/result.json", "out/report.json")
_CROSSCHECK_OUTS = ("out/crosscheck.json", "out/report.json")
_AUDIT_OUTS = ("out/audit.json", "out/report.json")
_SOLUTION_OUTS = ("out/solution.json", "out/report.json")
_METROLOGY_OUTS = ("out/metrology.json", "out/report.json")

_MJX_AUDIT_WRAPPER = (
    "import json, pathlib, subprocess, sys\n"
    "script, model, out_raw, *extra = sys.argv[1:]\n"
    "out_dir = pathlib.Path(out_raw)\n"
    "out_dir.mkdir(parents=True, exist_ok=True)\n"
    "proc = subprocess.run([sys.executable, '-I', script, model, *extra], capture_output=True, text=True)\n"
    "try:\n"
    "    payload = json.loads(proc.stdout)\n"
    "except ValueError:\n"
    "    sys.stderr.write(proc.stderr or proc.stdout or f'mjx_audit failed with exit {proc.returncode}\\n')\n"
    "    raise SystemExit(proc.returncode if proc.returncode else 2)\n"
    "if proc.returncode not in (0, 1):\n"
    "    msg = payload.get('error') if isinstance(payload, dict) else None\n"
    "    sys.stderr.write((msg or proc.stderr or f'mjx_audit error (exit {proc.returncode})') + '\\n')\n"
    "    raise SystemExit(proc.returncode)\n"
    "(out_dir / 'audit.json').write_text(json.dumps(payload, indent=2, sort_keys=True) + '\\n', encoding='utf-8')\n"
    "summary = payload.get('summary') if isinstance(payload, dict) else {}\n"
    "report = {\n"
    "    'schema': 'render.mjx_audit.report.v1',\n"
    "    'verb': 'audit',\n"
    "    'model': model,\n"
    "    'compatible': bool(payload.get('compatible')) if isinstance(payload, dict) else False,\n"
    "    'status': payload.get('status') if isinstance(payload, dict) else 'unknown',\n"
    "    'ok': bool(payload.get('compatible')) if isinstance(payload, dict) else False,\n"
    "    'exit_code': proc.returncode,\n"
    "    'summary': summary,\n"
    "}\n"
    "(out_dir / 'report.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\\n', encoding='utf-8')\n"
)


def _spec_cli_command(
    call: Any,
    script_path: str,
    allowed_verbs: tuple[str, ...],
    outputs: tuple[str, ...],
    *,
    optional_xml_param: str | None = None,
) -> list[str]:
    verb = call.params.get("verb")
    if verb not in allowed_verbs:
        raise refuse(f"params.verb must be one of {', '.join(allowed_verbs)}")
    spec_path = one_input(call, "spec")
    if not spec_path.lower().endswith(".json"):
        raise refuse("params.spec must be a .json file")
    if optional_xml_param is not None and optional_xml_param in call.params:
        xml_path = one_input(call, optional_xml_param)
        if not xml_path.lower().endswith(".xml"):
            raise refuse(f"params.{optional_xml_param} must be a .xml file")
    refuse_overwrite(call, *outputs)
    return [tool(call, "python.gfx"), "-I", script_path, verb, spec_path, "out"]


def robot_trajectory_command(call: Any) -> list[str]:
    """``robot.trajectory`` command via ``worker/robotics_control.py`` (``scurve|toppra``)."""
    return _spec_cli_command(call, ROBOTICS_CONTROL_PY, TRAJECTORY_VERBS, _RESULT_OUTS)


def robot_control_synth_command(call: Any) -> list[str]:
    """``robot.control_synth`` command via ``worker/robotics_control.py`` (``dlqr|mpc``)."""
    return _spec_cli_command(call, ROBOTICS_CONTROL_PY, CONTROL_SYNTH_VERBS, _RESULT_OUTS)


def robot_crosscheck_command(call: Any) -> list[str]:
    """``robot.crosscheck`` command via ``worker/sim_crosscheck.py`` (``convergence|compare|margins``)."""
    return _spec_cli_command(
        call,
        SIM_CROSSCHECK_PY,
        CROSSCHECK_VERBS,
        _CROSSCHECK_OUTS,
        optional_xml_param="model",
    )


def robot_mjx_audit_command(call: Any) -> list[str]:
    """``robot.mjx_audit`` command wrapping ``worker/mjx_audit.py`` CLI."""
    model_path = one_input(call, "model")
    if not model_path.lower().endswith(".xml"):
        raise refuse("params.model must be a .xml MJCF file")
    refuse_overwrite(call, *_AUDIT_OUTS)
    argv = [tool(call, "python.gfx"), "-I", "-c", _MJX_AUDIT_WRAPPER, MJX_AUDIT_PY, model_path, "out"]
    if "max_explicit_pairs" in call.params:
        val = call.params["max_explicit_pairs"]
        if isinstance(val, bool) or not isinstance(val, int) or val < 0:
            raise refuse("params.max_explicit_pairs must be a non-negative integer")
        argv += ["--max-explicit-pairs", str(val)]
    if "max_hull_vertices" in call.params:
        val = call.params["max_hull_vertices"]
        if isinstance(val, bool) or not isinstance(val, int) or val < 3:
            raise refuse("params.max_hull_vertices must be an integer >= 3")
        argv += ["--max-hull-vertices", str(val)]
    return argv


def eng_structural_command(call: Any) -> list[str]:
    """``eng.structural`` command via ``worker/engineering_sim.py`` (``section|truss|beam``)."""
    return _spec_cli_command(call, ENGINEERING_SIM_PY, STRUCTURAL_VERBS, _SOLUTION_OUTS)


def eng_multiphysics_command(call: Any) -> list[str]:
    """``eng.multiphysics`` command via ``worker/engineering_sim.py``."""
    return _spec_cli_command(call, ENGINEERING_SIM_PY, MULTIPHYSICS_VERBS, _SOLUTION_OUTS)


def eng_metrology_command(call: Any) -> list[str]:
    """``eng.metrology`` command via ``worker/mesh_metrology.py`` (``quality|deviation``)."""
    return _spec_cli_command(call, MESH_METROLOGY_PY, METROLOGY_VERBS, _METROLOGY_OUTS)


V029_ENGINEERING_PACK = ops.Pack(
    "v029_engineering",
    (
        ops.cpu_row(
            "robot.trajectory",
            model_output=ops.NO_MODEL,
            state=ops.DERIVED,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            command=robot_trajectory_command,
            declared=_RESULT_OUTS,
            params={
                "verb": Param("enum", required=True, choices=TRAJECTORY_VERBS),
                "spec": Param("input", required=True),
            },
            est=ops.estimate(
                2.0,
                "call",
                "design estimate, not yet measured: pure NumPy/SciPy trajectory solve on CPU",
            ),
            guidance=(
                "Plans bounded multi-axis robotics joint trajectories with pure NumPy/SciPy "
                "(worker/robotics_control.py). verb scurve solves synchronized 7-segment jerk-limited "
                "rest-to-rest S-curves (q0, q1, v_max, a_max, j_max, optional dt, backend); verb toppra "
                "solves TOPP-RA style reachability path time-parameterization (waypoints, v_max, a_max, "
                "optional tau_max, inertia, dt, n_grid). spec names the JSON parameter file. "
                "Writes out/result.json and out/report.json."
            ),
        ),
        ops.cpu_row(
            "robot.control_synth",
            model_output=ops.NO_MODEL,
            state=ops.DERIVED,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            command=robot_control_synth_command,
            declared=_RESULT_OUTS,
            params={
                "verb": Param("enum", required=True, choices=CONTROL_SYNTH_VERBS),
                "spec": Param("input", required=True),
            },
            est=ops.estimate(
                3.0,
                "call",
                "design estimate, not yet measured: discrete Riccati or condensed QP solve on CPU",
            ),
            guidance=(
                "Synthesizes discrete-time linear robotics controllers with pure NumPy/SciPy "
                "(worker/robotics_control.py). verb dlqr solves the discrete-time algebraic Riccati LQR "
                "problem (A, B, Q, R, optional backend); verb mpc solves finite-horizon box-constrained "
                "linear MPC with automatic slack diagnostics (A, B, Q, R, horizon, x0, optional Q_f, "
                "u_min, u_max, x_min, x_max, x_ref, u_ref, slack_weight, constraint_tol, warm_start, "
                "backend). spec names the JSON parameter file. Writes out/result.json and out/report.json."
            ),
        ),
        ops.cpu_row(
            "robot.crosscheck",
            model_output=ops.NO_MODEL,
            state=ops.READS,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=900,
            default_wall=180,
            max_files=2,
            command=robot_crosscheck_command,
            declared=_CROSSCHECK_OUTS,
            params={
                "verb": Param("enum", required=True, choices=CROSSCHECK_VERBS),
                "spec": Param("input", required=True),
                "model": Param("input"),
            },
            est=ops.estimate(
                4.0,
                "call",
                "design estimate, not yet measured: MuJoCo multi-integrator rollout or trajectory check on CPU",
            ),
            guidance=(
                "Checks MuJoCo simulation accuracy and safety margins (worker/sim_crosscheck.py). "
                "verb convergence compares Euler, RK4, and implicitfast across timesteps against a fine "
                "RK4 reference (spec: model XML string or file path, optional duration_s, timesteps, "
                "initial_qpos, initial_qvel, max_energy_drift_ratio, max_qvel); verb compare computes "
                "time-aligned L2, RMSE, max error, and phase lag between two trajectories (ref_t, ref_q, "
                "test_t, test_q, optional tol_l2, tol_max, max_phase_lag_s); verb margins inspects joint "
                "clearance, actuator saturation, velocity spikes, and non-finite values (model, qpos_traj, "
                "qvel_traj, optional ctrl_traj). model optionally attaches an .xml input referenced by spec. "
                "Writes out/crosscheck.json and out/report.json."
            ),
        ),
        ops.cpu_row(
            "robot.mjx_audit",
            model_output=ops.NO_MODEL,
            state=ops.READS,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=300,
            default_wall=120,
            max_files=2,
            command=robot_mjx_audit_command,
            declared=_AUDIT_OUTS,
            params={
                "model": Param("input", required=True),
                "max_explicit_pairs": Param("int", minimum=0, maximum=100_000),
                "max_hull_vertices": Param("int", minimum=3, maximum=100_000),
            },
            est=ops.estimate(
                1.5,
                "call",
                "design estimate, not yet measured: pure-Python MJCF XML and collision-hull audit on CPU",
            ),
            guidance=(
                "Audits an MJCF .xml file for MJX and mujoco_warp compatibility using worker/mjx_audit.py. "
                "Checks elliptic/pyramidal cone, multiccd, condim 6, noslip_iterations, explicit contact "
                "pair counts (max_explicit_pairs), and collision mesh hull vertex counts "
                "(max_hull_vertices). Valid audits (compatible or incompatible) write out/audit.json and "
                "out/report.json and exit 0 so findings are always collected; unreadable or malformed XML "
                "exits non-zero."
            ),
        ),
        ops.cpu_row(
            "eng.structural",
            model_output=ops.NO_MODEL,
            state=ops.DERIVED,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            command=eng_structural_command,
            declared=_SOLUTION_OUTS,
            params={
                "verb": Param("enum", required=True, choices=STRUCTURAL_VERBS),
                "spec": Param("input", required=True),
            },
            est=ops.estimate(
                2.0,
                "call",
                "design estimate, not yet measured: NumPy/SciPy structural section, truss, or beam solve on CPU",
            ),
            guidance=(
                "Runs standalone NumPy/SciPy structural solvers (worker/engineering_sim.py). "
                "verb section computes 2D polygon cross-section properties with optional holes "
                "(vertices_2d, optional holes); verb truss solves 3D pin-jointed space trusses with Euler "
                "buckling and uniaxial yield safety factors (nodes, elements, supports, loads); verb beam "
                "solves 1D Euler-Bernoulli Hermite cubic beam FEA (length_m, E_pa, I_m4, n_elem, supports, "
                "loads, optional c_max_m). spec names the JSON parameter file. "
                "Writes out/solution.json and out/report.json."
            ),
        ),
        ops.cpu_row(
            "eng.multiphysics",
            model_output=ops.NO_MODEL,
            state=ops.DERIVED,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            command=eng_multiphysics_command,
            declared=_SOLUTION_OUTS,
            params={
                "verb": Param("enum", required=True, choices=MULTIPHYSICS_VERBS),
                "spec": Param("input", required=True),
            },
            est=ops.estimate(
                3.0,
                "call",
                "design estimate, not yet measured: NumPy/SciPy thermal, hydraulic, or MNA circuit solve on CPU",
            ),
            guidance=(
                "Runs standalone NumPy/SciPy multiphysics solvers (worker/engineering_sim.py). "
                "verb heat1d solves 1D transient Crank-Nicolson conduction; verb heat2d solves 2D steady "
                "Laplace/Poisson finite-volume conduction; verb pipe_network solves looped/branched "
                "hydraulics via Colebrook-White and the Global Gradient Algorithm; verb mna_dc solves "
                "linear DC circuits (R, V, I); verb mna_transient solves linear RLC transient circuits "
                "(R, C, L, V, I). spec names the JSON parameter file. "
                "Writes out/solution.json and out/report.json."
            ),
        ),
        ops.cpu_row(
            "eng.metrology",
            model_output=ops.NO_MODEL,
            state=ops.READS,
            cacheable=True,
            seats=ops.SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            command=eng_metrology_command,
            declared=_METROLOGY_OUTS,
            params={
                "verb": Param("enum", required=True, choices=METROLOGY_VERBS),
                "spec": Param("input", required=True),
            },
            est=ops.estimate(
                3.0,
                "call",
                "design estimate, not yet measured: NumPy/SciPy mesh topology or point-to-triangle deviation check on CPU",
            ),
            guidance=(
                "Runs standalone NumPy/SciPy 3D mesh metrology (worker/mesh_metrology.py). "
                "verb quality analyzes triangle topology, watertightness, winding consistency, signed "
                "volume, inertia tensor, and aspect-ratio histogram (vertices, faces, optional density); "
                "verb deviation computes exact point-to-triangle distances from scan_points to a "
                "reference mesh (ref_vertices, ref_faces, scan_points, optional tolerance). "
                "spec names the JSON parameter file. Writes out/metrology.json and out/report.json."
            ),
        ),
    ),
)

__all__ = [
    "CONTROL_SYNTH_VERBS",
    "CROSSCHECK_VERBS",
    "METROLOGY_VERBS",
    "MULTIPHYSICS_VERBS",
    "STRUCTURAL_VERBS",
    "TRAJECTORY_VERBS",
    "V029_ENGINEERING_PACK",
    "eng_metrology_command",
    "eng_multiphysics_command",
    "eng_structural_command",
    "robot_control_synth_command",
    "robot_crosscheck_command",
    "robot_mjx_audit_command",
    "robot_trajectory_command",
]
