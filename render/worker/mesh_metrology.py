"""3D industrial mesh quality and CAD-vs-scan metrology in pure NumPy/SciPy.

Provides cloud-free, standalone mesh analysis and point-cloud deviation checks:
- ``analyze_mesh_quality(vertices, faces)``: topology (watertightness, manifold,
  boundary, and non-manifold edge counts, Euler characteristic), signed volume,
  outward winding check, surface area, bounding box, centroid, exact uniform-density
  inertia tensor via signed tetrahedra, and triangle aspect-ratio histogram.
- ``compare_mesh_deviation(ref_vertices, ref_faces, scan_points)``: exact
  point-to-triangle Euclidean distance (Ericson's 7-region closest-point algorithm,
  KDTree-accelerated for large meshes while keeping exact distance evaluation),
  reporting RMS, mean, P95, max/one-sided Hausdorff deviation, and tolerance rate.
- ``symmetric_hausdorff_points(pts_a, pts_b)``: symmetric and directed Hausdorff
  distances between two point clouds via ``scipy.spatial.cKDTree``.

Optional ``open3d`` installation is detected safely via ``available_metrology_backends()``
and never required.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

_ASPECT_EDGES = np.array([1.0, 1.5, 2.0, 3.0, 5.0, 10.0, np.inf], dtype=float)
_DIRECT_PAIR_LIMIT = 2_000_000
_SCAN_CHUNK_BYTES = 16_000_000


def available_metrology_backends() -> dict[str, dict[str, Any]]:
    """Probe optional 3D metrology backends safely without importing them."""
    found = False
    version: str | None = None
    try:
        found = importlib.util.find_spec("open3d") is not None
        if found:
            version = importlib.metadata.version("open3d")
    except Exception:
        found = False
        version = None
    return {
        "open3d": {
            "available": bool(found),
            "version": version,
            "domain": "metrology_3d",
            "source": "python",
        }
    }


def _validate_mesh(
    vertices: np.ndarray | list[list[float]],
    faces: np.ndarray | list[list[int]],
) -> tuple[np.ndarray, np.ndarray]:
    verts = np.asarray(vertices, dtype=float)
    tris = np.asarray(faces, dtype=np.int64)
    if verts.ndim != 2 or verts.shape[1] != 3 or len(verts) < 3:
        raise ValueError("vertices must have shape (V, 3) with V >= 3")
    if not np.all(np.isfinite(verts)):
        raise ValueError("vertices must contain finite coordinates")
    if tris.ndim != 2 or tris.shape[1] != 3 or len(tris) < 1:
        raise ValueError("faces must have shape (F, 3) with F >= 1")
    if np.any(tris < 0) or np.any(tris >= len(verts)):
        raise ValueError("face vertex indices out of range")
    return verts, tris


def analyze_mesh_quality(
    vertices: np.ndarray | list[list[float]],
    faces: np.ndarray | list[list[int]],
    *,
    density: float = 1.0,
) -> dict[str, Any]:
    """Analyze triangle mesh topology, mass properties, and element quality."""
    if not (np.isfinite(density) and density > 0.0):
        raise ValueError("density must be finite and > 0")
    verts, tris = _validate_mesh(vertices, faces)

    v0 = verts[tris[:, 0]]
    v1 = verts[tris[:, 1]]
    v2 = verts[tris[:, 2]]

    e01 = v1 - v0
    e02 = v2 - v0
    e12 = v2 - v1

    cross = np.cross(e01, e02)
    tri_areas = 0.5 * np.linalg.norm(cross, axis=1)
    surface_area = float(np.sum(tri_areas))
    degenerate_count = int(np.sum(tri_areas <= 1e-15))

    # Undirected edge counts and directed half-edge winding consistency.
    half_edges = np.concatenate(
        [
            tris[:, [0, 1]],
            tris[:, [1, 2]],
            tris[:, [2, 0]],
        ],
        axis=0,
    )
    undir = np.sort(half_edges, axis=1)
    # Encode vertex pairs deterministically in int64/object tuple keys safely via structured view.
    edge_keys, inv, counts = np.unique(undir, axis=0, return_inverse=True, return_counts=True)
    n_edges = len(edge_keys)
    boundary_edges = int(np.sum(counts == 1))
    manifold_edges = int(np.sum(counts == 2))
    non_manifold_edges = int(np.sum(counts >= 3))

    # Check opposite traversal direction for every manifold edge (count == 2).
    is_forward = half_edges[:, 0] < half_edges[:, 1]
    fwd_sum = np.bincount(inv, weights=is_forward.astype(np.int64), minlength=n_edges)
    manifold_mask = counts == 2
    consistent_winding = bool(
        non_manifold_edges == 0
        and (not np.any(manifold_mask) or np.all(fwd_sum[manifold_mask] == 1))
    )
    is_manifold = bool(non_manifold_edges == 0)
    watertight = bool(boundary_edges == 0 and non_manifold_edges == 0)

    # Shift to vertex mean before signed-tetrahedra volume/centroid computation.
    ref = verts.mean(axis=0)
    a0 = v0 - ref
    b0 = v1 - ref
    c0 = v2 - ref
    tet_vol = np.einsum("ij,ij->i", a0, np.cross(b0, c0)) / 6.0
    signed_volume = float(np.sum(tet_vol))
    outward_winding = bool(watertight and consistent_winding and signed_volume > 0.0)

    if abs(signed_volume) > 1e-18:
        centroid_local = np.sum(tet_vol[:, None] * (a0 + b0 + c0) * 0.25, axis=0) / signed_volume
        centroid = ref + centroid_local
    elif surface_area > 0.0:
        centroid = np.sum(tri_areas[:, None] * (v0 + v1 + v2) / 3.0, axis=0) / surface_area
    else:
        centroid = ref.copy()

    # Exact uniform-density inertia tensor directly in centroid frame (signed tetrahedra).
    ac = v0 - centroid
    bc = v1 - centroid
    cc = v2 - centroid
    sc = ac + bc + cc
    vt_c = np.einsum("ij,ij->i", ac, np.cross(bc, cc)) / 6.0
    w_c = vt_c / 20.0
    cov = (
        np.einsum("t,ti,tj->ij", w_c, ac, ac)
        + np.einsum("t,ti,tj->ij", w_c, bc, bc)
        + np.einsum("t,ti,tj->ij", w_c, cc, cc)
        + np.einsum("t,ti,tj->ij", w_c, sc, sc)
    )
    # Orient covariance consistently with positive solid mass when watertight mesh is inverted.
    if signed_volume < 0.0:
        cov = -cov
    inertia_tensor = float(density) * (np.trace(cov) * np.eye(3, dtype=float) - cov)
    mass = float(density) * abs(signed_volume)

    # Triangle aspect ratio: AR = abc / (8 (s-a)(s-b)(s-c)) (1.0 for equilateral).
    len_a = np.linalg.norm(e01, axis=1)
    len_b = np.linalg.norm(e12, axis=1)
    len_c = np.linalg.norm(e02, axis=1)
    semi = 0.5 * (len_a + len_b + len_c)
    denom = 8.0 * (semi - len_a) * (semi - len_b) * (semi - len_c)
    aspect = np.where(denom > 1e-24, (len_a * len_b * len_c) / np.maximum(denom, 1e-24), np.inf)
    hist_counts, _ = np.histogram(aspect, bins=_ASPECT_EDGES)
    finite_aspect = aspect[np.isfinite(aspect)]

    bbox_min = verts.min(axis=0)
    bbox_max = verts.max(axis=0)
    used_verts = int(len(np.unique(tris)))

    return {
        "vertex_count": int(len(verts)),
        "used_vertex_count": used_verts,
        "face_count": int(len(tris)),
        "edge_count": int(n_edges),
        "manifold_edge_count": manifold_edges,
        "boundary_edge_count": boundary_edges,
        "non_manifold_edge_count": non_manifold_edges,
        "watertight": watertight,
        "is_manifold": is_manifold,
        "consistent_winding": consistent_winding,
        "outward_winding": outward_winding,
        "euler_characteristic": int(used_verts - n_edges + len(tris)),
        "signed_volume": signed_volume,
        "volume": abs(signed_volume),
        "density": float(density),
        "mass": mass,
        "surface_area": surface_area,
        "degenerate_face_count": degenerate_count,
        "bbox_min": bbox_min,
        "bbox_max": bbox_max,
        "bbox_extents": bbox_max - bbox_min,
        "centroid": centroid,
        "inertia_tensor": inertia_tensor,
        "aspect_ratio": {
            "min": float(np.min(aspect)),
            "median": float(np.median(finite_aspect)) if len(finite_aspect) else float(np.inf),
            "p95": float(np.percentile(finite_aspect, 95)) if len(finite_aspect) else float(np.inf),
            "max": float(np.max(aspect)),
            "bin_edges": _ASPECT_EDGES.copy(),
            "counts": hist_counts,
        },
        "backend": "numpy_scipy",
    }


def _closest_point_distances_batch(
    pts: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Exact squared distances from M points ``(M, 3)`` to F triangles ``(F, 3)``.

    Implements Ericson's 7-region closest-point-on-triangle algorithm vectorized
    across ``(M, F)``. Returns ``(min_dist, best_face_local_idx)``.
    """
    ab = b - a  # (F, 3)
    ac = c - a
    bc = c - b

    p = pts[:, None, :]  # (M, 1, 3)
    ap = p - a[None, :, :]  # (M, F, 3)
    bp = p - b[None, :, :]
    cp = p - c[None, :, :]

    d1 = np.einsum("mfi,fi->mf", ap, ab)
    d2 = np.einsum("mfi,fi->mf", ap, ac)
    d3 = np.einsum("mfi,fi->mf", bp, ab)
    d4 = np.einsum("mfi,fi->mf", bp, ac)
    d5 = np.einsum("mfi,fi->mf", cp, ab)
    d6 = np.einsum("mfi,fi->mf", cp, ac)

    vc = d1 * d4 - d3 * d2
    vb = d5 * d2 - d1 * d6
    va = d3 * d6 - d5 * d4

    # Initialize with region 7 (face interior), then overwrite Voronoi boundary regions.
    m, f = ap.shape[0], ap.shape[1]
    closest = np.empty((m, f, 3), dtype=float)
    assigned = np.zeros((m, f), dtype=bool)

    mask_a = (d1 <= 0.0) & (d2 <= 0.0)
    if np.any(mask_a):
        closest[mask_a] = np.broadcast_to(a[None, :, :], (m, f, 3))[mask_a]
        assigned |= mask_a

    mask_b = (~assigned) & (d3 >= 0.0) & (d4 <= d3)
    if np.any(mask_b):
        closest[mask_b] = np.broadcast_to(b[None, :, :], (m, f, 3))[mask_b]
        assigned |= mask_b

    mask_ab = (~assigned) & (vc <= 0.0) & (d1 >= 0.0) & (d3 <= 0.0)
    if np.any(mask_ab):
        denom_ab = d1 - d3
        t_ab = np.where(np.abs(denom_ab) > 1e-30, d1 / np.where(np.abs(denom_ab) > 1e-30, denom_ab, 1.0), 0.0)
        q_ab = a[None, :, :] + t_ab[:, :, None] * ab[None, :, :]
        closest[mask_ab] = q_ab[mask_ab]
        assigned |= mask_ab

    mask_c = (~assigned) & (d6 >= 0.0) & (d5 <= d6)
    if np.any(mask_c):
        closest[mask_c] = np.broadcast_to(c[None, :, :], (m, f, 3))[mask_c]
        assigned |= mask_c

    mask_ac = (~assigned) & (vb <= 0.0) & (d2 >= 0.0) & (d6 <= 0.0)
    if np.any(mask_ac):
        denom_ac = d2 - d6
        t_ac = np.where(np.abs(denom_ac) > 1e-30, d2 / np.where(np.abs(denom_ac) > 1e-30, denom_ac, 1.0), 0.0)
        q_ac = a[None, :, :] + t_ac[:, :, None] * ac[None, :, :]
        closest[mask_ac] = q_ac[mask_ac]
        assigned |= mask_ac

    d4_d3 = d4 - d3
    d5_d6 = d5 - d6
    mask_bc = (~assigned) & (va <= 0.0) & (d4_d3 >= 0.0) & (d5_d6 >= 0.0)
    if np.any(mask_bc):
        denom_bc = d4_d3 + d5_d6
        t_bc = np.where(np.abs(denom_bc) > 1e-30, d4_d3 / np.where(np.abs(denom_bc) > 1e-30, denom_bc, 1.0), 0.0)
        q_bc = b[None, :, :] + t_bc[:, :, None] * bc[None, :, :]
        closest[mask_bc] = q_bc[mask_bc]
        assigned |= mask_bc

    mask_int = ~assigned
    if np.any(mask_int):
        s_abc = va + vb + vc
        safe = np.abs(s_abc) > 1e-30
        inv = np.where(safe, 1.0 / np.where(safe, s_abc, 1.0), 0.0)
        v_b = vb * inv
        w_c = vc * inv
        q_int = a[None, :, :] + ab[None, :, :] * v_b[:, :, None] + ac[None, :, :] * w_c[:, :, None]
        # Degenerate zero-area triangles fall back to nearest vertex.
        if np.any(mask_int & (~safe)):
            da2 = np.sum(ap * ap, axis=2)
            db2 = np.sum(bp * bp, axis=2)
            dc2 = np.sum(cp * cp, axis=2)
            use_b = db2 < da2
            use_c = (dc2 < da2) & (dc2 < db2)
            q_fb = np.broadcast_to(a[None, :, :], (m, f, 3)).copy()
            q_fb[use_b] = np.broadcast_to(b[None, :, :], (m, f, 3))[use_b]
            q_fb[use_c] = np.broadcast_to(c[None, :, :], (m, f, 3))[use_c]
            q_int[~safe] = q_fb[~safe]
        closest[mask_int] = q_int[mask_int]

    diff = p - closest
    dist2 = np.einsum("mfi,mfi->mf", diff, diff)
    best_idx = np.argmin(dist2, axis=1)
    best_d2 = dist2[np.arange(m), best_idx]
    return np.sqrt(np.maximum(best_d2, 0.0)), best_idx


def _point_to_single_tri_dists(pt: np.ndarray, a: np.ndarray, b: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return _closest_point_distances_batch(pt[None, :], a, b, c)


def compare_mesh_deviation(
    ref_vertices: np.ndarray | list[list[float]],
    ref_faces: np.ndarray | list[list[int]],
    scan_points: np.ndarray | list[list[float]],
    *,
    tolerance: float | None = None,
) -> dict[str, Any]:
    """Compute exact point-to-triangle deviation of ``scan_points`` against a reference mesh.

    For small/medium workloads, evaluates all point-triangle pairs directly in
    memory-bounded vectorized chunks. For larger meshes, uses a ``cKDTree`` on
    triangle centroids to obtain an upper bound and filters triangles by their
    exact circumsphere bound ``||p - c_t|| - R_t <= ub``, preserving exactness.
    """
    verts, tris = _validate_mesh(ref_vertices, ref_faces)
    pts = np.asarray(scan_points, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 3 or len(pts) < 1:
        raise ValueError("scan_points must have shape (M, 3) with M >= 1")
    if not np.all(np.isfinite(pts)):
        raise ValueError("scan_points must contain finite coordinates")
    if tolerance is not None and not (np.isfinite(tolerance) and tolerance >= 0.0):
        raise ValueError("tolerance must be finite and >= 0")

    a = verts[tris[:, 0]]
    b = verts[tris[:, 1]]
    c = verts[tris[:, 2]]
    n_pts = len(pts)
    n_faces = len(tris)

    distances = np.empty(n_pts, dtype=float)
    closest_faces = np.empty(n_pts, dtype=np.int64)

    if n_pts * n_faces <= _DIRECT_PAIR_LIMIT:
        chunk_rows = max(1, _SCAN_CHUNK_BYTES // max(n_faces * 24, 1))
        for start in range(0, n_pts, chunk_rows):
            end = min(start + chunk_rows, n_pts)
            d_sub, f_sub = _closest_point_distances_batch(pts[start:end], a, b, c)
            distances[start:end] = d_sub
            closest_faces[start:end] = f_sub
    else:
        tri_centers = (a + b + c) / 3.0
        tri_radii = np.maximum(
            np.maximum(np.linalg.norm(a - tri_centers, axis=1), np.linalg.norm(b - tri_centers, axis=1)),
            np.linalg.norm(c - tri_centers, axis=1),
        )
        max_rad = float(np.max(tri_radii))
        tree = cKDTree(tri_centers)
        k_init = min(8, n_faces)
        _, cand_init = tree.query(pts, k=k_init)
        if k_init == 1:
            cand_init = cand_init[:, None]
        for idx in range(n_pts):
            pt = pts[idx]
            seed_ids = cand_init[idx]
            d_seed, f_loc = _point_to_single_tri_dists(pt, a[seed_ids], b[seed_ids], c[seed_ids])
            ub = float(d_seed[0])
            best_face = int(seed_ids[int(f_loc[0])])
            ball = tree.query_ball_point(pt, ub + max_rad + 1e-12)
            if len(ball) > len(seed_ids):
                cand_arr = np.asarray(ball, dtype=np.int64)
                # Tight per-triangle sphere filter keeps distance exact.
                d_cent = np.linalg.norm(tri_centers[cand_arr] - pt, axis=1)
                keep = cand_arr[(d_cent - tri_radii[cand_arr]) <= ub + 1e-12]
                if len(keep) > 0:
                    d_ref, f_ref = _point_to_single_tri_dists(pt, a[keep], b[keep], c[keep])
                    if float(d_ref[0]) < ub:
                        ub = float(d_ref[0])
                        best_face = int(keep[int(f_ref[0])])
            distances[idx] = ub
            closest_faces[idx] = best_face

    rms = float(np.sqrt(np.mean(distances * distances)))
    mean = float(np.mean(distances))
    p95 = float(np.percentile(distances, 95))
    max_d = float(np.max(distances))
    tol_rate = float(np.mean(distances <= float(tolerance))) if tolerance is not None else None

    return {
        "n_points": int(n_pts),
        "distances": distances,
        "closest_face_indices": closest_faces,
        "rms": rms,
        "mean": mean,
        "p95": p95,
        "max": max_d,
        "hausdorff_one_sided": max_d,
        "tolerance": float(tolerance) if tolerance is not None else None,
        "tolerance_pass_rate": tol_rate,
        "backend": "numpy_scipy",
    }


def symmetric_hausdorff_points(
    pts_a: np.ndarray | list[list[float]],
    pts_b: np.ndarray | list[list[float]],
) -> dict[str, float]:
    """Compute exact symmetric and directed Hausdorff distances between two point clouds."""
    a = np.asarray(pts_a, dtype=float)
    b = np.asarray(pts_b, dtype=float)
    if a.ndim != 2 or b.ndim != 2 or a.shape[1] != b.shape[1] or a.shape[1] < 1:
        raise ValueError("pts_a and pts_b must be 2D arrays with matching positive column counts")
    if len(a) < 1 or len(b) < 1:
        raise ValueError("pts_a and pts_b must both be non-empty")
    if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
        raise ValueError("pts_a and pts_b must contain finite coordinates")

    tree_a = cKDTree(a)
    tree_b = cKDTree(b)
    d_ab, _ = tree_b.query(a)
    d_ba, _ = tree_a.query(b)
    dir_ab = float(np.max(d_ab))
    dir_ba = float(np.max(d_ba))
    return {
        "hausdorff": float(max(dir_ab, dir_ba)),
        "directed_a_to_b": dir_ab,
        "directed_b_to_a": dir_ba,
        "rms_a_to_b": float(np.sqrt(np.mean(d_ab * d_ab))),
        "rms_b_to_a": float(np.sqrt(np.mean(d_ba * d_ba))),
    }


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

_CLI_VERBS = ("quality", "deviation")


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
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return str(obj)
    return obj


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(_json_safe(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _require_keys(spec: dict[str, Any], keys: tuple[str, ...], verb: str) -> None:
    missing = [k for k in keys if k not in spec]
    if missing:
        raise ValueError(f"verb {verb!r} missing required spec keys: {', '.join(missing)}")


def _dispatch_cli(verb: str, spec: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    if verb == "quality":
        _require_keys(spec, ("vertices", "faces"), verb)
        res = analyze_mesh_quality(
            spec["vertices"],
            spec["faces"],
            density=float(spec.get("density", 1.0)),
        )
        report = {
            "schema": "render.mesh_metrology.report.v1",
            "verb": verb,
            "status": "ok",
            "ok": True,
            "vertex_count": res["vertex_count"],
            "face_count": res["face_count"],
            "watertight": res["watertight"],
            "is_manifold": res["is_manifold"],
            "consistent_winding": res["consistent_winding"],
            "outward_winding": res["outward_winding"],
            "volume": res["volume"],
            "surface_area": res["surface_area"],
            "backend": res["backend"],
        }
        return res, report
    if verb == "deviation":
        _require_keys(spec, ("ref_vertices", "ref_faces", "scan_points"), verb)
        tol = spec.get("tolerance")
        res = compare_mesh_deviation(
            spec["ref_vertices"],
            spec["ref_faces"],
            spec["scan_points"],
            tolerance=float(tol) if tol is not None else None,
        )
        tol_rate = res["tolerance_pass_rate"]
        status = "ok" if tol_rate is None or tol_rate >= 1.0 else "tolerance_exceeded"
        report = {
            "schema": "render.mesh_metrology.report.v1",
            "verb": verb,
            "status": status,
            "ok": True,
            "n_points": res["n_points"],
            "rms": res["rms"],
            "mean": res["mean"],
            "p95": res["p95"],
            "max": res["max"],
            "hausdorff_one_sided": res["hausdorff_one_sided"],
            "tolerance": res["tolerance"],
            "tolerance_pass_rate": tol_rate,
            "backend": res["backend"],
        }
        return res, report
    raise ValueError(f"Unsupported verb {verb!r}; expected one of {', '.join(_CLI_VERBS)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="3D mesh metrology CLI.")
    parser.add_argument("verb", choices=_CLI_VERBS, help="Metrology verb to execute.")
    parser.add_argument("spec_json", help="Path to JSON specification file.")
    parser.add_argument("out_dir", help="Output directory for metrology.json and report.json.")
    args = parser.parse_args(argv)
    try:
        spec_path = Path(args.spec_json)
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if not isinstance(spec, dict):
            raise ValueError("spec JSON must be an object")
        metrology, report = _dispatch_cli(args.verb, spec)
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        _write_json(out_dir / "metrology.json", metrology)
        _write_json(out_dir / "report.json", report)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        print(f"mesh_metrology {args.verb}: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
