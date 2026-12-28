"""Industry-grade engineering solvers in pure NumPy/SciPy (cloud-free, standalone).

Provides exact analytical-grade solvers for:
- Structural FEA: 2D polygon section properties (Green's theorem, optional holes),
  3D space-truss direct stiffness solver with Euler buckling and von-Mises yield checks,
  and Euler-Bernoulli 2-DOF-per-node Hermite cubic beam FEA.
- Thermal engineering: 1D transient Crank-Nicolson conduction (Dirichlet, Neumann,
  convective Robin boundaries, exact control-volume energy balance) and 2D sparse
  steady-state Laplace/Poisson conduction.
- Industrial fluid hydraulics: Darcy-Weisbach friction via Colebrook-White Newton
  solver (Haaland initial guess) and Todini-Pilati Global Gradient Algorithm (GGA)
  loop/branch pipe network solver.
- SPICE-compatible circuit analysis: Modified Nodal Analysis (MNA) for DC
  (``R``, ``V``, ``I``) and transient (``R``, ``C``, ``L``, ``V``, ``I``) using
  trapezoidal or backward-Euler integration with energy balance diagnostics.

Optional third-party engineering backends (``skfem``, ``meshio``, ``CoolProp``,
``fluids``, ``thermo``, ``ngspice``, ``lcapy``, ``openmdao``) are probed safely via
``available_backends()`` and never required for any built-in solver.
"""

from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import importlib.util
import json
import math
import shutil
import sys
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from scipy import linalg, sparse
from scipy.sparse import linalg as splinalg

G_ACCEL = 9.80665

_OPTIONAL_BACKENDS: tuple[tuple[str, str, str, str], ...] = (
    ("skfem", "scikit-fem", "structural_fem", "python"),
    ("meshio", "meshio", "structural_fem", "python"),
    ("CoolProp", "CoolProp", "thermal_fluids", "python"),
    ("fluids", "fluids", "thermal_fluids", "python"),
    ("thermo", "thermo", "thermal_fluids", "python"),
    ("ngspice", "ngspice", "circuits", "python_or_cli"),
    ("lcapy", "lcapy", "circuits", "python"),
    ("openmdao", "openmdao", "mdao", "python"),
)

_GL3_XI = np.array([-math.sqrt(3.0 / 5.0), 0.0, math.sqrt(3.0 / 5.0)], dtype=float)
_GL3_W = np.array([5.0 / 9.0, 8.0 / 9.0, 5.0 / 9.0], dtype=float)


def _safe_version(dist_name: str) -> str | None:
    try:
        return importlib.metadata.version(dist_name)
    except Exception:
        return None


def _import_optional(module_name: str) -> Any | None:
    try:
        if importlib.util.find_spec(module_name) is None:
            return None
        return importlib.import_module(module_name)
    except Exception:
        return None


def available_backends() -> dict[str, dict[str, Any]]:
    """Probe optional engineering packages safely without importing heavy modules."""
    report: dict[str, dict[str, Any]] = {}
    for mod_name, dist_name, domain, kind in _OPTIONAL_BACKENDS:
        py_found = False
        try:
            py_found = importlib.util.find_spec(mod_name) is not None
        except Exception:
            py_found = False
        cli_path = shutil.which(mod_name) if kind == "python_or_cli" else None
        is_avail = bool(py_found or cli_path)
        entry: dict[str, Any] = {
            "available": is_avail,
            "version": _safe_version(dist_name) if py_found else None,
            "domain": domain,
            "source": "python_or_cli" if kind == "python_or_cli" else "python",
        }
        if kind == "python_or_cli":
            entry["executable"] = cli_path
        report[mod_name] = entry
    return report


def has_backend(name: str) -> bool:
    """Return True when the named optional backend is available in this environment."""
    return bool(available_backends().get(name, {}).get("available", False))


# ---------------------------------------------------------------------------
# Structural FEA
# ---------------------------------------------------------------------------


def _orient(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    return float((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))


def _on_segment(a: np.ndarray, b: np.ndarray, p: np.ndarray, tol: float) -> bool:
    return (
        min(a[0], b[0]) - tol <= p[0] <= max(a[0], b[0]) + tol
        and min(a[1], b[1]) - tol <= p[1] <= max(a[1], b[1]) + tol
    )


def _segments_intersect(
    a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray, tol: float
) -> bool:
    o1 = _orient(a, b, c)
    o2 = _orient(a, b, d)
    o3 = _orient(c, d, a)
    o4 = _orient(c, d, b)
    if (o1 > tol and o2 < -tol or o1 < -tol and o2 > tol) and (
        o3 > tol and o4 < -tol or o3 < -tol and o4 > tol
    ):
        return True
    if abs(o1) <= tol and _on_segment(a, b, c, tol):
        return True
    if abs(o2) <= tol and _on_segment(a, b, d, tol):
        return True
    if abs(o3) <= tol and _on_segment(c, d, a, tol):
        return True
    if abs(o4) <= tol and _on_segment(c, d, b, tol):
        return True
    return False


def _polygon_raw_moments(verts: np.ndarray) -> tuple[float, float, float, float, float, float, str]:
    """Compute CCW-normalized area, centroid, and centroidal (Ixx, Iyy, Ixy) for a simple polygon.

    Uses ``Ixy = integral((x - cx) * (y - cy) dA)``.
    """
    pts = np.asarray(verts, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2 or len(pts) < 3:
        raise ValueError("polygon vertices must have shape (N, 2) with N >= 3")
    if not np.all(np.isfinite(pts)):
        raise ValueError("polygon vertices must be finite")

    # Drop consecutive duplicate vertices (including closing duplicate).
    keep = [pts[0]]
    for pt in pts[1:]:
        if not np.allclose(pt, keep[-1], rtol=0.0, atol=1e-15):
            keep.append(pt)
    if len(keep) > 1 and np.allclose(keep[-1], keep[0], rtol=0.0, atol=1e-15):
        keep.pop()
    if len(keep) < 3:
        raise ValueError("polygon must contain at least 3 distinct vertices")
    pts = np.asarray(keep, dtype=float)

    span = np.ptp(pts, axis=0)
    scale = float(max(span[0], span[1], 1.0))
    bbox_area = float(span[0] * span[1])

    # Shift to local mean for numerical precision far from origin.
    shift = pts.mean(axis=0)
    local = pts - shift

    # Reject non-adjacent self-intersections on moderately sized polygons.
    n = len(local)
    if n <= 512:
        tol = 1e-12 * scale
        for i in range(n):
            a, b = local[i], local[(i + 1) % n]
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                c, d = local[j], local[(j + 1) % n]
                if _segments_intersect(a, b, c, d, tol):
                    raise ValueError("polygon is self-intersecting")

    x0 = local[:, 0]
    y0 = local[:, 1]
    x1 = np.roll(x0, -1)
    y1 = np.roll(y0, -1)
    cross = x0 * y1 - x1 * y0
    signed_area = 0.5 * float(np.sum(cross))

    area_tol = 1e-15 * max(bbox_area, 1.0)
    if abs(signed_area) <= area_tol:
        raise ValueError("degenerate zero-area polygon")

    orientation = "ccw" if signed_area > 0.0 else "cw"
    if signed_area < 0.0:
        local = local[::-1]
        x0 = local[:, 0]
        y0 = local[:, 1]
        x1 = np.roll(x0, -1)
        y1 = np.roll(y0, -1)
        cross = x0 * y1 - x1 * y0
        signed_area = 0.5 * float(np.sum(cross))

    area = signed_area
    cx_loc = float(np.sum((x0 + x1) * cross)) / (6.0 * area)
    cy_loc = float(np.sum((y0 + y1) * cross)) / (6.0 * area)

    # Second moments about centroid (exact Green's theorem after centroid shift).
    xc0 = x0 - cx_loc
    yc0 = y0 - cy_loc
    xc1 = np.roll(xc0, -1)
    yc1 = np.roll(yc0, -1)
    cc = xc0 * yc1 - xc1 * yc0

    ixx = float(np.sum((yc0 * yc0 + yc0 * yc1 + yc1 * yc1) * cc)) / 12.0
    iyy = float(np.sum((xc0 * xc0 + xc0 * xc1 + xc1 * xc1) * cc)) / 12.0
    ixy = float(
        np.sum((xc0 * yc1 + 2.0 * xc0 * yc0 + 2.0 * xc1 * yc1 + xc1 * yc0) * cc)
    ) / 24.0

    cx = float(cx_loc + shift[0])
    cy = float(cy_loc + shift[1])
    return area, cx, cy, ixx, iyy, ixy, orientation


def _polygon_perimeter(verts: np.ndarray) -> float:
    pts = np.asarray(verts, dtype=float)
    diff = np.roll(pts, -1, axis=0) - pts
    return float(np.sum(np.linalg.norm(diff, axis=1)))


def section_properties_polygon(
    vertices_2d: Sequence[Sequence[float]] | np.ndarray,
    *,
    holes: Sequence[Sequence[Sequence[float]] | np.ndarray] | None = None,
) -> dict[str, Any]:
    """Compute exact 2D cross-section properties via Green's theorem / shoelace formula.

    Handles both CW and CCW winding safely, shifts coordinates internally for
    numerical accuracy far from the origin, and rejects zero-area or
    self-intersecting polygons. Supports optional interior ``holes`` for
    hollow sections.

    Product of inertia convention: ``Ixy = integral((x - cx) * (y - cy) dA)``.
    """
    outer_pts = np.asarray(vertices_2d, dtype=float)
    a_out, cx_out, cy_out, ixx_out, iyy_out, ixy_out, orientation = _polygon_raw_moments(outer_pts)

    area = a_out
    sum_ax = a_out * cx_out
    sum_ay = a_out * cy_out
    hole_records: list[tuple[float, float, float, float, float, float]] = []
    perimeter = _polygon_perimeter(outer_pts)

    if holes:
        for hole_verts in holes:
            h_pts = np.asarray(hole_verts, dtype=float)
            ah, cxh, cyh, ixxh, iyyh, ixyh, _ = _polygon_raw_moments(h_pts)
            area -= ah
            sum_ax -= ah * cxh
            sum_ay -= ah * cyh
            hole_records.append((ah, cxh, cyh, ixxh, iyyh, ixyh))
            perimeter += _polygon_perimeter(h_pts)

    if area <= 1e-15 * max(a_out, 1.0):
        raise ValueError("net cross-section area after subtracting holes must be positive")

    cx = sum_ax / area
    cy = sum_ay / area

    # Parallel-axis theorem to net centroid.
    ixx = ixx_out + a_out * (cy_out - cy) ** 2
    iyy = iyy_out + a_out * (cx_out - cx) ** 2
    ixy = ixy_out + a_out * (cx_out - cx) * (cy_out - cy)

    for ah, cxh, cyh, ixxh, iyyh, ixyh in hole_records:
        ixx -= ixxh + ah * (cyh - cy) ** 2
        iyy -= iyyh + ah * (cxh - cx) ** 2
        ixy -= ixyh + ah * (cxh - cx) * (cyh - cy)

    if ixx <= 0.0 or iyy <= 0.0:
        raise ValueError("computed second moments of area must be positive")

    # Principal moments and rotation angle.
    i_avg = 0.5 * (ixx + iyy)
    radius = math.hypot(0.5 * (ixx - iyy), ixy)
    i1 = i_avg + radius
    i2 = max(i_avg - radius, 0.0)
    principal_angle_rad = 0.5 * math.atan2(-2.0 * ixy, ixx - iyy)

    # Extreme fiber distances relative to centroid from outer boundary.
    y_top = float(np.max(outer_pts[:, 1] - cy))
    y_bot = float(np.max(cy - outer_pts[:, 1]))
    x_right = float(np.max(outer_pts[:, 0] - cx))
    x_left = float(np.max(cx - outer_pts[:, 0]))

    sxx_top = ixx / y_top if y_top > 0.0 else math.inf
    sxx_bot = ixx / y_bot if y_bot > 0.0 else math.inf
    syy_right = iyy / x_right if x_right > 0.0 else math.inf
    syy_left = iyy / x_left if x_left > 0.0 else math.inf

    rx = math.sqrt(ixx / area)
    ry = math.sqrt(iyy / area)
    r1 = math.sqrt(i1 / area)
    r2 = math.sqrt(i2 / area)

    return {
        "area": float(area),
        "perimeter": float(perimeter),
        "centroid": (float(cx), float(cy)),
        "orientation_input": orientation,
        "Ixx": float(ixx),
        "Iyy": float(iyy),
        "Ixy": float(ixy),
        "J": float(ixx + iyy),
        "I1": float(i1),
        "I2": float(i2),
        "principal_angle_rad": float(principal_angle_rad),
        "Sxx_top": float(sxx_top),
        "Sxx_bottom": float(sxx_bot),
        "Sxx_min": float(min(sxx_top, sxx_bot)),
        "Syy_right": float(syy_right),
        "Syy_left": float(syy_left),
        "Syy_min": float(min(syy_right, syy_left)),
        "rx": float(rx),
        "ry": float(ry),
        "r1": float(r1),
        "r2": float(r2),
        "extreme_fibers": {
            "y_top": y_top,
            "y_bottom": y_bot,
            "x_right": x_right,
            "x_left": x_left,
        },
        "backend": "numpy_scipy",
    }


def solve_truss_3d(
    nodes: Sequence[Sequence[float]] | np.ndarray,
    elements: Sequence[Mapping[str, Any]],
    supports: Mapping[int, Sequence[bool]],
    loads: Mapping[int, Sequence[float]],
) -> dict[str, Any]:
    """Solve a 3D pin-jointed space truss by direct stiffness assembly.

    Each element mapping requires ``i`` (int), ``j`` (int), ``E`` (Pa), and ``A`` (m^2).
    Optional element keys: ``id``, ``I`` (m^4 for Euler buckling ``pi^2 E I / (K L)^2``),
    ``K`` (effective length factor, default ``1.0``), and ``yield_stress`` (Pa for
    uniaxial von-Mises yield safety factor).
    """
    pts = np.asarray(nodes, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 3 or len(pts) < 2:
        raise ValueError("nodes must have shape (N, 3) with N >= 2")
    if not np.all(np.isfinite(pts)):
        raise ValueError("nodes must contain finite coordinates")
    if not elements:
        raise ValueError("elements must be non-empty")

    n_nodes = len(pts)
    n_dof = 3 * n_nodes
    k_global = np.zeros((n_dof, n_dof), dtype=float)
    elem_geom: list[dict[str, Any]] = []

    for idx, elem in enumerate(elements):
        ni = int(elem["i"])
        nj = int(elem["j"])
        if not (0 <= ni < n_nodes and 0 <= nj < n_nodes) or ni == nj:
            raise ValueError(f"element {idx} has invalid node indices ({ni}, {nj})")
        e_mod = float(elem["E"])
        area = float(elem["A"])
        if not (math.isfinite(e_mod) and e_mod > 0.0):
            raise ValueError(f"element {idx} Young's modulus E must be > 0")
        if not (math.isfinite(area) and area > 0.0):
            raise ValueError(f"element {idx} cross-section area A must be > 0")
        k_fac = float(elem.get("K", 1.0))
        if not (math.isfinite(k_fac) and k_fac > 0.0):
            raise ValueError(f"element {idx} effective length factor K must be > 0")
        i_mom = float(elem["I"]) if elem.get("I") is not None else None
        if i_mom is not None and not (math.isfinite(i_mom) and i_mom > 0.0):
            raise ValueError(f"element {idx} second moment I must be > 0")
        sy = float(elem["yield_stress"]) if elem.get("yield_stress") is not None else None
        if sy is not None and not (math.isfinite(sy) and sy > 0.0):
            raise ValueError(f"element {idx} yield_stress must be > 0")

        diff = pts[nj] - pts[ni]
        length = float(np.linalg.norm(diff))
        if length <= 1e-15:
            raise ValueError(f"element {idx} has zero length")
        dircos = diff / length
        ke_sub = (e_mod * area / length) * np.outer(dircos, dircos)

        di = slice(3 * ni, 3 * ni + 3)
        dj = slice(3 * nj, 3 * nj + 3)
        k_global[di, di] += ke_sub
        k_global[dj, dj] += ke_sub
        k_global[di, dj] -= ke_sub
        k_global[dj, di] -= ke_sub

        elem_geom.append(
            {
                "id": elem.get("id", f"E{idx}"),
                "i": ni,
                "j": nj,
                "E": e_mod,
                "A": area,
                "I": i_mom,
                "K": k_fac,
                "yield_stress": sy,
                "length_m": length,
                "dircos": dircos,
            }
        )

    fixed_mask = np.zeros(n_dof, dtype=bool)
    for node_idx, flags in supports.items():
        ni = int(node_idx)
        if not (0 <= ni < n_nodes):
            raise ValueError(f"support node index out of range: {ni}")
        if len(flags) != 3:
            raise ValueError(f"support flags for node {ni} must have length 3")
        for axis in range(3):
            if bool(flags[axis]):
                fixed_mask[3 * ni + axis] = True

    free_dofs = np.flatnonzero(~fixed_mask)
    fixed_dofs = np.flatnonzero(fixed_mask)
    if len(fixed_dofs) == 0:
        raise ValueError("truss has no supported degrees of freedom")

    f_ext = np.zeros(n_dof, dtype=float)
    for node_idx, fvec in loads.items():
        ni = int(node_idx)
        if not (0 <= ni < n_nodes):
            raise ValueError(f"load node index out of range: {ni}")
        if len(fvec) != 3:
            raise ValueError(f"load vector for node {ni} must have length 3")
        fv = np.asarray(fvec, dtype=float)
        if not np.all(np.isfinite(fv)):
            raise ValueError(f"load vector for node {ni} must be finite")
        f_ext[3 * ni : 3 * ni + 3] += fv

    u_vec = np.zeros(n_dof, dtype=float)
    if len(free_dofs) > 0:
        k_ff = k_global[np.ix_(free_dofs, free_dofs)]
        f_f = f_ext[free_dofs]
        rank = int(np.linalg.matrix_rank(k_ff))
        if rank < len(free_dofs):
            raise ValueError("truss stiffness matrix is singular (mechanism or insufficient supports)")
        cond = float(np.linalg.cond(k_ff))
        if not math.isfinite(cond) or cond > 1e14:
            raise ValueError(f"truss stiffness matrix is ill-conditioned (cond={cond:.2e})")
        u_vec[free_dofs] = linalg.solve(k_ff, f_f, assume_a="pos")

    reactions_full = k_global @ u_vec - f_ext
    reactions = {
        int(ni): reactions_full[3 * ni : 3 * ni + 3].copy()
        for ni in range(n_nodes)
        if np.any(fixed_mask[3 * ni : 3 * ni + 3])
    }
    displacements = u_vec.reshape(n_nodes, 3)

    # Element axial forces, stress, Euler buckling, and von-Mises yield checks.
    elem_results: list[dict[str, Any]] = []
    for rec in elem_geom:
        du = displacements[rec["j"]] - displacements[rec["i"]]
        elong = float(np.dot(rec["dircos"], du))
        strain = elong / rec["length_m"]
        stress = rec["E"] * strain
        axial_force = stress * rec["A"]
        vm_stress = abs(stress)

        if rec["I"] is not None:
            p_cr = (math.pi ** 2) * rec["E"] * rec["I"] / ((rec["K"] * rec["length_m"]) ** 2)
            buckling_ratio = abs(axial_force) / p_cr if axial_force < 0.0 else 0.0
            buckling_sf = (p_cr / abs(axial_force)) if axial_force < 0.0 else math.inf
        else:
            p_cr = None
            buckling_ratio = None
            buckling_sf = None

        if rec["yield_stress"] is not None:
            yield_sf = rec["yield_stress"] / vm_stress if vm_stress > 0.0 else math.inf
        else:
            yield_sf = None

        elem_results.append(
            {
                "id": rec["id"],
                "i": rec["i"],
                "j": rec["j"],
                "length_m": rec["length_m"],
                "axial_force_n": float(axial_force),
                "axial_stress_pa": float(stress),
                "axial_strain": float(strain),
                "von_mises_stress_pa": float(vm_stress),
                "euler_critical_force_n": float(p_cr) if p_cr is not None else None,
                "buckling_ratio": float(buckling_ratio) if buckling_ratio is not None else None,
                "buckling_safety_factor": float(buckling_sf) if buckling_sf is not None else None,
                "yield_safety_factor": float(yield_sf) if yield_sf is not None else None,
            }
        )

    # Global force and moment equilibrium check.
    total_nodal = (f_ext + reactions_full).reshape(n_nodes, 3)
    # Zero out free-DOF numerical residuals strictly from external loads vs support reactions.
    support_vec = np.zeros_like(total_nodal)
    for ni, rvec in reactions.items():
        support_vec[ni] = rvec
    net_force = np.sum(f_ext.reshape(n_nodes, 3) + support_vec, axis=0)
    net_moment = np.sum(np.cross(pts, f_ext.reshape(n_nodes, 3) + support_vec), axis=0)

    force_scale = max(float(np.sum(np.linalg.norm(f_ext.reshape(n_nodes, 3), axis=1))), 1.0)
    lever_scale = max(float(np.max(np.linalg.norm(pts, axis=1))), 1.0)
    force_res_norm = float(np.linalg.norm(net_force))
    moment_res_norm = float(np.linalg.norm(net_moment))
    force_res_rel = force_res_norm / force_scale
    moment_res_rel = moment_res_norm / (force_scale * lever_scale)

    return {
        "displacements_m": displacements,
        "reactions_n": reactions,
        "elements": elem_results,
        "equilibrium": {
            "force_residual_n": net_force,
            "force_residual_norm_n": force_res_norm,
            "force_residual_rel": float(force_res_rel),
            "moment_residual_nm": net_moment,
            "moment_residual_norm_nm": moment_res_norm,
            "moment_residual_rel": float(moment_res_rel),
            "equilibrium_satisfied": bool(force_res_rel < 1e-8 and moment_res_rel < 1e-8),
        },
        "backend": "numpy_scipy",
    }


def _hermite_N(xi: float, h: float) -> np.ndarray:
    xi2 = xi * xi
    xi3 = xi2 * xi
    return np.array(
        [
            1.0 - 3.0 * xi2 + 2.0 * xi3,
            h * (xi - 2.0 * xi2 + xi3),
            3.0 * xi2 - 2.0 * xi3,
            h * (-xi2 + xi3),
        ],
        dtype=float,
    )


def _hermite_dN_dx(xi: float, h: float) -> np.ndarray:
    xi2 = xi * xi
    return np.array(
        [
            (-6.0 * xi + 6.0 * xi2) / h,
            1.0 - 4.0 * xi + 3.0 * xi2,
            (6.0 * xi - 6.0 * xi2) / h,
            -2.0 * xi + 3.0 * xi2,
        ],
        dtype=float,
    )


def solve_euler_bernoulli_beam(
    length_m: float,
    E_pa: float,
    I_m4: float,
    n_elem: int,
    supports: Mapping[int, Sequence[bool]],
    loads: Mapping[str, Any],
    *,
    c_max_m: float | None = None,
) -> dict[str, Any]:
    """Solve a 1D Euler-Bernoulli beam with 2 DOFs per node ``(w, theta)``.

    Upward deflection ``w`` and CCW rotation ``theta = dw/dx`` are positive.
    ``supports`` maps node index ``0..n_elem`` to ``(fix_w, fix_theta)``.
    ``loads`` accepts optional keys:
    - ``point_forces``: sequence of ``(x_m, fy_n)`` pairs (upward positive).
    - ``point_moments``: sequence of ``(x_m, mz_nm)`` pairs (CCW positive).
    - ``distributed``: float uniform load ``q`` (N/m, upward positive) across
      ``[0, L]``, or sequence of ``(x_start, x_end, q_n_per_m)`` segments.
    """
    length = float(length_m)
    e_mod = float(E_pa)
    i_mom = float(I_m4)
    ne = int(n_elem)
    if length <= 0.0 or e_mod <= 0.0 or i_mom <= 0.0 or ne < 1:
        raise ValueError("length_m, E_pa, I_m4 must be > 0 and n_elem >= 1")
    if c_max_m is not None and not (math.isfinite(c_max_m) and c_max_m > 0.0):
        raise ValueError("c_max_m must be finite and > 0")

    n_nodes = ne + 1
    n_dof = 2 * n_nodes
    x = np.linspace(0.0, length, n_nodes)
    h = length / ne
    ei = e_mod * i_mom

    ke = (ei / (h ** 3)) * np.array(
        [
            [12.0, 6.0 * h, -12.0, 6.0 * h],
            [6.0 * h, 4.0 * h * h, -6.0 * h, 2.0 * h * h],
            [-12.0, -6.0 * h, 12.0, -6.0 * h],
            [6.0 * h, 2.0 * h * h, -6.0 * h, 4.0 * h * h],
        ],
        dtype=float,
    )

    k_global = np.zeros((n_dof, n_dof), dtype=float)
    f_global = np.zeros(n_dof, dtype=float)
    elem_eq_loads = np.zeros((ne, 4), dtype=float)

    for e in range(ne):
        sl = slice(2 * e, 2 * e + 4)
        k_global[sl, sl] += ke

    total_ext_fy = 0.0
    total_ext_m0 = 0.0

    def _locate_elem(xpos: float) -> tuple[int, float]:
        if xpos < -1e-12 * length or xpos > length + 1e-12 * length:
            raise ValueError(f"load position x={xpos} outside [0, {length}]")
        xc = min(max(xpos, 0.0), length)
        e_idx = min(int(xc / h), ne - 1)
        xi = (xc - e_idx * h) / h
        return e_idx, min(max(xi, 0.0), 1.0)

    for x_p, fy in loads.get("point_forces", ()):
        xp = float(x_p)
        fv = float(fy)
        e_idx, xi = _locate_elem(xp)
        fe = fv * _hermite_N(xi, h)
        elem_eq_loads[e_idx] += fe
        f_global[2 * e_idx : 2 * e_idx + 4] += fe
        total_ext_fy += fv
        total_ext_m0 += xp * fv

    for x_m, mz in loads.get("point_moments", ()):
        xm = float(x_m)
        mv = float(mz)
        e_idx, xi = _locate_elem(xm)
        fe = mv * _hermite_dN_dx(xi, h)
        elem_eq_loads[e_idx] += fe
        f_global[2 * e_idx : 2 * e_idx + 4] += fe
        total_ext_m0 += mv

    dist = loads.get("distributed")
    segments: list[tuple[float, float, float]] = []
    if dist is not None:
        if isinstance(dist, (int, float)):
            segments.append((0.0, length, float(dist)))
        else:
            for seg in dist:
                xa, xb, qv = float(seg[0]), float(seg[1]), float(seg[2])
                if xa < -1e-12 * length or xb > length + 1e-12 * length or xb <= xa:
                    raise ValueError(f"invalid distributed load segment ({xa}, {xb})")
                segments.append((max(xa, 0.0), min(xb, length), qv))

    for xa, xb, qv in segments:
        total_ext_fy += qv * (xb - xa)
        total_ext_m0 += qv * 0.5 * (xb * xb - xa * xa)
        for e in range(ne):
            xe0 = e * h
            xe1 = xe0 + h
            a = max(xa, xe0)
            b = min(xb, xe1)
            if b <= a:
                continue
            mid = 0.5 * (a + b)
            half = 0.5 * (b - a)
            fe = np.zeros(4, dtype=float)
            for gp, gw in zip(_GL3_XI, _GL3_W):
                xg = mid + half * gp
                xi = (xg - xe0) / h
                fe += qv * _hermite_N(xi, h) * (gw * half)
            elem_eq_loads[e] += fe
            f_global[2 * e : 2 * e + 4] += fe

    fixed_mask = np.zeros(n_dof, dtype=bool)
    for node_idx, flags in supports.items():
        ni = int(node_idx)
        if not (0 <= ni < n_nodes):
            raise ValueError(f"support node index out of range: {ni}")
        if len(flags) != 2:
            raise ValueError(f"support flags for node {ni} must have length 2")
        if bool(flags[0]):
            fixed_mask[2 * ni] = True
        if bool(flags[1]):
            fixed_mask[2 * ni + 1] = True

    free_dofs = np.flatnonzero(~fixed_mask)
    fixed_dofs = np.flatnonzero(fixed_mask)
    if len(fixed_dofs) < 2:
        raise ValueError("beam is statically unstable (requires at least 2 restrained DOFs)")

    u = np.zeros(n_dof, dtype=float)
    if len(free_dofs) > 0:
        k_ff = k_global[np.ix_(free_dofs, free_dofs)]
        if int(np.linalg.matrix_rank(k_ff)) < len(free_dofs):
            raise ValueError("beam stiffness matrix is singular (unstable supports)")
        u[free_dofs] = linalg.solve(k_ff, f_global[free_dofs], assume_a="pos")

    reactions_full = k_global @ u - f_global
    reactions = {
        int(ni): {
            "force_n": float(reactions_full[2 * ni]) if fixed_mask[2 * ni] else 0.0,
            "moment_nm": float(reactions_full[2 * ni + 1]) if fixed_mask[2 * ni + 1] else 0.0,
        }
        for ni in range(n_nodes)
        if fixed_mask[2 * ni] or fixed_mask[2 * ni + 1]
    }

    w = u[0::2]
    theta = u[1::2]

    # Exact element-end internal shear V and bending moment M from f_int = Ke*ue - fe.
    shear_left = np.zeros(ne, dtype=float)
    shear_right = np.zeros(ne, dtype=float)
    moment_left = np.zeros(ne, dtype=float)
    moment_right = np.zeros(ne, dtype=float)
    for e in range(ne):
        ue = u[2 * e : 2 * e + 4]
        f_int = ke @ ue - elem_eq_loads[e]
        shear_left[e] = f_int[0]
        moment_left[e] = -f_int[1]
        shear_right[e] = -f_int[2]
        moment_right[e] = f_int[3]

    # Nodal summary arrays (left-hand limit at interior/end nodes, right-hand at node 0).
    shear = np.empty(n_nodes, dtype=float)
    moment = np.empty(n_nodes, dtype=float)
    shear[0] = shear_left[0]
    moment[0] = moment_left[0]
    shear[1:] = shear_right
    moment[1:] = moment_right

    max_abs_moment = float(max(np.max(np.abs(moment_left)), np.max(np.abs(moment_right))))
    max_stress = (max_abs_moment * float(c_max_m) / i_mom) if c_max_m is not None else None

    total_ry = sum(r["force_n"] for r in reactions.values())
    total_rm0 = sum(r["moment_nm"] + x[ni] * r["force_n"] for ni, r in reactions.items())
    fy_res = total_ext_fy + total_ry
    m0_res = total_ext_m0 + total_rm0
    f_scale = max(abs(total_ext_fy), max((abs(r["force_n"]) for r in reactions.values()), default=0.0), 1.0)
    m_scale = max(f_scale * length, abs(total_ext_m0), 1.0)

    return {
        "x_m": x,
        "deflection_m": w,
        "slope_rad": theta,
        "shear_n": shear,
        "moment_nm": moment,
        "element_shear_left_n": shear_left,
        "element_shear_right_n": shear_right,
        "element_moment_left_nm": moment_left,
        "element_moment_right_nm": moment_right,
        "reactions": reactions,
        "max_abs_deflection_m": float(np.max(np.abs(w))),
        "max_abs_moment_nm": max_abs_moment,
        "max_stress_pa": float(max_stress) if max_stress is not None else None,
        "equilibrium": {
            "force_residual_n": float(fy_res),
            "force_residual_rel": float(abs(fy_res) / f_scale),
            "moment_residual_nm": float(m0_res),
            "moment_residual_rel": float(abs(m0_res) / m_scale),
            "equilibrium_satisfied": bool(abs(fy_res) / f_scale < 1e-8 and abs(m0_res) / m_scale < 1e-8),
        },
        "backend": "numpy_scipy",
    }


# ---------------------------------------------------------------------------
# Thermal Engineering
# ---------------------------------------------------------------------------


def _eval_bc_val(val: float | Callable[[float], float], arg: float) -> float:
    return float(val(arg) if callable(val) else val)


def _validate_bc_1d(bc: Mapping[str, Any], side: str) -> str:
    btype = str(bc.get("type", "")).lower()
    if btype == "dirichlet":
        if "value" not in bc:
            raise ValueError(f"1D {side} dirichlet BC requires 'value'")
    elif btype == "neumann":
        if "flux" not in bc:
            raise ValueError(f"1D {side} neumann BC requires 'flux' (W/m^2 into domain)")
    elif btype == "robin":
        if "h" not in bc or "T_inf" not in bc:
            raise ValueError(f"1D {side} robin BC requires 'h' and 'T_inf'")
        if float(bc["h"]) < 0.0:
            raise ValueError(f"1D {side} robin BC convection coefficient h must be >= 0")
    else:
        raise ValueError(f"unsupported 1D {side} BC type: {btype!r}")
    return btype


def solve_heat_1d_transient(
    length_m: float,
    k: float,
    rho: float,
    cp: float,
    n_nodes: int,
    t_end: float,
    dt: float,
    bc_left: Mapping[str, Any],
    bc_right: Mapping[str, Any],
    T0: float | Sequence[float] | np.ndarray | Callable[[np.ndarray], np.ndarray],
    *,
    q_gen: float = 0.0,
) -> dict[str, Any]:
    """Solve 1D transient heat conduction using Crank-Nicolson finite volumes.

    Supports Dirichlet (``{"type": "dirichlet", "value": T}``), Neumann
    (``{"type": "neumann", "flux": q_in}``, inward flux in W/m^2), and convective
    Robin (``{"type": "robin", "h": h, "T_inf": T_inf}``) boundaries.
    Boundary values and fluxes may be scalars or callables ``f(t)``.
    """
    length = float(length_m)
    k_val = float(k)
    rho_val = float(rho)
    cp_val = float(cp)
    n = int(n_nodes)
    t_final = float(t_end)
    dt_req = float(dt)
    q_src = float(q_gen)

    if length <= 0.0 or k_val <= 0.0 or rho_val <= 0.0 or cp_val <= 0.0:
        raise ValueError("length_m, k, rho, cp must be > 0")
    if n < 3:
        raise ValueError("n_nodes must be >= 3")
    if t_final <= 0.0 or dt_req <= 0.0:
        raise ValueError("t_end and dt must be > 0")

    bl_type = _validate_bc_1d(bc_left, "left")
    br_type = _validate_bc_1d(bc_right, "right")

    x = np.linspace(0.0, length, n)
    dx = length / (n - 1)
    cap = rho_val * cp_val
    weights = np.full(n, dx, dtype=float)
    weights[0] = 0.5 * dx
    weights[-1] = 0.5 * dx
    c_diag = cap * weights

    if callable(T0):
        t_cur = np.asarray(T0(x), dtype=float).copy()
    elif np.ndim(T0) == 0:
        t_cur = np.full(n, float(T0), dtype=float)
    else:
        t_cur = np.asarray(T0, dtype=float).copy()
    if t_cur.shape != (n,) or not np.all(np.isfinite(t_cur)):
        raise ValueError("T0 must evaluate to a finite 1D array of length n_nodes")

    cond = k_val / dx

    def _build_ab(t_val: float) -> tuple[np.ndarray, np.ndarray]:
        """Build heat-rate operator ``A`` and RHS ``b`` for ``c_diag * dT/dt = A T + b``."""
        a = np.zeros((n, n), dtype=float)
        b = q_src * weights.copy()
        for i in range(1, n - 1):
            a[i, i - 1] = cond
            a[i, i] = -2.0 * cond
            a[i, i + 1] = cond
        # Left half-control volume (inward flux into x=0).
        a[0, 0] = -cond
        a[0, 1] = cond
        if bl_type == "neumann":
            b[0] += _eval_bc_val(bc_left["flux"], t_val)
        elif bl_type == "robin":
            hl = float(bc_left["h"])
            a[0, 0] -= hl
            b[0] += hl * _eval_bc_val(bc_left["T_inf"], t_val)
        # Right half-control volume (inward flux into x=L).
        a[-1, -2] = cond
        a[-1, -1] = -cond
        if br_type == "neumann":
            b[-1] += _eval_bc_val(bc_right["flux"], t_val)
        elif br_type == "robin":
            hr = float(bc_right["h"])
            a[-1, -1] -= hr
            b[-1] += hr * _eval_bc_val(bc_right["T_inf"], t_val)
        return a, b

    # Enforce Dirichlet initial values consistently at t = 0 if provided.
    if bl_type == "dirichlet":
        t_cur[0] = _eval_bc_val(bc_left["value"], 0.0)
    if br_type == "dirichlet":
        t_cur[-1] = _eval_bc_val(bc_right["value"], 0.0)

    n_steps = max(1, int(math.ceil(t_final / dt_req - 1e-12)))
    t_grid = np.linspace(0.0, t_final, n_steps + 1) if abs(n_steps * dt_req - t_final) <= 1e-12 * t_final else np.concatenate(
        [np.arange(n_steps, dtype=float) * dt_req, [t_final]]
    )
    t_hist = np.zeros((n_steps + 1, n), dtype=float)
    t_hist[0] = t_cur
    flux_left_hist = np.zeros(n_steps, dtype=float)
    flux_right_hist = np.zeros(n_steps, dtype=float)

    energy_init = float(np.dot(c_diag, t_cur))
    energy_in_total = 0.0

    # Cache LU factorization for constant dt when operators are time-invariant.
    a_const, _ = _build_ab(0.0)
    c_mat = sparse.diags(c_diag, format="csc")
    a_csc = sparse.csc_matrix(a_const)
    dir_rows = []
    if bl_type == "dirichlet":
        dir_rows.append(0)
    if br_type == "dirichlet":
        dir_rows.append(n - 1)
    dir_mask = np.zeros(n, dtype=bool)
    for r in dir_rows:
        dir_mask[r] = True
    free_idx = np.flatnonzero(~dir_mask)

    last_h: float | None = None
    cached_lu = None

    for step in range(n_steps):
        t0 = float(t_grid[step])
        t1 = float(t_grid[step + 1])
        h_step = t1 - t0
        _, b0 = _build_ab(t0)
        _, b1 = _build_ab(t1)

        if last_h is None or abs(h_step - last_h) > 1e-15 * max(last_h, 1.0):
            lhs_full = c_mat - 0.5 * h_step * a_csc
            lhs_free = lhs_full[free_idx][:, free_idx].tocsc()
            cached_lu = splinalg.splu(lhs_free)
            last_h = h_step

        rhs_full = (c_mat + 0.5 * h_step * a_csc) @ t_cur + 0.5 * h_step * (b0 + b1)

        t_next = t_cur.copy()
        if bl_type == "dirichlet":
            t_next[0] = _eval_bc_val(bc_left["value"], t1)
        if br_type == "dirichlet":
            t_next[-1] = _eval_bc_val(bc_right["value"], t1)

        if len(free_idx) > 0:
            rhs_free = rhs_full[free_idx].copy()
            if dir_rows:
                lhs_full = c_mat - 0.5 * h_step * a_csc
                rhs_free -= lhs_full[free_idx][:, dir_rows] @ t_next[dir_rows]
            t_next[free_idx] = cached_lu.solve(rhs_free)

        # Exact Crank-Nicolson step-average inward boundary fluxes.
        t_mid = 0.5 * (t_cur + t_next)
        if bl_type == "dirichlet":
            ql = (
                c_diag[0] * (t_next[0] - t_cur[0]) / h_step
                - cond * (t_mid[1] - t_mid[0])
                - q_src * weights[0]
            )
        elif bl_type == "neumann":
            ql = 0.5 * (_eval_bc_val(bc_left["flux"], t0) + _eval_bc_val(bc_left["flux"], t1))
        else:
            hl = float(bc_left["h"])
            tinf_mid = 0.5 * (_eval_bc_val(bc_left["T_inf"], t0) + _eval_bc_val(bc_left["T_inf"], t1))
            ql = hl * (tinf_mid - t_mid[0])

        if br_type == "dirichlet":
            qr = (
                c_diag[-1] * (t_next[-1] - t_cur[-1]) / h_step
                - cond * (t_mid[-2] - t_mid[-1])
                - q_src * weights[-1]
            )
        elif br_type == "neumann":
            qr = 0.5 * (_eval_bc_val(bc_right["flux"], t0) + _eval_bc_val(bc_right["flux"], t1))
        else:
            hr = float(bc_right["h"])
            tinf_mid = 0.5 * (_eval_bc_val(bc_right["T_inf"], t0) + _eval_bc_val(bc_right["T_inf"], t1))
            qr = hr * (tinf_mid - t_mid[-1])

        flux_left_hist[step] = ql
        flux_right_hist[step] = qr
        energy_in_total += h_step * (ql + qr)

        t_cur = t_next
        t_hist[step + 1] = t_cur

    energy_final = float(np.dot(c_diag, t_cur))
    energy_stored = energy_final - energy_init
    energy_gen = q_src * length * t_final
    balance_res = energy_stored - (energy_in_total + energy_gen)
    scale = max(abs(energy_stored), abs(energy_in_total), abs(energy_gen), abs(energy_init), 1.0)

    return {
        "x_m": x,
        "t_s": t_grid,
        "T": t_hist,
        "T_final": t_cur.copy(),
        "heat_flux_left_w_m2": flux_left_hist,
        "heat_flux_right_w_m2": flux_right_hist,
        "energy_initial_j_m2": energy_init,
        "energy_final_j_m2": energy_final,
        "energy_stored_j_m2": energy_stored,
        "energy_boundary_input_j_m2": float(energy_in_total),
        "energy_generation_j_m2": float(energy_gen),
        "energy_balance_residual_j_m2": float(balance_res),
        "energy_balance_rel_error": float(abs(balance_res) / scale),
        "backend": "numpy_scipy",
    }


def solve_heat_2d_steady(
    nx: int,
    ny: int,
    lx: float,
    ly: float,
    k: float,
    bc_dict: Mapping[str, Mapping[str, Any]],
    q_gen: float = 0.0,
) -> dict[str, Any]:
    """Solve 2D steady Laplace/Poisson conduction using sparse finite volumes.

    Uses ``T[j, i]`` ordering (shape ``(ny, nx)``) matching ``x[i]``, ``y[j]``.
    ``bc_dict`` must define ``"left"``, ``"right"``, ``"bottom"``, and ``"top"``,
    each as a Dirichlet (``{"type": "dirichlet", "value": T_or_fn}``), Neumann
    (``{"type": "neumann", "flux": q_in_or_fn}``), or Robin
    (``{"type": "robin", "h": h, "T_inf": T_or_fn}``) boundary condition.
    """
    n_x = int(nx)
    n_y = int(ny)
    l_x = float(lx)
    l_y = float(ly)
    k_val = float(k)
    q_src = float(q_gen)

    if n_x < 3 or n_y < 3:
        raise ValueError("nx and ny must be >= 3")
    if l_x <= 0.0 or l_y <= 0.0 or k_val <= 0.0:
        raise ValueError("lx, ly, and k must be > 0")
    for side in ("left", "right", "bottom", "top"):
        if side not in bc_dict:
            raise ValueError(f"bc_dict missing required boundary {side!r}")
        _validate_bc_1d(bc_dict[side], side)

    # Require at least one Dirichlet or positive-h Robin boundary for uniqueness.
    has_pin = False
    for side in ("left", "right", "bottom", "top"):
        btype = str(bc_dict[side]["type"]).lower()
        if btype == "dirichlet" or (btype == "robin" and float(bc_dict[side]["h"]) > 0.0):
            has_pin = True
            break
    if not has_pin:
        raise ValueError("pure Neumann 2D heat problem has no unique steady-state solution")

    x = np.linspace(0.0, l_x, n_x)
    y = np.linspace(0.0, l_y, n_y)
    dx = l_x / (n_x - 1)
    dy = l_y / (n_y - 1)

    def _idx(i: int, j: int) -> int:
        return j * n_x + i

    def _cell_w(i: int) -> float:
        return 0.5 * dx if (i == 0 or i == n_x - 1) else dx

    def _cell_h(j: int) -> float:
        return 0.5 * dy if (j == 0 or j == n_y - 1) else dy

    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    rhs = np.zeros(n_x * n_y, dtype=float)

    def _add(r: int, c: int, v: float) -> None:
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for j in range(n_y):
        ch = _cell_h(j)
        for i in range(n_x):
            cw = _cell_w(i)
            r = _idx(i, j)

            # Collect any Dirichlet BC touching this node (corners prioritize left/right then bottom/top).
            dir_vals: list[float] = []
            if i == 0 and str(bc_dict["left"]["type"]).lower() == "dirichlet":
                dir_vals.append(_eval_bc_val(bc_dict["left"]["value"], float(y[j])))
            if i == n_x - 1 and str(bc_dict["right"]["type"]).lower() == "dirichlet":
                dir_vals.append(_eval_bc_val(bc_dict["right"]["value"], float(y[j])))
            if j == 0 and str(bc_dict["bottom"]["type"]).lower() == "dirichlet":
                dir_vals.append(_eval_bc_val(bc_dict["bottom"]["value"], float(x[i])))
            if j == n_y - 1 and str(bc_dict["top"]["type"]).lower() == "dirichlet":
                dir_vals.append(_eval_bc_val(bc_dict["top"]["value"], float(x[i])))

            if dir_vals:
                _add(r, r, 1.0)
                rhs[r] = sum(dir_vals) / len(dir_vals)
                continue

            diag = 0.0
            rhs[r] += q_src * cw * ch

            # East / West interior faces.
            if i > 0:
                cond_x = k_val * ch / dx
                _add(r, _idx(i - 1, j), -cond_x)
                diag += cond_x
            else:
                bc = bc_dict["left"]
                if str(bc["type"]).lower() == "neumann":
                    rhs[r] += _eval_bc_val(bc["flux"], float(y[j])) * ch
                else:
                    hl = float(bc["h"])
                    diag += hl * ch
                    rhs[r] += hl * _eval_bc_val(bc["T_inf"], float(y[j])) * ch

            if i < n_x - 1:
                cond_x = k_val * ch / dx
                _add(r, _idx(i + 1, j), -cond_x)
                diag += cond_x
            else:
                bc = bc_dict["right"]
                if str(bc["type"]).lower() == "neumann":
                    rhs[r] += _eval_bc_val(bc["flux"], float(y[j])) * ch
                else:
                    hr = float(bc["h"])
                    diag += hr * ch
                    rhs[r] += hr * _eval_bc_val(bc["T_inf"], float(y[j])) * ch

            # North / South interior faces.
            if j > 0:
                cond_y = k_val * cw / dy
                _add(r, _idx(i, j - 1), -cond_y)
                diag += cond_y
            else:
                bc = bc_dict["bottom"]
                if str(bc["type"]).lower() == "neumann":
                    rhs[r] += _eval_bc_val(bc["flux"], float(x[i])) * cw
                else:
                    hb = float(bc["h"])
                    diag += hb * cw
                    rhs[r] += hb * _eval_bc_val(bc["T_inf"], float(x[i])) * cw

            if j < n_y - 1:
                cond_y = k_val * cw / dy
                _add(r, _idx(i, j + 1), -cond_y)
                diag += cond_y
            else:
                bc = bc_dict["top"]
                if str(bc["type"]).lower() == "neumann":
                    rhs[r] += _eval_bc_val(bc["flux"], float(x[i])) * cw
                else:
                    ht = float(bc["h"])
                    diag += ht * cw
                    rhs[r] += ht * _eval_bc_val(bc["T_inf"], float(x[i])) * cw

            _add(r, r, diag)

    mat = sparse.coo_matrix((vals, (rows, cols)), shape=(n_x * n_y, n_x * n_y)).tocsc()
    sol = splinalg.spsolve(mat, rhs)
    if not np.all(np.isfinite(sol)):
        raise ValueError("2D heat solve failed to produce finite temperatures")
    t_field = sol.reshape(n_y, n_x)

    # Exact discrete control-volume boundary heat inflows (W per unit depth).
    # For each Dirichlet node, solve its local CV energy balance for boundary inflow Q_bdry.
    q_sides = {"left": 0.0, "right": 0.0, "bottom": 0.0, "top": 0.0}
    for j in range(n_y):
        ch = _cell_h(j)
        # Left edge (i = 0)
        bc = bc_dict["left"]
        if str(bc["type"]).lower() == "neumann":
            q_sides["left"] += _eval_bc_val(bc["flux"], float(y[j])) * ch
        elif str(bc["type"]).lower() == "robin":
            q_sides["left"] += float(bc["h"]) * (_eval_bc_val(bc["T_inf"], float(y[j])) - t_field[j, 0]) * ch
        else:
            q_sides["left"] += -k_val * (t_field[j, 1] - t_field[j, 0]) / dx * ch
            if 0 < j < n_y - 1:
                q_sides["left"] += -k_val * (t_field[j + 1, 0] - 2.0 * t_field[j, 0] + t_field[j - 1, 0]) / dy * (0.5 * dx)
            q_sides["left"] -= q_src * 0.5 * dx * ch
        # Right edge (i = n_x - 1)
        bc = bc_dict["right"]
        if str(bc["type"]).lower() == "neumann":
            q_sides["right"] += _eval_bc_val(bc["flux"], float(y[j])) * ch
        elif str(bc["type"]).lower() == "robin":
            q_sides["right"] += float(bc["h"]) * (_eval_bc_val(bc["T_inf"], float(y[j])) - t_field[j, -1]) * ch
        else:
            q_sides["right"] += -k_val * (t_field[j, -2] - t_field[j, -1]) / dx * ch
            if 0 < j < n_y - 1:
                q_sides["right"] += -k_val * (t_field[j + 1, -1] - 2.0 * t_field[j, -1] + t_field[j - 1, -1]) / dy * (0.5 * dx)
            q_sides["right"] -= q_src * 0.5 * dx * ch

    for i in range(n_x):
        cw = _cell_w(i)
        # Bottom edge (j = 0)
        bc = bc_dict["bottom"]
        if str(bc["type"]).lower() == "neumann":
            q_sides["bottom"] += _eval_bc_val(bc["flux"], float(x[i])) * cw
        elif str(bc["type"]).lower() == "robin":
            q_sides["bottom"] += float(bc["h"]) * (_eval_bc_val(bc["T_inf"], float(x[i])) - t_field[0, i]) * cw
        else:
            q_sides["bottom"] += -k_val * (t_field[1, i] - t_field[0, i]) / dy * cw
            if 0 < i < n_x - 1:
                q_sides["bottom"] += -k_val * (t_field[0, i + 1] - 2.0 * t_field[0, i] + t_field[0, i - 1]) / dx * (0.5 * dy)
            q_sides["bottom"] -= q_src * cw * 0.5 * dy
        # Top edge (j = n_y - 1)
        bc = bc_dict["top"]
        if str(bc["type"]).lower() == "neumann":
            q_sides["top"] += _eval_bc_val(bc["flux"], float(x[i])) * cw
        elif str(bc["type"]).lower() == "robin":
            q_sides["top"] += float(bc["h"]) * (_eval_bc_val(bc["T_inf"], float(x[i])) - t_field[-1, i]) * cw
        else:
            q_sides["top"] += -k_val * (t_field[-2, i] - t_field[-1, i]) / dy * cw
            if 0 < i < n_x - 1:
                q_sides["top"] += -k_val * (t_field[-1, i + 1] - 2.0 * t_field[-1, i] + t_field[-1, i - 1]) / dx * (0.5 * dy)
            q_sides["top"] -= q_src * cw * 0.5 * dy

    q_gen_total = q_src * l_x * l_y
    net_bdry = sum(q_sides.values())
    balance_res = net_bdry + q_gen_total
    q_scale = max(sum(abs(v) for v in q_sides.values()), abs(q_gen_total), 1.0)

    dT_dy, dT_dx = np.gradient(t_field, dy, dx, edge_order=2)
    return {
        "x_m": x,
        "y_m": y,
        "T": t_field,
        "q_x_w_m2": -k_val * dT_dx,
        "q_y_w_m2": -k_val * dT_dy,
        "boundary_heat_in_w_m": q_sides,
        "generation_w_m": float(q_gen_total),
        "flux_balance_residual_w_m": float(balance_res),
        "flux_balance_rel_error": float(abs(balance_res) / q_scale),
        "backend": "numpy_scipy",
    }


# ---------------------------------------------------------------------------
# Industrial Fluid Hydraulics
# ---------------------------------------------------------------------------


def _colebrook_solve(re_val: float, eps_d: float) -> tuple[float, float, int]:
    """Solve Colebrook-White via Newton-Raphson in ``x = 1/sqrt(f)`` from Haaland guess."""
    term_rough = eps_d / 3.7
    haaland_arg = (term_rough ** 1.11) + 6.9 / re_val
    x = -1.8 * math.log10(haaland_arg)
    if x <= 0.0:
        x = 1.0

    inv_ln10 = 1.0 / math.log(10.0)
    b = 2.51 / re_val
    res = 0.0
    iters = 0
    for it in range(1, 51):
        iters = it
        inner = term_rough + b * x
        res = x + 2.0 * math.log10(inner)
        if abs(res) < 1e-14:
            break
        dres = 1.0 + 2.0 * inv_ln10 * b / inner
        step = res / dres
        x_new = x - step
        if x_new <= 0.0:
            x_new = 0.5 * x
        x = x_new
        if abs(step) < 1e-14:
            inner = term_rough + b * x
            res = x + 2.0 * math.log10(inner)
            break

    f_val = 1.0 / (x * x)
    return float(f_val), float(res), iters


def darcy_friction_colebrook(reynolds: float, rel_roughness: float) -> dict[str, Any]:
    """Compute Darcy-Weisbach friction factor and flow regime classification.

    - Laminar (``Re < 2300``): exact Hagen-Poiseuille ``64 / Re``.
    - Transitional (``2300 <= Re < 4000``) and turbulent (``Re >= 4000``):
      Colebrook-White solved by Newton-Raphson from Haaland's initial guess to
      residual ``< 1e-13``.
    """
    re_val = float(reynolds)
    eps_d = float(rel_roughness)
    if not (math.isfinite(re_val) and re_val > 0.0):
        raise ValueError("reynolds must be finite and > 0")
    if not (math.isfinite(eps_d) and eps_d >= 0.0):
        raise ValueError("rel_roughness must be finite and >= 0")

    if re_val < 2300.0:
        f_val = 64.0 / re_val
        return {
            "f": float(f_val),
            "reynolds": re_val,
            "rel_roughness": eps_d,
            "regime": "laminar",
            "residual": 0.0,
            "iterations": 0,
        }

    regime = "transitional" if re_val < 4000.0 else "turbulent"
    f_val, res, iters = _colebrook_solve(re_val, eps_d)
    return {
        "f": f_val,
        "reynolds": re_val,
        "rel_roughness": eps_d,
        "regime": regime,
        "residual": res,
        "iterations": iters,
    }


def _pipe_headloss_and_slope(
    q_val: float,
    length: float,
    diam: float,
    eps: float,
    k_minor: float,
    rho: float,
    mu: float,
) -> tuple[float, float, float, float, str]:
    """Return ``(head_loss_signed, dh_dQ, reynolds, friction_factor, regime)``."""
    area = 0.25 * math.pi * diam * diam
    abs_q = abs(q_val)
    vel_abs = abs_q / area
    re_val = rho * vel_abs * diam / mu
    minor_coef = k_minor / (2.0 * G_ACCEL * area * area)
    r_lam = 128.0 * mu * length / (math.pi * rho * G_ACCEL * (diam ** 4))

    if re_val < 2300.0:
        sign = 1.0 if q_val >= 0.0 else -1.0
        hf_mag = r_lam * abs_q + minor_coef * abs_q * abs_q
        dh_dq = r_lam + 2.0 * minor_coef * abs_q
        f_rep = (64.0 / re_val) if re_val > 1e-12 else math.inf
        return sign * hf_mag, max(dh_dq, r_lam), re_val, f_rep, "laminar"

    eps_d = eps / diam
    f_val, _, _ = _colebrook_solve(re_val, eps_d)
    coef = (f_val * (length / diam) + k_minor) / (2.0 * G_ACCEL * area * area)
    sign = 1.0 if q_val >= 0.0 else -1.0
    hf_mag = coef * abs_q * abs_q

    # Exact derivative including df/dRe from implicit differentiation of Colebrook.
    x = 1.0 / math.sqrt(f_val)
    inner = eps_d / 3.7 + 2.51 * x / re_val
    inv_ln10 = 1.0 / math.log(10.0)
    dg_dx = 1.0 + 2.0 * inv_ln10 * (2.51 / re_val) / inner
    dg_dre = -2.0 * inv_ln10 * (2.51 * x / (re_val * re_val)) / inner
    dx_dre = -dg_dre / dg_dx
    df_dre = -2.0 * (x ** -3) * dx_dre
    df_dq = df_dre * (re_val / abs_q)
    dh_dq = 2.0 * coef * abs_q + (df_dq * (length / diam) / (2.0 * G_ACCEL * area * area)) * abs_q * abs_q
    regime = "transitional" if re_val < 4000.0 else "turbulent"
    return sign * hf_mag, max(dh_dq, 1e-12), re_val, f_val, regime


def solve_pipe_network(
    nodes: Sequence[Any],
    pipes: Sequence[Mapping[str, Any]],
    demand_m3_s: Mapping[Any, float],
    fixed_heads: Mapping[Any, float],
    *,
    rho: float = 998.2,
    mu: float = 1.002e-3,
    tol: float = 1e-11,
    max_iter: int = 100,
) -> dict[str, Any]:
    """Solve a looped or branched pipe network with the Global Gradient Algorithm (GGA).

    Each pipe mapping requires ``from``, ``to``, ``length_m``, ``diameter_m``, and
    ``roughness_m``, with optional ``id`` and ``minor_loss_k`` (default ``0.0``).
    Withdrawals in ``demand_m3_s`` are positive. At least one node must appear in
    ``fixed_heads``.
    """
    node_list = list(nodes)
    if len(node_list) < 2 or len(set(node_list)) != len(node_list):
        raise ValueError("nodes must contain at least 2 unique node identifiers")
    if not pipes:
        raise ValueError("pipes must be non-empty")
    if not fixed_heads:
        raise ValueError("at least one fixed-head node is required")
    if rho <= 0.0 or mu <= 0.0:
        raise ValueError("fluid density rho and dynamic viscosity mu must be > 0")

    node_set = set(node_list)
    for fn in fixed_heads:
        if fn not in node_set:
            raise ValueError(f"fixed_heads node {fn!r} not in nodes")
    for dn in demand_m3_s:
        if dn not in node_set:
            raise ValueError(f"demand node {dn!r} not in nodes")

    unknown_nodes = [n for n in node_list if n not in fixed_heads]
    fixed_nodes = [n for n in node_list if n in fixed_heads]
    unk_idx = {n: i for i, n in enumerate(unknown_nodes)}
    fix_idx = {n: i for i, n in enumerate(fixed_nodes)}
    n_unk = len(unknown_nodes)
    n_fix = len(fixed_nodes)
    n_pipes = len(pipes)

    a12 = np.zeros((n_pipes, n_unk), dtype=float)
    a10 = np.zeros((n_pipes, n_fix), dtype=float)
    parsed_pipes: list[dict[str, Any]] = []
    r_lam_vec = np.zeros(n_pipes, dtype=float)

    for p_idx, p in enumerate(pipes):
        u = p["from"]
        v = p["to"]
        if u not in node_set or v not in node_set or u == v:
            raise ValueError(f"pipe {p_idx} has invalid endpoints ({u!r}, {v!r})")
        length = float(p["length_m"])
        diam = float(p["diameter_m"])
        eps = float(p["roughness_m"])
        k_minor = float(p.get("minor_loss_k", 0.0))
        if length <= 0.0 or diam <= 0.0 or eps < 0.0 or k_minor < 0.0:
            raise ValueError(f"pipe {p_idx} geometry or loss parameters are invalid")
        if u in unk_idx:
            a12[p_idx, unk_idx[u]] = 1.0
        else:
            a10[p_idx, fix_idx[u]] = 1.0
        if v in unk_idx:
            a12[p_idx, unk_idx[v]] = -1.0
        else:
            a10[p_idx, fix_idx[v]] = -1.0
        r_lam_vec[p_idx] = 128.0 * mu * length / (math.pi * rho * G_ACCEL * (diam ** 4))
        parsed_pipes.append(
            {
                "id": p.get("id", f"P{p_idx}"),
                "from": u,
                "to": v,
                "length_m": length,
                "diameter_m": diam,
                "roughness_m": eps,
                "minor_loss_k": k_minor,
            }
        )

    h_fix = np.array([float(fixed_heads[n]) for n in fixed_nodes], dtype=float)
    q_dem = np.array([float(demand_m3_s.get(n, 0.0)) for n in unknown_nodes], dtype=float)

    # Check connectivity of every unknown node to at least one fixed-head node.
    adj: dict[Any, list[Any]] = {n: [] for n in node_list}
    for p in parsed_pipes:
        adj[p["from"]].append(p["to"])
        adj[p["to"]].append(p["from"])
    seen = set(fixed_nodes)
    queue = deque(fixed_nodes)
    while queue:
        cur = queue.popleft()
        for nbr in adj[cur]:
            if nbr not in seen:
                seen.add(nbr)
                queue.append(nbr)
    disconnected = [n for n in unknown_nodes if n not in seen]
    if disconnected:
        raise ValueError(f"pipe network has node(s) disconnected from fixed heads: {disconnected}")

    # Linear Hagen-Poiseuille initialization (satisfies continuity immediately).
    if n_unk > 0:
        d_inv0 = 1.0 / r_lam_vec
        sys0 = (a12.T * d_inv0) @ a12
        rhs0 = -q_dem - (a12.T * d_inv0) @ (a10 @ h_fix)
        h_unk = linalg.solve(sys0, rhs0, assume_a="pos")
        q_vec = d_inv0 * (a12 @ h_unk + a10 @ h_fix)
    else:
        h_unk = np.zeros(0, dtype=float)
        q_vec = (1.0 / r_lam_vec) * (a10 @ h_fix)

    def _eval_state(h_cur: np.ndarray, q_cur: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[str]]:
        hf = np.zeros(n_pipes, dtype=float)
        dh = np.zeros(n_pipes, dtype=float)
        re_arr = np.zeros(n_pipes, dtype=float)
        f_arr = np.zeros(n_pipes, dtype=float)
        regimes: list[str] = []
        for idx_p, pp in enumerate(parsed_pipes):
            h_p, d_p, re_p, f_p, reg_p = _pipe_headloss_and_slope(
                float(q_cur[idx_p]), pp["length_m"], pp["diameter_m"], pp["roughness_m"], pp["minor_loss_k"], rho, mu
            )
            hf[idx_p] = h_p
            dh[idx_p] = d_p
            re_arr[idx_p] = re_p
            f_arr[idx_p] = f_p
            regimes.append(reg_p)
        e_res = a12 @ h_cur + a10 @ h_fix - hf
        c_res = a12.T @ q_cur + q_dem
        return e_res, c_res, hf, dh, re_arr, regimes

    converged = False
    iters = 0
    e_res, c_res, hf, dh, re_arr, regimes = _eval_state(h_unk, q_vec)

    for it in range(1, max_iter + 1):
        iters = it
        max_c = float(np.max(np.abs(c_res))) if n_unk > 0 else 0.0
        max_e = float(np.max(np.abs(e_res)))
        if max_c <= tol and max_e <= max(tol * 10.0, 1e-10):
            converged = True
            break

        d_inv = 1.0 / dh
        if n_unk > 0:
            mat = (a12.T * d_inv) @ a12
            rhs = -(c_res + (a12.T * d_inv) @ e_res)
            delta_h = linalg.solve(mat, rhs, assume_a="pos")
            delta_q = d_inv * (e_res + a12 @ delta_h)
        else:
            delta_h = np.zeros(0, dtype=float)
            delta_q = d_inv * e_res

        merit_0 = max_c + max_e
        alpha = 1.0
        accepted = False
        while alpha >= 1.0 / 1024.0:
            h_try = h_unk + alpha * delta_h
            q_try = q_vec + alpha * delta_q
            e_try, c_try, hf_try, dh_try, re_try, reg_try = _eval_state(h_try, q_try)
            max_c_t = float(np.max(np.abs(c_try))) if n_unk > 0 else 0.0
            max_e_t = float(np.max(np.abs(e_try)))
            if (max_c_t + max_e_t) < merit_0 or (max_c_t <= tol and max_e_t <= max(tol * 10.0, 1e-10)):
                h_unk, q_vec = h_try, q_try
                e_res, c_res, hf, dh, re_arr, regimes = e_try, c_try, hf_try, dh_try, re_try, reg_try
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            h_unk = h_unk + 0.5 * delta_h
            q_vec = q_vec + 0.5 * delta_q
            e_res, c_res, hf, dh, re_arr, regimes = _eval_state(h_unk, q_vec)

    heads: dict[Any, float] = {n: float(fixed_heads[n]) for n in fixed_nodes}
    for n, val in zip(unknown_nodes, h_unk):
        heads[n] = float(val)

    # Final friction factors for reporting.
    pipe_results: list[dict[str, Any]] = []
    for idx_p, pp in enumerate(parsed_pipes):
        area = 0.25 * math.pi * pp["diameter_m"] ** 2
        q_p = float(q_vec[idx_p])
        v_p = q_p / area
        hf_p, _, re_p, f_p, reg_p = _pipe_headloss_and_slope(
            q_p, pp["length_m"], pp["diameter_m"], pp["roughness_m"], pp["minor_loss_k"], rho, mu
        )
        pipe_results.append(
            {
                "id": pp["id"],
                "from": pp["from"],
                "to": pp["to"],
                "flow_m3_s": q_p,
                "velocity_m_s": float(v_p),
                "head_loss_m": float(hf_p),
                "reynolds": float(re_p),
                "friction_factor": float(f_p),
                "regime": reg_p,
            }
        )

    max_c_final = float(np.max(np.abs(c_res))) if n_unk > 0 else 0.0
    max_e_final = float(np.max(np.abs(e_res)))
    fixed_inflows = {
        n: float((a10.T @ q_vec)[fix_idx[n]] + demand_m3_s.get(n, 0.0))
        for n in fixed_nodes
    }

    return {
        "heads_m": heads,
        "pipes": pipe_results,
        "fixed_node_inflows_m3_s": fixed_inflows,
        "max_continuity_residual_m3_s": max_c_final,
        "max_energy_residual_m": max_e_final,
        "converged": converged,
        "iterations": iters,
        "backend": "numpy_scipy",
    }


# ---------------------------------------------------------------------------
# SPICE-Compatible Modified Nodal Analysis (MNA) Circuit Solver
# ---------------------------------------------------------------------------


def _eval_src(val: float | Callable[[float], float], t_val: float) -> float:
    return float(val(t_val) if callable(val) else val)


def _normalize_circuit_elements(
    elements: Sequence[Mapping[str, Any]],
    allowed_types: set[str],
    ground: Any,
) -> tuple[list[dict[str, Any]], list[Any]]:
    if not elements:
        raise ValueError("circuit elements must be non-empty")
    parsed: list[dict[str, Any]] = []
    nodes_seen: list[Any] = []
    seen_set: set[Any] = set()
    used_names: set[str] = set()

    for idx, el in enumerate(elements):
        etype = str(el.get("type", "")).upper()
        if etype not in allowed_types:
            raise ValueError(f"element {idx} type {etype!r} not in allowed types {sorted(allowed_types)}")
        n1 = el["n1"]
        n2 = el["n2"]
        if n1 == n2:
            raise ValueError(f"element {idx} ({etype}) is shorted to the same node {n1!r}")
        name = str(el.get("name", f"{etype}{idx}"))
        if name in used_names:
            raise ValueError(f"duplicate circuit element name: {name!r}")
        used_names.add(name)
        val = el["value"]
        if etype in {"R", "C", "L"}:
            fval = float(val)
            if not (math.isfinite(fval) and fval > 0.0):
                raise ValueError(f"element {name!r} ({etype}) value must be finite and > 0")
            val_clean: Any = fval
        else:
            if callable(val):
                val_clean = val
            else:
                fval = float(val)
                if not math.isfinite(fval):
                    raise ValueError(f"element {name!r} ({etype}) value must be finite")
                val_clean = fval

        ic_val = float(el.get("ic", 0.0))
        if not math.isfinite(ic_val):
            raise ValueError(f"element {name!r} initial condition ic must be finite")

        for nd in (n1, n2):
            if nd not in seen_set:
                seen_set.add(nd)
                nodes_seen.append(nd)
        parsed.append({"type": etype, "name": name, "n1": n1, "n2": n2, "value": val_clean, "ic": ic_val})

    if ground not in seen_set:
        raise ValueError(f"ground node {ground!r} is not connected to any circuit element")

    non_ground = [nd for nd in nodes_seen if nd != ground]
    return parsed, non_ground


def _check_dc_connectivity(parsed: list[dict[str, Any]], ground: Any, non_ground: list[Any]) -> None:
    adj: dict[Any, list[Any]] = {ground: []}
    for nd in non_ground:
        adj[nd] = []
    for el in parsed:
        # Independent current sources provide no DC voltage reference path to ground.
        if el["type"] in {"R", "V", "L"}:
            adj[el["n1"]].append(el["n2"])
            adj[el["n2"]].append(el["n1"])
    seen = {ground}
    queue = deque([ground])
    while queue:
        cur = queue.popleft()
        for nbr in adj[cur]:
            if nbr not in seen:
                seen.add(nbr)
                queue.append(nbr)
    floating = [nd for nd in non_ground if nd not in seen]
    if floating:
        raise ValueError(f"floating node(s) with no DC path to ground: {floating}")


def solve_mna_dc(
    elements: Sequence[Mapping[str, Any]],
    ground: Any = 0,
) -> dict[str, Any]:
    """Solve a linear DC circuit using Modified Nodal Analysis (MNA).

    Supported element types: ``R`` (ohms), ``V`` (volts, ``+`` at ``n1``, ``-`` at ``n2``),
    and ``I`` (amps, flowing from ``n1`` to ``n2``).
    """
    parsed, non_ground = _normalize_circuit_elements(elements, {"R", "V", "I"}, ground)
    _check_dc_connectivity(parsed, ground, non_ground)

    for el in parsed:
        if callable(el["value"]):
            raise ValueError(f"DC source {el['name']!r} must have a numeric value, not a callable")

    node_map = {nd: i for i, nd in enumerate(non_ground)}
    n_nodes = len(non_ground)
    v_sources = [el for el in parsed if el["type"] == "V"]
    n_v = len(v_sources)
    dim = n_nodes + n_v

    mat = np.zeros((dim, dim), dtype=float)
    rhs = np.zeros(dim, dtype=float)

    for el in parsed:
        i1 = node_map.get(el["n1"])
        i2 = node_map.get(el["n2"])
        if el["type"] == "R":
            g = 1.0 / float(el["value"])
            if i1 is not None:
                mat[i1, i1] += g
            if i2 is not None:
                mat[i2, i2] += g
            if i1 is not None and i2 is not None:
                mat[i1, i2] -= g
                mat[i2, i1] -= g
        elif el["type"] == "I":
            ival = float(el["value"])
            if i1 is not None:
                rhs[i1] -= ival
            if i2 is not None:
                rhs[i2] += ival

    for k_idx, el in enumerate(v_sources):
        row = n_nodes + k_idx
        i1 = node_map.get(el["n1"])
        i2 = node_map.get(el["n2"])
        if i1 is not None:
            mat[i1, row] += 1.0
            mat[row, i1] += 1.0
        if i2 is not None:
            mat[i2, row] -= 1.0
            mat[row, i2] -= 1.0
        rhs[row] = float(el["value"])

    if int(np.linalg.matrix_rank(mat)) < dim:
        raise ValueError("singular MNA matrix (check voltage-source loops or floating nodes)")

    sol = linalg.solve(mat, rhs)
    voltages: dict[Any, float] = {ground: 0.0}
    for nd, idx in node_map.items():
        voltages[nd] = float(sol[idx])

    v_currents: dict[str, float] = {el["name"]: float(sol[n_nodes + k]) for k, el in enumerate(v_sources)}
    elem_currents: dict[str, float] = {}
    elem_powers: dict[str, float] = {}
    for el in parsed:
        dv = voltages[el["n1"]] - voltages[el["n2"]]
        if el["type"] == "R":
            cur = dv / float(el["value"])
        elif el["type"] == "V":
            cur = v_currents[el["name"]]
        else:
            cur = float(el["value"])
        elem_currents[el["name"]] = float(cur)
        elem_powers[el["name"]] = float(dv * cur)

    # Check KCL residual at every non-ground node.
    kcl_res = mat[:n_nodes] @ sol - rhs[:n_nodes] if n_nodes > 0 else np.zeros(1)
    return {
        "node_voltages": voltages,
        "voltage_source_currents": v_currents,
        "element_currents": elem_currents,
        "element_powers_w": elem_powers,
        "kcl_max_residual_a": float(np.max(np.abs(kcl_res))),
        "power_balance_residual_w": float(sum(elem_powers.values())),
        "backend": "numpy_scipy",
    }


def solve_mna_transient(
    elements: Sequence[Mapping[str, Any]],
    t_end: float,
    dt: float,
    *,
    method: str = "trapezoidal",
    ground: Any = 0,
) -> dict[str, Any]:
    """Solve a linear RLC circuit transiently using Modified Nodal Analysis (MNA).

    Supported element types: ``R``, ``C``, ``L``, ``V`` (numeric or callable ``v(t)``),
    and ``I`` (numeric or callable ``i(t)``). Initial conditions are passed via
    optional ``ic`` keys on capacitors (initial ``V_n1 - V_n2``) and inductors
    (initial ``I_n1->n2``).
    """
    t_final = float(t_end)
    dt_req = float(dt)
    if t_final <= 0.0 or dt_req <= 0.0:
        raise ValueError("t_end and dt must be > 0")
    meth = str(method).lower()
    if meth not in {"trapezoidal", "backward_euler"}:
        raise ValueError(f"unsupported transient method: {method!r}")

    parsed, non_ground = _normalize_circuit_elements(elements, {"R", "C", "L", "V", "I"}, ground)
    node_map = {nd: i for i, nd in enumerate(non_ground)}
    n_nodes = len(non_ground)
    v_sources = [el for el in parsed if el["type"] == "V"]
    inductors = [el for el in parsed if el["type"] == "L"]
    capacitors = [el for el in parsed if el["type"] == "C"]
    resistors = [el for el in parsed if el["type"] == "R"]
    i_sources = [el for el in parsed if el["type"] == "I"]

    n_v = len(v_sources)
    n_l = len(inductors)
    dim = n_nodes + n_v + n_l

    g_mat = np.zeros((dim, dim), dtype=float)
    c_mat = np.zeros((dim, dim), dtype=float)

    for el in resistors:
        i1, i2 = node_map.get(el["n1"]), node_map.get(el["n2"])
        g = 1.0 / float(el["value"])
        if i1 is not None:
            g_mat[i1, i1] += g
        if i2 is not None:
            g_mat[i2, i2] += g
        if i1 is not None and i2 is not None:
            g_mat[i1, i2] -= g
            g_mat[i2, i1] -= g

    for el in capacitors:
        i1, i2 = node_map.get(el["n1"]), node_map.get(el["n2"])
        cap = float(el["value"])
        if i1 is not None:
            c_mat[i1, i1] += cap
        if i2 is not None:
            c_mat[i2, i2] += cap
        if i1 is not None and i2 is not None:
            c_mat[i1, i2] -= cap
            c_mat[i2, i1] -= cap

    for k_idx, el in enumerate(v_sources):
        row = n_nodes + k_idx
        i1, i2 = node_map.get(el["n1"]), node_map.get(el["n2"])
        if i1 is not None:
            g_mat[i1, row] += 1.0
            g_mat[row, i1] += 1.0
        if i2 is not None:
            g_mat[i2, row] -= 1.0
            g_mat[row, i2] -= 1.0

    for k_idx, el in enumerate(inductors):
        row = n_nodes + n_v + k_idx
        i1, i2 = node_map.get(el["n1"]), node_map.get(el["n2"])
        if i1 is not None:
            g_mat[i1, row] += 1.0
            g_mat[row, i1] += 1.0
        if i2 is not None:
            g_mat[i2, row] -= 1.0
            g_mat[row, i2] -= 1.0
        c_mat[row, row] = -float(el["value"])

    def _source_vec(t_val: float) -> np.ndarray:
        s = np.zeros(dim, dtype=float)
        for el in i_sources:
            ival = _eval_src(el["value"], t_val)
            i1, i2 = node_map.get(el["n1"]), node_map.get(el["n2"])
            if i1 is not None:
                s[i1] -= ival
            if i2 is not None:
                s[i2] += ival
        for k_idx, el in enumerate(v_sources):
            s[n_nodes + k_idx] = _eval_src(el["value"], t_val)
        return s

    # Solve consistent initial state x(0): hold capacitors at ic voltage, inductors at ic current.
    init_elems: list[dict[str, Any]] = []
    for el in resistors:
        init_elems.append(dict(el))
    for el in v_sources:
        init_elems.append({**el, "value": _eval_src(el["value"], 0.0)})
    for el in i_sources:
        init_elems.append({**el, "value": _eval_src(el["value"], 0.0)})
    for el in capacitors:
        init_elems.append({"type": "V", "name": f"__ic_c_{el['name']}", "n1": el["n1"], "n2": el["n2"], "value": el["ic"]})
    for el in inductors:
        init_elems.append({"type": "I", "name": f"__ic_l_{el['name']}", "n1": el["n1"], "n2": el["n2"], "value": el["ic"]})

    x_cur = np.zeros(dim, dtype=float)
    try:
        dc0 = solve_mna_dc(init_elems, ground=ground)
        for nd, idx in node_map.items():
            x_cur[idx] = dc0["node_voltages"][nd]
        for k_idx, el in enumerate(v_sources):
            x_cur[n_nodes + k_idx] = dc0["voltage_source_currents"][el["name"]]
        for k_idx, el in enumerate(inductors):
            x_cur[n_nodes + n_v + k_idx] = el["ic"]
    except ValueError:
        # Preserve explicitly specified capacitor/inductor initial states if DC network has a degenerate loop.
        for k_idx, el in enumerate(inductors):
            x_cur[n_nodes + n_v + k_idx] = el["ic"]

    n_steps = max(1, int(math.ceil(t_final / dt_req - 1e-12)))
    t_grid = np.linspace(0.0, t_final, n_steps + 1) if abs(n_steps * dt_req - t_final) <= 1e-12 * t_final else np.concatenate(
        [np.arange(n_steps, dtype=float) * dt_req, [t_final]]
    )
    hist = np.zeros((n_steps + 1, dim), dtype=float)
    hist[0] = x_cur

    last_h: float | None = None
    lu_piv = None
    s_cur = _source_vec(0.0)

    for step in range(n_steps):
        t_next = float(t_grid[step + 1])
        h_step = t_next - float(t_grid[step])
        s_next = _source_vec(t_next)

        if last_h is None or abs(h_step - last_h) > 1e-15 * max(last_h, 1.0):
            if meth == "trapezoidal":
                lhs = g_mat + (2.0 / h_step) * c_mat
            else:
                lhs = g_mat + (1.0 / h_step) * c_mat
            if int(np.linalg.matrix_rank(lhs)) < dim:
                raise ValueError("singular MNA transient matrix (check voltage-source loops or degenerate topology)")
            lu_piv = linalg.lu_factor(lhs)
            last_h = h_step

        if meth == "trapezoidal":
            rhs = ((2.0 / h_step) * c_mat - g_mat) @ x_cur + s_cur + s_next
        else:
            rhs = (1.0 / h_step) * (c_mat @ x_cur) + s_next

        x_next = linalg.lu_solve(lu_piv, rhs)
        hist[step + 1] = x_next
        x_cur = x_next
        s_cur = s_next

    node_voltages: dict[Any, np.ndarray] = {ground: np.zeros(n_steps + 1, dtype=float)}
    for nd, idx in node_map.items():
        node_voltages[nd] = hist[:, idx].copy()
    v_currents = {el["name"]: hist[:, n_nodes + k].copy() for k, el in enumerate(v_sources)}
    l_currents = {el["name"]: hist[:, n_nodes + n_v + k].copy() for k, el in enumerate(inductors)}
    c_voltages = {
        el["name"]: (node_voltages[el["n1"]] - node_voltages[el["n2"]]).copy()
        for el in capacitors
    }

    # Energy balance diagnostics over the trajectory.
    stored = np.zeros(n_steps + 1, dtype=float)
    for el in capacitors:
        dv = c_voltages[el["name"]]
        stored += 0.5 * float(el["value"]) * dv * dv
    for el in inductors:
        il = l_currents[el["name"]]
        stored += 0.5 * float(el["value"]) * il * il

    p_diss = np.zeros(n_steps + 1, dtype=float)
    for el in resistors:
        dv = node_voltages[el["n1"]] - node_voltages[el["n2"]]
        p_diss += (dv * dv) / float(el["value"])

    p_sup = np.zeros(n_steps + 1, dtype=float)
    for idx_t, t_val in enumerate(t_grid):
        tv = float(t_val)
        for el in v_sources:
            p_sup[idx_t] -= _eval_src(el["value"], tv) * v_currents[el["name"]][idx_t]
        for el in i_sources:
            dv = node_voltages[el["n1"]][idx_t] - node_voltages[el["n2"]][idx_t]
            p_sup[idx_t] -= dv * _eval_src(el["value"], tv)

    dissipated_j = float(np.trapezoid(p_diss, t_grid))
    supplied_j = float(np.trapezoid(p_sup, t_grid))
    delta_stored = float(stored[-1] - stored[0])
    eb_res = supplied_j - dissipated_j - delta_stored
    eb_scale = max(abs(supplied_j), abs(dissipated_j), float(np.max(stored)), 1e-18)

    last_dt = float(t_grid[-1] - t_grid[-2])
    dv_dt_max = float(np.max(np.abs(hist[-1, :n_nodes] - hist[-2, :n_nodes])) / last_dt) if n_nodes > 0 else 0.0
    v_scale = max(float(np.max(np.abs(hist[:, :n_nodes]))) if n_nodes > 0 else 0.0, 1.0)
    steady_reached = bool(dv_dt_max * t_final / v_scale < 1e-3)

    return {
        "t_s": t_grid,
        "method": meth,
        "node_voltages": node_voltages,
        "voltage_source_currents": v_currents,
        "inductor_currents": l_currents,
        "capacitor_voltages": c_voltages,
        "stored_energy_j": stored,
        "dissipated_energy_j": dissipated_j,
        "supplied_energy_j": supplied_j,
        "energy_balance_residual_j": float(eb_res),
        "energy_balance_rel_error": float(abs(eb_res) / eb_scale),
        "steady_state_dv_dt_max": dv_dt_max,
        "steady_state_reached": steady_reached,
        "backend": "numpy_scipy",
    }


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

_CLI_VERBS = (
    "section",
    "truss",
    "beam",
    "heat1d",
    "heat2d",
    "pipe_network",
    "mna_dc",
    "mna_transient",
)


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, np.ndarray):
        return _json_safe(obj.tolist())
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        val = float(obj)
        return val if math.isfinite(val) else None
    if isinstance(obj, Mapping):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return str(obj)
    return obj


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _require_keys(spec: Mapping[str, Any], keys: tuple[str, ...], verb: str) -> None:
    missing = [k for k in keys if k not in spec]
    if missing:
        raise ValueError(f"verb {verb!r} missing required spec keys: {', '.join(missing)}")


def _int_keyed(raw: Mapping[Any, Any], field_name: str) -> dict[int, Any]:
    if not isinstance(raw, Mapping):
        raise ValueError(f"{field_name} must be an object mapping node indices to values")
    return {int(k): v for k, v in raw.items()}


def _dispatch_cli(verb: str, spec: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    if verb == "section":
        _require_keys(spec, ("vertices_2d",), verb)
        sol = section_properties_polygon(spec["vertices_2d"], holes=spec.get("holes"))
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok",
            "ok": True,
            "area": sol["area"],
            "perimeter": sol["perimeter"],
            "centroid": sol["centroid"],
            "Ixx": sol["Ixx"],
            "Iyy": sol["Iyy"],
            "I1": sol["I1"],
            "I2": sol["I2"],
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "truss":
        _require_keys(spec, ("nodes", "elements", "supports", "loads"), verb)
        sol = solve_truss_3d(
            spec["nodes"],
            spec["elements"],
            _int_keyed(spec["supports"], "supports"),
            _int_keyed(spec["loads"], "loads"),
        )
        eq = sol["equilibrium"]
        ok = bool(eq["equilibrium_satisfied"])
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok" if ok else "equilibrium_warning",
            "ok": ok,
            "node_count": len(spec["nodes"]),
            "element_count": len(sol["elements"]),
            "equilibrium_satisfied": ok,
            "force_residual_rel": eq["force_residual_rel"],
            "moment_residual_rel": eq["moment_residual_rel"],
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "beam":
        _require_keys(spec, ("length_m", "E_pa", "I_m4", "n_elem", "supports", "loads"), verb)
        sol = solve_euler_bernoulli_beam(
            spec["length_m"],
            spec["E_pa"],
            spec["I_m4"],
            spec["n_elem"],
            _int_keyed(spec["supports"], "supports"),
            spec["loads"],
            c_max_m=spec.get("c_max_m"),
        )
        eq = sol["equilibrium"]
        ok = bool(eq["equilibrium_satisfied"])
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok" if ok else "equilibrium_warning",
            "ok": ok,
            "max_abs_deflection_m": sol["max_abs_deflection_m"],
            "max_abs_moment_nm": sol["max_abs_moment_nm"],
            "max_stress_pa": sol["max_stress_pa"],
            "equilibrium_satisfied": ok,
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "heat1d":
        _require_keys(
            spec,
            ("length_m", "k", "rho", "cp", "n_nodes", "t_end", "dt", "bc_left", "bc_right", "T0"),
            verb,
        )
        sol = solve_heat_1d_transient(
            spec["length_m"],
            spec["k"],
            spec["rho"],
            spec["cp"],
            spec["n_nodes"],
            spec["t_end"],
            spec["dt"],
            spec["bc_left"],
            spec["bc_right"],
            spec["T0"],
            q_gen=float(spec.get("q_gen", 0.0)),
        )
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok",
            "ok": True,
            "n_nodes": int(spec["n_nodes"]),
            "n_steps": int(len(sol["t_s"]) - 1),
            "energy_balance_rel_error": sol["energy_balance_rel_error"],
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "heat2d":
        _require_keys(spec, ("nx", "ny", "lx", "ly", "k", "bc_dict"), verb)
        sol = solve_heat_2d_steady(
            spec["nx"],
            spec["ny"],
            spec["lx"],
            spec["ly"],
            spec["k"],
            spec["bc_dict"],
            q_gen=float(spec.get("q_gen", 0.0)),
        )
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok",
            "ok": True,
            "nx": int(spec["nx"]),
            "ny": int(spec["ny"]),
            "flux_balance_rel_error": sol["flux_balance_rel_error"],
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "pipe_network":
        _require_keys(spec, ("nodes", "pipes", "demand_m3_s", "fixed_heads"), verb)
        sol = solve_pipe_network(
            spec["nodes"],
            spec["pipes"],
            spec["demand_m3_s"],
            spec["fixed_heads"],
            rho=float(spec.get("rho", 998.2)),
            mu=float(spec.get("mu", 1.002e-3)),
            tol=float(spec.get("tol", 1e-11)),
            max_iter=int(spec.get("max_iter", 100)),
        )
        ok = bool(sol["converged"])
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "converged" if ok else "not_converged",
            "ok": ok,
            "node_count": len(sol["heads_m"]),
            "pipe_count": len(sol["pipes"]),
            "converged": ok,
            "iterations": sol["iterations"],
            "max_continuity_residual_m3_s": sol["max_continuity_residual_m3_s"],
            "max_energy_residual_m": sol["max_energy_residual_m"],
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "mna_dc":
        _require_keys(spec, ("elements",), verb)
        sol = solve_mna_dc(spec["elements"], ground=spec.get("ground", 0))
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok",
            "ok": True,
            "node_count": len(sol["node_voltages"]),
            "kcl_max_residual_a": sol["kcl_max_residual_a"],
            "power_balance_residual_w": sol["power_balance_residual_w"],
            "backend": sol["backend"],
        }
        return sol, report
    if verb == "mna_transient":
        _require_keys(spec, ("elements", "t_end", "dt"), verb)
        sol = solve_mna_transient(
            spec["elements"],
            spec["t_end"],
            spec["dt"],
            method=str(spec.get("method", "trapezoidal")),
            ground=spec.get("ground", 0),
        )
        report = {
            "schema": "render.engineering_sim.report.v1",
            "verb": verb,
            "status": "ok",
            "ok": True,
            "n_steps": int(len(sol["t_s"]) - 1),
            "method": sol["method"],
            "energy_balance_rel_error": sol["energy_balance_rel_error"],
            "steady_state_reached": sol["steady_state_reached"],
            "backend": sol["backend"],
        }
        return sol, report
    raise ValueError(f"Unsupported verb {verb!r}; expected one of {', '.join(_CLI_VERBS)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Industrial engineering solvers CLI.")
    parser.add_argument("verb", choices=_CLI_VERBS, help="Solver verb to execute.")
    parser.add_argument("spec_json", help="Path to JSON specification file.")
    parser.add_argument("out_dir", help="Output directory for solution.json and report.json.")
    args = parser.parse_args(argv)
    try:
        spec_path = Path(args.spec_json)
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(spec, Mapping):
            raise ValueError("spec JSON must be an object")
        solution, report = _dispatch_cli(args.verb, spec)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        _write_json(out_dir / "solution.json", solution)
        _write_json(out_dir / "report.json", report)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(f"engineering_sim {args.verb}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
