"""A solver's smallest honest form, to copy and grow: one case, a closed-form answer, three or more resolutions and a
conserved quantity, written as ``out/errors.json`` in the form ``measure.convergence`` reads.

The case here is a unit mass on a unit spring stepped by velocity Verlet (second order; energy stays near its start).
Replace ``step``, ``exact`` and ``conserved`` with your scheme, keep the loop and the file. Run it in ``sandbox.run``
(NumPy only), then call ``measure.convergence`` with ``errors`` set to the written file.
"""
import json
import math
from pathlib import Path

import numpy as np

SCHEME_ORDER = 2          # the order the scheme should show: the gate compares the observed order with this
T_END = 2.0               # the time every resolution is compared at
STEPS = (50, 100, 200, 400)


def step(state: np.ndarray, dt: float) -> np.ndarray:
    """One velocity-Verlet step of x'' = -x; state is (x, v)."""
    x, v = state
    v_half = v - 0.5 * dt * x
    x_new = x + dt * v_half
    return np.array([x_new, v_half - 0.5 * dt * x_new])


def exact(t: float) -> np.ndarray:
    return np.array([math.cos(t), -math.sin(t)])


def conserved(state: np.ndarray) -> float:
    return 0.5 * float(state[0] ** 2 + state[1] ** 2)


def run(n: int) -> tuple[float, list[float]]:
    dt, state = T_END / n, exact(0.0)
    kept = [conserved(state)]
    for _ in range(n):
        state = step(state, dt)
        kept.append(conserved(state))
    return float(np.linalg.norm(state - exact(T_END))), kept


def main() -> None:
    levels, finest = [], []
    for n in STEPS:
        error, finest = run(n)
        levels.append({"h": T_END / n, "error": error})
    Path("out").mkdir(exist_ok=True)
    Path("out/errors.json").write_text(json.dumps(
        {"scheme_order": SCHEME_ORDER, "levels": levels, "conserved": {"name": "energy", "values": finest}}, indent=1))


if __name__ == "__main__":
    main()
