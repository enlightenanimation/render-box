"""Pure-Python MJCF XML auditor and contact-pair pruning recommender for MJX / ``mujoco_warp`` GPU readiness.

    python mjx_audit.py <model.xml> [--max-explicit-pairs 32] [--max-hull-vertices 200]

Checks the five observed MJX / ``mujoco_warp`` incompatibilities without importing MuJoCo, JAX, or Warp:

1. ``<option><flag multiccd="enable"/></option>`` (``MJX_MULTICCD_ENABLED``)
2. Effective ``condim="6"`` paired with ``<option cone="elliptic"/>`` (``MJX_CONDIM6_ELLIPTIC``)
3. ``<option noslip_iterations="N"/>`` with ``N > 0`` (``MJX_NOSLIP_ITERATIONS``)
4. Large static explicit ``<contact><pair>`` tables (``MJX_LARGE_CONTACT_PAIR_TABLE``), with a sound
   ``contype``/``conaffinity`` bitmask pruning plan verified to introduce zero false-positive contacts
   among the model's geoms
5. Collision mesh hulls exceeding ``max_hull_vertices`` (default ``200``, ``MJX_HULL_TOO_LARGE``), reading
   inline ``vertex`` attributes or external ``.obj``, ASCII/binary ``.stl``, and ``.msh`` assets when
   ``base_dir`` is available (or ``mesh_vertices`` overrides are supplied).
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping

SCHEMA = "render.mjx_audit.v1"
DEFAULT_MAX_EXPLICIT_PAIRS = 32
DEFAULT_MAX_HULL_VERTICES = 200
#: MuJoCo stores contype and conaffinity as 32-bit signed integers (bits 0..30).
MAX_MASK_BITS = 31
#: Attributes on <contact><pair> that override geom-level contact parameters and cannot be dropped silently.
PAIR_OVERRIDE_ATTRS = frozenset({"condim", "friction", "solref", "solimp", "margin", "gap", "solreffriction"})


def _parse_int(value: str | None, default: int = 0) -> int:
    if value is None:
        return default
    try:
        return int(value.strip())
    except ValueError:
        try:
            fval = float(value.strip())
            return int(fval) if math.isfinite(fval) else default
        except ValueError:
            return default


def _parse_int_strict(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value.strip())
    except ValueError:
        return None


def _parse_defaults(root: ET.Element) -> dict[str, dict[str, dict[str, str]]]:
    """Collect inherited ``<default>`` attribute tables keyed by class name (``""`` for the root default)."""
    tables: dict[str, dict[str, dict[str, str]]] = {}

    def walk(node: ET.Element, parent: dict[str, dict[str, str]]) -> None:
        cls_name = (node.attrib.get("class") or "").strip()
        merged = {tag: dict(attrs) for tag, attrs in parent.items()}
        for child in node:
            if child.tag == "default":
                continue
            existing = merged.get(child.tag, {})
            existing.update(child.attrib)
            merged[child.tag] = existing
        tables[cls_name] = merged
        for child in node:
            if child.tag == "default":
                walk(child, merged)

    for top in root.findall("default"):
        walk(top, {})
    return tables


def _effective_attrs(
    tag: str,
    elem: ET.Element,
    defaults: Mapping[str, Mapping[str, Mapping[str, str]]],
    active_class: str,
) -> dict[str, str]:
    cls_name = (elem.attrib.get("class") or active_class or "").strip()
    base = defaults.get(cls_name) or defaults.get("") or {}
    merged = dict(base.get(tag, {}))
    merged.update(elem.attrib)
    return merged


def _collect_bodies_and_geoms(
    root: ET.Element,
    defaults: Mapping[str, Mapping[str, Mapping[str, str]]],
) -> tuple[dict[str, dict[str, Any]], dict[str, str | None]]:
    """Walk ``<worldbody>`` and return geom metadata and body parent map."""
    geoms: dict[str, dict[str, Any]] = {}
    body_parent: dict[str, str | None] = {"world": None}
    unnamed_body = 0
    unnamed_geom = 0

    def walk_body(node: ET.Element, parent_name: str | None, inherited_class: str) -> None:
        nonlocal unnamed_body, unnamed_geom
        if node.tag == "worldbody":
            body_name = "world"
        else:
            raw_bname = (node.attrib.get("name") or "").strip()
            if raw_bname:
                body_name = raw_bname
            else:
                body_name = f"__body_{unnamed_body}"
                unnamed_body += 1
            body_parent[body_name] = parent_name
        childclass = (node.attrib.get("childclass") or inherited_class or "").strip()

        for geom in node.findall("geom"):
            attrs = _effective_attrs("geom", geom, defaults, childclass)
            raw_gname = (geom.attrib.get("name") or "").strip()
            if raw_gname:
                gname = raw_gname
            else:
                gname = f"__geom_{unnamed_geom}"
                unnamed_geom += 1
            contype = _parse_int(attrs.get("contype"), 1)
            conaffinity = _parse_int(attrs.get("conaffinity"), 1)
            condim = _parse_int(attrs.get("condim"), 3)
            mesh_name = (attrs.get("mesh") or "").strip() or None
            gtype = (attrs.get("type") or ("mesh" if mesh_name else "sphere")).strip().lower()
            geoms[gname] = {
                "name": gname,
                "explicit_name": bool(raw_gname),
                "body": body_name,
                "type": gtype,
                "mesh": mesh_name,
                "contype": contype,
                "conaffinity": conaffinity,
                "condim": condim,
                "class": (geom.attrib.get("class") or childclass or "").strip(),
                "has_explicit_condim": "condim" in geom.attrib,
            }

        for child in node.findall("body"):
            walk_body(child, body_name, childclass)

    for wb in root.findall("worldbody"):
        walk_body(wb, None, "")
    return geoms, body_parent


def _collect_options(root: ET.Element) -> dict[str, Any]:
    cone = "pyramidal"
    noslip_iterations = 0
    noslip_tolerance: float | None = None
    multiccd_flags: list[dict[str, str]] = []
    for idx, opt in enumerate(root.findall("option")):
        if "cone" in opt.attrib:
            cone = opt.attrib["cone"].strip().lower()
        if "noslip_iterations" in opt.attrib:
            noslip_iterations = _parse_int(opt.attrib["noslip_iterations"], 0)
        if "noslip_tolerance" in opt.attrib:
            try:
                noslip_tolerance = float(opt.attrib["noslip_tolerance"].strip())
            except ValueError:
                noslip_tolerance = None
        for fidx, flag in enumerate(opt.findall("flag")):
            if "multiccd" in flag.attrib:
                val = flag.attrib["multiccd"].strip().lower()
                multiccd_flags.append({"location": f"option[{idx}]/flag[{fidx}]", "value": val})
    return {
        "cone": cone,
        "noslip_iterations": noslip_iterations,
        "noslip_tolerance": noslip_tolerance,
        "multiccd_flags": multiccd_flags,
    }


def _collect_excludes(root: ET.Element) -> set[tuple[str, str]]:
    excluded: set[tuple[str, str]] = set()
    for contact in root.findall("contact"):
        for exc in contact.findall("exclude"):
            b1 = (exc.attrib.get("body1") or "").strip()
            b2 = (exc.attrib.get("body2") or "").strip()
            if b1 and b2:
                excluded.add((b1, b2) if b1 <= b2 else (b2, b1))
    return excluded


def _is_body_adjacent_or_excluded(
    b1: str | None,
    b2: str | None,
    body_parent: Mapping[str, str | None],
    excluded_bodies: set[tuple[str, str]],
) -> bool:
    if not b1 or not b2:
        return False
    if b1 == b2:
        return True
    key = (b1, b2) if b1 <= b2 else (b2, b1)
    if key in excluded_bodies:
        return True
    return body_parent.get(b1) == b2 or body_parent.get(b2) == b1


def _pair_matches_bitmask(ct1: int, ca1: int, ct2: int, ca2: int) -> bool:
    return ((ct1 & ca2) != 0) or ((ct2 & ca1) != 0)


def _count_unique_triples(values: list[tuple[float, float, float]]) -> int:
    # Quantise to 1e-9 to collapse duplicated unindexed vertices (e.g. STL facets) without merging distinct geometry.
    return len({(round(x, 9), round(y, 9), round(z, 9)) for x, y, z in values})


def _mesh_vertices_from_inline(vertex_text: str) -> tuple[int, int]:
    tokens = [t for t in vertex_text.replace(",", " ").split() if t]
    floats: list[float] = []
    for tok in tokens:
        try:
            floats.append(float(tok))
        except ValueError:
            break
    n = len(floats) // 3
    triples = [(floats[3 * i], floats[3 * i + 1], floats[3 * i + 2]) for i in range(n)]
    return _count_unique_triples(triples), n


def _mesh_vertices_from_obj(path: Path) -> tuple[int, int]:
    triples: list[tuple[float, float, float]] = []
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.startswith("v "):
                parts = line.split()
                if len(parts) >= 4:
                    try:
                        triples.append((float(parts[1]), float(parts[2]), float(parts[3])))
                    except ValueError:
                        continue
    return _count_unique_triples(triples), len(triples)


def _mesh_vertices_from_stl(path: Path) -> tuple[int, int]:
    raw = path.read_bytes()
    if len(raw) >= 84:
        tri_count = struct.unpack_from("<I", raw, 80)[0]
        if len(raw) == 84 + 50 * tri_count:
            triples: list[tuple[float, float, float]] = []
            offset = 84
            for _ in range(tri_count):
                # Skip 12-byte normal, read 3 vertices (9 float32s), skip 2-byte attribute count.
                coords = struct.unpack_from("<9f", raw, offset + 12)
                triples.append((coords[0], coords[1], coords[2]))
                triples.append((coords[3], coords[4], coords[5]))
                triples.append((coords[6], coords[7], coords[8]))
                offset += 50
            return _count_unique_triples(triples), len(triples)
    text = raw.decode("utf-8", errors="replace")
    triples = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("vertex "):
            parts = stripped.split()
            if len(parts) >= 4:
                try:
                    triples.append((float(parts[1]), float(parts[2]), float(parts[3])))
                except ValueError:
                    continue
    return _count_unique_triples(triples), len(triples)


def _mesh_vertices_from_msh(path: Path) -> tuple[int, int] | None:
    raw = path.read_bytes()
    if len(raw) < 16:
        return None
    nvertex, nnormal, ntexcoord, nface = struct.unpack_from("<4i", raw, 0)
    if nvertex < 0 or nnormal < 0 or ntexcoord < 0 or nface < 0:
        return None
    expected = 16 + 4 * (3 * nvertex + 3 * nnormal + 2 * ntexcoord + 3 * nface)
    if len(raw) != expected:
        return None
    return nvertex, nvertex


def _read_mesh_vertex_count(
    mesh_name: str,
    mesh_file: str | None,
    inline_vertex: str | None,
    base_dir: Path | None,
    meshdir: str,
    mesh_vertices: Mapping[str, int] | None,
) -> tuple[int | None, int | None, str]:
    if mesh_vertices is not None:
        if mesh_name in mesh_vertices:
            cnt = int(mesh_vertices[mesh_name])
            return cnt, cnt, "caller_override"
        if mesh_file and mesh_file in mesh_vertices:
            cnt = int(mesh_vertices[mesh_file])
            return cnt, cnt, "caller_override"
        if mesh_file and Path(mesh_file).name in mesh_vertices:
            cnt = int(mesh_vertices[Path(mesh_file).name])
            return cnt, cnt, "caller_override"
    if inline_vertex:
        uniq, raw_n = _mesh_vertices_from_inline(inline_vertex)
        return uniq, raw_n, "inline_vertices"
    if not mesh_file or base_dir is None:
        return None, None, "uninspected"
    candidate = Path(mesh_file)
    if not candidate.is_absolute():
        joined = base_dir / meshdir / candidate if meshdir else base_dir / candidate
        candidate = joined if joined.is_file() else (base_dir / candidate)
    if not candidate.is_file():
        return None, None, "missing_file"
    suffix = candidate.suffix.lower()
    if suffix == ".obj":
        uniq, raw_n = _mesh_vertices_from_obj(candidate)
        return uniq, raw_n, "obj_unique_vertices"
    if suffix == ".stl":
        uniq, raw_n = _mesh_vertices_from_stl(candidate)
        return uniq, raw_n, "stl_unique_vertices"
    if suffix == ".msh":
        parsed = _mesh_vertices_from_msh(candidate)
        if parsed is not None:
            return parsed[0], parsed[1], "msh_header"
    return None, None, "unsupported_format"


def recommend_pair_pruning(
    root: ET.Element,
    *,
    defaults: Mapping[str, Mapping[str, Mapping[str, str]]] | None = None,
    geoms: Mapping[str, Mapping[str, Any]] | None = None,
    body_parent: Mapping[str, str | None] | None = None,
    max_explicit_pairs: int = DEFAULT_MAX_EXPLICIT_PAIRS,
) -> dict[str, Any]:
    """Analyse ``<contact><pair>`` tables and propose a zero-false-positive ``contype``/``conaffinity`` plan."""
    if defaults is None:
        defaults = _parse_defaults(root)
    if geoms is None or body_parent is None:
        geoms, body_parent = _collect_bodies_and_geoms(root, defaults)
    excluded_bodies = _collect_excludes(root)

    explicit_pairs: list[dict[str, Any]] = []
    seen_undirected: set[tuple[str, str]] = set()
    duplicate_pairs: list[list[str]] = []
    self_pairs: list[list[str]] = []
    override_pairs: list[dict[str, Any]] = []
    blocked_by_exclude: list[list[str]] = []
    pure_edges: set[tuple[str, str]] = set()

    for c_idx, contact in enumerate(root.findall("contact")):
        for p_idx, pair in enumerate(contact.findall("pair")):
            eff = _effective_attrs("pair", pair, defaults, "")
            g1 = (eff.get("geom1") or "").strip()
            g2 = (eff.get("geom2") or "").strip()
            loc = f"contact[{c_idx}]/pair[{p_idx}]"
            explicit_pairs.append({"geom1": g1, "geom2": g2, "location": loc, "attrs": dict(pair.attrib)})
            if not g1 or not g2:
                continue
            if g1 == g2:
                self_pairs.append([g1, g2])
                continue
            key = (g1, g2) if g1 <= g2 else (g2, g1)
            if key in seen_undirected:
                duplicate_pairs.append([g1, g2])
                continue
            seen_undirected.add(key)

            overrides = sorted(k for k in pair.attrib if k in PAIR_OVERRIDE_ATTRS)
            if overrides:
                override_pairs.append({"geom1": key[0], "geom2": key[1], "location": loc, "attrs": overrides})
                continue
            b1 = geoms.get(key[0], {}).get("body")
            b2 = geoms.get(key[1], {}).get("body")
            if _is_body_adjacent_or_excluded(b1, b2, body_parent, excluded_bodies):
                blocked_by_exclude.append([key[0], key[1]])
                continue
            pure_edges.add(key)

    # Identify all geoms involved in pure-enable edges and bits already used by non-table active geoms.
    pure_geoms = sorted({g for edge in pure_edges for g in edge})
    pure_geom_set = set(pure_geoms)
    reserved_bits = 0
    for gname, ginfo in geoms.items():
        if gname in pure_geom_set:
            continue
        reserved_bits |= int(ginfo["contype"]) | int(ginfo["conaffinity"])
    available_bits = [b for b in range(MAX_MASK_BITS) if not (reserved_bits & (1 << b))]

    adj: dict[str, set[str]] = defaultdict(set)
    for u, v in pure_edges:
        adj[u].add(v)
        adj[v].add(u)

    # Group pure geoms into exact twin classes:
    # 1) Closed-neighborhood cliques (same adj[u] | {u}, >= 2 members) collapse all internal pairs into 1 bit.
    # 2) Open-neighborhood independent sets (same adj[u]) collapse bipartite blocks (e.g. links x props) into 2 bits.
    assigned_cliques: list[tuple[list[str], set[str]]] = []
    remaining_geoms = set(pure_geoms)
    closed_buckets: dict[frozenset[str], list[str]] = defaultdict(list)
    for g in pure_geoms:
        closed_buckets[frozenset(adj[g] | {g})].append(g)
    for members in sorted(closed_buckets.values(), key=lambda grp: (-len(grp), grp[0])):
        if len(members) >= 2:
            mset = set(members)
            ext = set(adj[members[0]]) - mset
            assigned_cliques.append((sorted(members), ext))
            remaining_geoms -= mset

    open_buckets: dict[frozenset[str], list[str]] = defaultdict(list)
    for g in sorted(remaining_geoms):
        open_buckets[frozenset(adj[g])].append(g)
    assigned_indep = [(sorted(members), set(partners)) for partners, members in open_buckets.items()]

    # Order classes by number of unique edges they can cover so scarce bits go to the largest reductions first.
    classes: list[dict[str, Any]] = []
    for members, ext in assigned_cliques:
        n_internal = len(members) * (len(members) - 1) // 2
        n_ext = len(members) * len(ext)
        classes.append({"kind": "clique", "geoms": members, "partners": ext, "score": n_internal + n_ext})
    for members, partners in assigned_indep:
        classes.append({"kind": "group", "geoms": members, "partners": partners, "score": len(members) * len(partners)})
    classes.sort(key=lambda c: (-c["score"], c["geoms"][0]))

    geom_masks: dict[str, dict[str, int]] = {g: {"contype": 0, "conaffinity": 0} for g in pure_geoms}
    recommended_groups: list[dict[str, Any]] = []
    covered_edges: set[tuple[str, str]] = set()
    bit_cursor = 0

    for idx, cls in enumerate(classes):
        members = cls["geoms"]
        partners = cls["partners"]
        if bit_cursor >= len(available_bits):
            break
        # Check if all edges incident to this class are already covered by previously assigned bits.
        needed = False
        if cls["kind"] == "clique":
            for i in range(len(members)):
                for j in range(i + 1, len(members)):
                    e = (members[i], members[j]) if members[i] <= members[j] else (members[j], members[i])
                    if e not in covered_edges:
                        needed = True
                        break
                if needed:
                    break
        if not needed:
            for u in members:
                for v in partners:
                    e = (u, v) if u <= v else (v, u)
                    if e not in covered_edges:
                        needed = True
                        break
                if needed:
                    break
        if not needed:
            continue

        bit = available_bits[bit_cursor]
        bit_cursor += 1
        mask = 1 << bit
        for u in members:
            geom_masks[u]["contype"] |= mask
            if cls["kind"] == "clique":
                geom_masks[u]["conaffinity"] |= mask
        for v in partners:
            geom_masks[v]["conaffinity"] |= mask

        if cls["kind"] == "clique":
            for i in range(len(members)):
                for j in range(i + 1, len(members)):
                    e = (members[i], members[j]) if members[i] <= members[j] else (members[j], members[i])
                    covered_edges.add(e)
        for u in members:
            for v in partners:
                e = (u, v) if u <= v else (v, u)
                covered_edges.add(e)

        recommended_groups.append({
            "group_id": f"mjx_grp_{len(recommended_groups)}",
            "kind": cls["kind"],
            "bit": bit,
            "bitmask": mask,
            "geoms": members,
            "partner_count": len(partners),
            "class_index": idx,
        })

    # Verify soundness across all pure geoms and against non-table active geoms.
    false_positive_pairs = 0
    for i in range(len(pure_geoms)):
        u = pure_geoms[i]
        mu = geom_masks[u]
        for j in range(i + 1, len(pure_geoms)):
            v = pure_geoms[j]
            mv = geom_masks[v]
            edge = (u, v)
            if _pair_matches_bitmask(mu["contype"], mu["conaffinity"], mv["contype"], mv["conaffinity"]):
                if edge not in pure_edges:
                    false_positive_pairs += 1
    for u in pure_geoms:
        mu = geom_masks[u]
        for gname, ginfo in geoms.items():
            if gname in pure_geom_set:
                continue
            if _pair_matches_bitmask(mu["contype"], mu["conaffinity"], int(ginfo["contype"]), int(ginfo["conaffinity"])):
                false_positive_pairs += 1

    uncovered_pure_pairs = [[u, v] for u, v in sorted(pure_edges - covered_edges)]
    pruned_unique_count = len(covered_edges)
    prunable_pair_count = pruned_unique_count + len(duplicate_pairs)
    retained_pair_count = (
        len(override_pairs) + len(blocked_by_exclude) + len(uncovered_pure_pairs) + len(self_pairs)
    )
    explicit_count = len(explicit_pairs)
    reduction_pct = round(100.0 * prunable_pair_count / explicit_count, 2) if explicit_count else 0.0

    default_geom_collision_warnings: list[str] = [
        g for g in pure_geoms
        if g in geoms and (int(geoms[g]["contype"]) != 0 or int(geoms[g]["conaffinity"]) != 0)
    ]

    mask_buckets: dict[tuple[int, int], list[str]] = defaultdict(list)
    for gname in sorted(geom_masks):
        m = geom_masks[gname]
        mask_buckets[(m["contype"], m["conaffinity"])].append(gname)

    snippet_lines = [
        f'<!-- Assign {len(recommended_groups)} collision group bit(s); keep {retained_pair_count} explicit pair(s) -->'
    ] if mask_buckets else []
    for b_idx, ((ct, ca), members) in enumerate(sorted(mask_buckets.items())):
        sample = ", ".join(members[:6]) + ("..." if len(members) > 6 else "")
        snippet_lines.append(f'<default class="mjx_mask_{b_idx}">  <!-- {len(members)} geom(s): {sample} -->')
        snippet_lines.append(f'  <geom contype="{ct}" conaffinity="{ca}"/>')
        snippet_lines.append("</default>")

    return {
        "explicit_pair_count": explicit_count,
        "max_explicit_pairs": max_explicit_pairs,
        "exceeds_threshold": explicit_count > max_explicit_pairs,
        "unique_pair_count": len(seen_undirected),
        "duplicate_pairs": duplicate_pairs,
        "self_pairs": self_pairs,
        "override_pairs": override_pairs,
        "excluded_or_adjacent_pairs": blocked_by_exclude,
        "uncovered_pure_pairs": uncovered_pure_pairs,
        "prunable_pair_count": prunable_pair_count,
        "retained_pair_count": retained_pair_count,
        "estimated_reduction_pct": reduction_pct,
        "bits_used": len(recommended_groups),
        "bits_available": len(available_bits),
        "reserved_background_mask": reserved_bits,
        "false_positive_pairs": false_positive_pairs,
        "recommended_groups": recommended_groups,
        "geom_masks": geom_masks,
        "default_mask_geoms_note": (
            f"{len(default_geom_collision_warnings)} paired geom(s) already carry non-zero contype/conaffinity; "
            "confirm they do not rely on unenumerated background collisions before replacing their masks"
            if default_geom_collision_warnings else ""
        ),
        "recommended_xml_snippet": "\n".join(snippet_lines),
    }


def _audit_collision_hulls(
    root: ET.Element,
    defaults: Mapping[str, Mapping[str, Mapping[str, str]]],
    geoms: Mapping[str, Mapping[str, Any]],
    pair_geoms: set[str],
    *,
    base_dir: Path | None,
    mesh_vertices: Mapping[str, int] | None,
    max_hull_vertices: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    compiler = root.find("compiler")
    meshdir = (compiler.attrib.get("meshdir") or "").strip() if compiler is not None else ""
    compiler_maxhull = _parse_int_strict(compiler.attrib.get("maxhullvert")) if compiler is not None else None

    collision_meshes: set[str] = set()
    for gname, ginfo in geoms.items():
        if ginfo["mesh"]:
            active = (int(ginfo["contype"]) != 0 or int(ginfo["conaffinity"]) != 0) or gname in pair_geoms
            if active:
                collision_meshes.add(ginfo["mesh"])

    hulls: list[dict[str, Any]] = []
    oversized: list[dict[str, Any]] = []
    uninspected: list[dict[str, Any]] = []

    for asset in root.findall("asset"):
        for idx, mesh in enumerate(asset.findall("mesh")):
            eff = _effective_attrs("mesh", mesh, defaults, "")
            mesh_file = (eff.get("file") or "").strip() or None
            inline_vertex = (eff.get("vertex") or "").strip() or None
            mname = (mesh.attrib.get("name") or "").strip() or (Path(mesh_file).stem if mesh_file else f"__mesh_{idx}")
            active = mname in collision_meshes
            raw_cap = _parse_int_strict(eff.get("maxhullvert"))
            hull_cap = raw_cap if raw_cap is not None else compiler_maxhull
            cap_enforced = hull_cap is not None and 0 < hull_cap <= max_hull_vertices

            uniq_v, raw_v, source = _read_mesh_vertex_count(
                mname, mesh_file, inline_vertex, base_dir, meshdir, mesh_vertices
            )
            entry = {
                "name": mname,
                "file": mesh_file,
                "collision_active": active,
                "vertex_count": uniq_v,
                "raw_vertex_count": raw_v,
                "maxhullvert": hull_cap,
                "measurement": source,
                "exceeds_limit": bool(active and uniq_v is not None and uniq_v > max_hull_vertices and not cap_enforced),
            }
            hulls.append(entry)
            if active and uniq_v is None:
                uninspected.append({"name": mname, "file": mesh_file, "reason": source})
            elif entry["exceeds_limit"]:
                oversized.append(entry)
    return hulls, oversized, uninspected


def audit_mjcf_element(
    root: ET.Element,
    *,
    base_dir: str | Path | None = None,
    mesh_vertices: Mapping[str, int] | None = None,
    max_explicit_pairs: int = DEFAULT_MAX_EXPLICIT_PAIRS,
    max_hull_vertices: int = DEFAULT_MAX_HULL_VERTICES,
) -> dict[str, Any]:
    """Audit a parsed MJCF XML root element for MJX / ``mujoco_warp`` incompatibilities."""
    defaults = _parse_defaults(root)
    geoms, body_parent = _collect_bodies_and_geoms(root, defaults)
    options = _collect_options(root)
    issues: list[dict[str, Any]] = []

    # 1. multiccd flag
    multiccd_bad = False
    for flag in options["multiccd_flags"]:
        if flag["value"] == "enable":
            multiccd_bad = True
            issues.append({
                "code": "MJX_MULTICCD_ENABLED",
                "severity": "error",
                "check": "multiccd",
                "message": "multiccd is enabled, which MJX / mujoco_warp does not support cleanly on GPU",
                "location": flag["location"],
                "value": "enable",
                "remediation": 'Set <flag multiccd="disable"/> or remove multiccd="enable" from <option>.',
            })

    # 2. condim="6" with cone="elliptic"
    condim6_bad = False
    pair_geoms_all: set[str] = set()
    pair_entries: list[tuple[int, int, dict[str, str]]] = []
    for c_idx, contact in enumerate(root.findall("contact")):
        for p_idx, pair in enumerate(contact.findall("pair")):
            eff = _effective_attrs("pair", pair, defaults, "")
            g1 = (eff.get("geom1") or "").strip()
            g2 = (eff.get("geom2") or "").strip()
            if g1:
                pair_geoms_all.add(g1)
            if g2:
                pair_geoms_all.add(g2)
            pair_entries.append((c_idx, p_idx, eff))

    if options["cone"] == "elliptic":
        for c_idx, p_idx, eff in pair_entries:
            if _parse_int(eff.get("condim"), 3) == 6:
                g1 = (eff.get("geom1") or "").strip()
                g2 = (eff.get("geom2") or "").strip()
                condim6_bad = True
                issues.append({
                    "code": "MJX_CONDIM6_ELLIPTIC",
                    "severity": "error",
                    "check": "condim6_elliptic",
                    "message": f'Contact pair ({g1}, {g2}) uses condim="6" with cone="elliptic"',
                    "location": f"contact[{c_idx}]/pair[{p_idx}]",
                    "value": {"cone": "elliptic", "condim": 6, "geom1": g1, "geom2": g2},
                    "remediation": 'Switch <option cone="pyramidal"/> or set condim="3" or "4" on the pair.',
                })
        for gname, ginfo in geoms.items():
            active = (int(ginfo["contype"]) != 0 or int(ginfo["conaffinity"]) != 0) or gname in pair_geoms_all
            if active and ginfo["condim"] == 6:
                condim6_bad = True
                source = "explicit" if ginfo["has_explicit_condim"] else "inherited default"
                issues.append({
                    "code": "MJX_CONDIM6_ELLIPTIC",
                    "severity": "error",
                    "check": "condim6_elliptic",
                    "message": f'Geom "{gname}" uses condim="6" ({source}) with cone="elliptic"',
                    "location": f'body[{ginfo["body"]}]/geom[{gname}]',
                    "value": {"cone": "elliptic", "condim": 6, "geom": gname, "source": source},
                    "remediation": 'Switch <option cone="pyramidal"/> or lower condim to 3 or 4 on the geom or its default class.',
                })
        if not geoms and not pair_entries:
            for cls_name, tags in defaults.items():
                for tag in ("geom", "pair"):
                    if _parse_int(tags.get(tag, {}).get("condim"), 3) == 6:
                        condim6_bad = True
                        cls_label = f'class="{cls_name}"' if cls_name else "root"
                        issues.append({
                            "code": "MJX_CONDIM6_ELLIPTIC",
                            "severity": "error",
                            "check": "condim6_elliptic",
                            "message": f'Default <{tag}> ({cls_label}) sets condim="6" while <option cone="elliptic"/> is active',
                            "location": f"default[{cls_name or 'root'}]/{tag}",
                            "value": {"cone": "elliptic", "condim": 6},
                            "remediation": 'Switch <option cone="pyramidal"/> or lower condim to 3 or 4.',
                        })
        for tag in ("flexcomp", "flex"):
            for f_idx, flex in enumerate(root.findall(f".//{tag}")):
                contact_el = flex.find("contact")
                if contact_el is not None and _parse_int(contact_el.attrib.get("condim"), 3) == 6:
                    condim6_bad = True
                    fname = (flex.attrib.get("name") or f"{tag}[{f_idx}]").strip()
                    issues.append({
                        "code": "MJX_CONDIM6_ELLIPTIC",
                        "severity": "error",
                        "check": "condim6_elliptic",
                        "message": f'{tag} "{fname}" contact uses condim="6" with cone="elliptic"',
                        "location": f"{tag}[{fname}]/contact",
                        "value": {"cone": "elliptic", "condim": 6},
                        "remediation": 'Switch <option cone="pyramidal"/> or set flex contact condim to 3 or 4.',
                    })

    # 3. noslip_iterations > 0
    noslip_bad = False
    if options["noslip_iterations"] > 0:
        noslip_bad = True
        issues.append({
            "code": "MJX_NOSLIP_ITERATIONS",
            "severity": "error",
            "check": "noslip_iterations",
            "message": f'noslip_iterations={options["noslip_iterations"]} is unsupported in MJX / mujoco_warp',
            "location": "option",
            "value": options["noslip_iterations"],
            "remediation": 'Set noslip_iterations="0" on <option>.',
        })

    # 4. Large explicit <contact><pair> table + contype/conaffinity pruning recommender
    pair_pruning = recommend_pair_pruning(
        root, defaults=defaults, geoms=geoms, body_parent=body_parent, max_explicit_pairs=max_explicit_pairs
    )
    pair_table_bad = pair_pruning["exceeds_threshold"]
    if pair_table_bad:
        issues.append({
            "code": "MJX_LARGE_CONTACT_PAIR_TABLE",
            "severity": "error",
            "check": "contact_pair_table",
            "message": (
                f'Explicit <contact><pair> table has {pair_pruning["explicit_pair_count"]} entries '
                f'(threshold {max_explicit_pairs}); {pair_pruning["prunable_pair_count"]} can be replaced '
                f'by {pair_pruning["bits_used"]} contype/conaffinity group bit(s)'
            ),
            "location": "contact",
            "value": {
                "explicit_pair_count": pair_pruning["explicit_pair_count"],
                "max_explicit_pairs": max_explicit_pairs,
                "prunable_pair_count": pair_pruning["prunable_pair_count"],
                "retained_pair_count": pair_pruning["retained_pair_count"],
            },
            "remediation": (
                "Replace pure-enable explicit <pair> rows with the recommended contype/conaffinity bitmasks "
                "in pair_pruning.recommended_groups and keep only override/excluded pairs."
            ),
        })

    # 5. Collision hulls exceeding max_hull_vertices (default 200)
    base_path = Path(base_dir) if base_dir is not None else None
    hulls, oversized_hulls, uninspected_meshes = _audit_collision_hulls(
        root, defaults, geoms, pair_geoms_all,
        base_dir=base_path, mesh_vertices=mesh_vertices, max_hull_vertices=max_hull_vertices,
    )
    hulls_bad = bool(oversized_hulls)
    for hull in oversized_hulls:
        issues.append({
            "code": "MJX_HULL_TOO_LARGE",
            "severity": "error",
            "check": "collision_hulls",
            "message": (
                f'Collision mesh "{hull["name"]}" has {hull["vertex_count"]} vertices '
                f'(exceeds MJX limit of {max_hull_vertices})'
            ),
            "location": f'asset/mesh[{hull["name"]}]',
            "value": {
                "mesh": hull["name"],
                "vertex_count": hull["vertex_count"],
                "raw_vertex_count": hull["raw_vertex_count"],
                "limit": max_hull_vertices,
                "measurement": hull["measurement"],
            },
            "remediation": (
                f'Set maxhullvert="{min(64, max_hull_vertices)}" (<= {max_hull_vertices}) on <mesh>, '
                "decimate the collision mesh, or replace it with primitive boxes/capsules."
            ),
        })

    checks = {
        "multiccd": "fail" if multiccd_bad else "pass",
        "condim6_elliptic": "fail" if condim6_bad else "pass",
        "noslip_iterations": "fail" if noslip_bad else "pass",
        "contact_pair_table": "fail" if pair_table_bad else "pass",
        "collision_hulls": "fail" if hulls_bad else "pass",
    }
    errors = sum(1 for item in issues if item["severity"] == "error")
    warnings = sum(1 for item in issues if item["severity"] == "warning")
    compatible = errors == 0
    return {
        "schema": SCHEMA,
        "compatible": compatible,
        "status": "compatible" if compatible else "incompatible",
        "options": {
            "cone": options["cone"],
            "noslip_iterations": options["noslip_iterations"],
            "noslip_tolerance": options["noslip_tolerance"],
            "multiccd": "enable" if multiccd_bad else (
                options["multiccd_flags"][-1]["value"] if options["multiccd_flags"] else "disable"
            ),
        },
        "summary": {
            "error_count": errors,
            "warning_count": warnings,
            "explicit_pair_count": pair_pruning["explicit_pair_count"],
            "collision_mesh_count": sum(1 for h in hulls if h["collision_active"]),
            "oversized_hull_count": len(oversized_hulls),
            "checks": checks,
        },
        "issues": issues,
        "pair_pruning": pair_pruning,
        "collision_hulls": hulls,
        "uninspected_meshes": uninspected_meshes,
    }


def audit_mjcf_xml(
    xml_text: str,
    *,
    base_dir: str | Path | None = None,
    mesh_vertices: Mapping[str, int] | None = None,
    max_explicit_pairs: int = DEFAULT_MAX_EXPLICIT_PAIRS,
    max_hull_vertices: int = DEFAULT_MAX_HULL_VERTICES,
) -> dict[str, Any]:
    """Parse an MJCF XML string and audit it for MJX / ``mujoco_warp`` compatibility."""
    root = ET.fromstring(xml_text)
    return audit_mjcf_element(
        root,
        base_dir=base_dir,
        mesh_vertices=mesh_vertices,
        max_explicit_pairs=max_explicit_pairs,
        max_hull_vertices=max_hull_vertices,
    )


def audit_mjcf_file(
    path: str | Path,
    *,
    mesh_vertices: Mapping[str, int] | None = None,
    max_explicit_pairs: int = DEFAULT_MAX_EXPLICIT_PAIRS,
    max_hull_vertices: int = DEFAULT_MAX_HULL_VERTICES,
) -> dict[str, Any]:
    """Read an MJCF XML file and audit it using its directory to inspect referenced collision meshes."""
    model_path = Path(path)
    return audit_mjcf_xml(
        model_path.read_text(encoding="utf-8"),
        base_dir=model_path.parent,
        mesh_vertices=mesh_vertices,
        max_explicit_pairs=max_explicit_pairs,
        max_hull_vertices=max_hull_vertices,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit an MJCF XML file for MJX / mujoco_warp compatibility.")
    parser.add_argument("model", help="Path to the MJCF XML model file.")
    parser.add_argument("--max-explicit-pairs", type=int, default=DEFAULT_MAX_EXPLICIT_PAIRS)
    parser.add_argument("--max-hull-vertices", type=int, default=DEFAULT_MAX_HULL_VERTICES)
    args = parser.parse_args(argv)
    try:
        report = audit_mjcf_file(
            args.model,
            max_explicit_pairs=args.max_explicit_pairs,
            max_hull_vertices=args.max_hull_vertices,
        )
    except (OSError, ET.ParseError) as exc:
        print(json.dumps({"schema": SCHEMA, "compatible": False, "status": "incompatible", "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["compatible"] else 1


if __name__ == "__main__":
    sys.exit(main())
