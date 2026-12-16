"""``blender.render``'s molecule check (``params.molecules``): a structure file read on its own, against the atoms and
bonds Molecular Nodes put in the scene. NumPy only, no ``bpy`` and no biotite, so it judges the import rather than
repeating it.

``read_structure`` reads a ``.pdb`` or an mmCIF (``.cif``, ``.mmcif``) the way Molecular Nodes 520.3.0 builds its mesh
(biotite underneath): the first model only, author chain, residue and atom names, and for each residue the atoms with
no alternate location plus those of the first alternate location the residue names. Hydrogens and waters stay.

``check`` compares that with what ``worker/blender_molecules.py`` read back from the object's mesh (one vertex an atom,
one edge a bond, ``atomic_number`` per vertex, positions at Molecular Nodes' world scale of 0.1 Blender units an
Angstrom) and returns one entry of ``render.molecules.v1``::

    {"file", "sha256", "format", "object", "atoms": {"file", "scene"}, "bonds": {"scene", "declared",
     "declared_missing", "backbone", "backbone_missing", "too_long", "over_valence"}, "max_position_error_a",
     "missing_declared": [[a, b]...], "checks": {id: {"ok", "severity", "detail"}}, "ok"}

Blockers (a failed one stops the call before it renders: ``MOLECULE_MISMATCH``):

- ``atoms``: the scene holds exactly the file's atoms, in its order, each with the file's element and position
  (within 0.001 Angstrom).
- ``declared_bonds``: every covalent bond the file states between atoms it loads is an edge: ``CONECT`` records of a
  ``.pdb``; ``struct_conn`` rows of type ``covale`` or ``disulf`` of an mmCIF. Metal links (``metalc``) and hydrogen
  bonds are not covalent bonds and are not asked for. Molecular Nodes 520.3.0 reads an mmCIF's bonds from residue
  templates only, so it leaves out its disulfides and other ``struct_conn`` links (measured on 1CRN, 1EJG, 1KAL);
  ``blender_molecules.py`` adds the ones this check names (``missing_declared``) to the mesh and checks again.
- ``backbone``: every amino acid's N-CA, CA-C and C-O and every peptide bond C-N to the next residue of its chain
  within 1.75 Angstrom; every nucleotide's O3'-P link to the next within 1.8 Angstrom.
- ``valence``: no atom of a main-group element in more bonds than that element takes (H 1, C 4, N 4, O 3, S 6 ...).

Warning (named, never stops the call):

- ``bond_lengths``: an edge longer than its two atoms' covalent radii (Alvarez 2008) plus 0.45 Angstrom. The bond is
  the residue's own (4HHB's 1984 model stretches 107 lysine and heme bonds to 2.5 Angstrom): the file's geometry is
  odd, not the import. ``chem.measure`` grades a structure's geometry.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

SCHEMA = "render.molecules.v1"
#: Molecular Nodes' world scale: one Blender unit is a nanometre, 10 Angstrom.
WORLD_SCALE = 0.1
POSITION_TOLERANCE_A = 1e-3
BOND_SLACK_A = 0.45
PEPTIDE_MAX_A = 1.75
PHOSPHODIESTER_MAX_A = 1.8
SUFFIXES = (".pdb", ".cif", ".mmcif")

#: Covalent radii in Angstrom (Alvarez, Dalton Trans. 2008), for the elements a structure file usually holds.
COVALENT_RADII = {
    "H": 0.31, "B": 0.84, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57, "NA": 1.66, "MG": 1.41, "AL": 1.21,
    "SI": 1.11, "P": 1.07, "S": 1.05, "CL": 1.02, "K": 2.03, "CA": 1.76, "MN": 1.39, "FE": 1.32, "CO": 1.26,
    "NI": 1.24, "CU": 1.32, "ZN": 1.22, "SE": 1.20, "BR": 1.20, "I": 1.39, "PT": 1.36, "AU": 1.36, "HG": 1.32,
    "CD": 1.44, "MO": 1.54, "W": 1.62, "V": 1.53, "CR": 1.39, "LI": 1.28, "BE": 0.96, "AS": 1.19, "SR": 1.95,
    "BA": 2.15, "RB": 2.20, "CS": 2.44, "AG": 1.45, "PB": 1.46, "SN": 1.39, "GA": 1.22, "GE": 1.20, "TE": 1.38,
    "XE": 1.40, "U": 1.96, "D": 0.31,
}
#: The most bonds a main-group atom takes; metals and the rest are not judged.
MAX_BONDS = {"H": 1, "D": 1, "B": 4, "C": 4, "N": 4, "O": 3, "F": 1, "SI": 4, "P": 6, "S": 6, "CL": 1, "SE": 6,
             "BR": 1, "I": 1}
ELEMENTS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb "
            "Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf "
            "Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U").upper().split()
ATOMIC_NUMBER = {symbol: k + 1 for k, symbol in enumerate(ELEMENTS)} | {"D": 1}
AMINO_ACIDS = frozenset(
    "ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL SEC PYL MSE ASX GLX UNK".split())
NUCLEOTIDES = frozenset("A C G U I T DA DC DG DT DU DI".split())


class StructureError(ValueError):
    """A structure file this check cannot read (named in the refusal)."""


@dataclass
class Structure:
    """The atoms a structure file loads, in file order, and the covalent bonds it declares between them."""
    elements: list[str] = field(default_factory=list)
    positions: list[tuple[float, float, float]] = field(default_factory=list)
    residues: list[tuple[str, str, str, str]] = field(default_factory=list)   # chain, res_id, ins_code, res_name
    names: list[str] = field(default_factory=list)
    declared: set[tuple[int, int]] = field(default_factory=set)


def _element(symbol: str, atom_name: str) -> str:
    symbol = symbol.strip().upper()
    if symbol:
        return symbol
    return atom_name.strip().upper().lstrip("0123456789")[:1]


def _keep(altlocs: list[str], residues: list[tuple[str, str, str, str]]) -> list[bool]:
    """Atoms with no alternate location, and those of the first alternate location their residue names. A residue is
    its chain, number and insertion code, whatever its name: where a residue is modelled as two amino acids (1EJG's
    22 is PRO in A and SER in B and C), only the first one stays, as biotite's ``filter_first_altloc`` does."""
    first: dict[tuple[str, str, str], str] = {}
    for alt, res in zip(altlocs, residues):
        if alt not in ("", ".", "?", " ") and res[:3] not in first:
            first[res[:3]] = alt
    return [alt in ("", ".", "?", " ") or first.get(res[:3]) == alt for alt, res in zip(altlocs, residues)]


def read_pdb(text: str) -> Structure:
    """The first model's ATOM and HETATM records and the CONECT pairs among them."""
    rows: list[tuple[str, str, tuple[float, float, float], tuple[str, str, str, str], str, str]] = []
    conect: list[tuple[str, str]] = []
    in_model, done = False, False
    for line in text.splitlines():
        record = line[:6]
        if record.startswith("MODEL"):
            if in_model or rows:
                done = True
            in_model = True
        elif record.startswith("ENDMDL"):
            done = done or bool(rows)
        elif record in ("ATOM  ", "HETATM") and not done:
            try:
                xyz = (float(line[30:38]), float(line[38:46]), float(line[46:54]))
            except ValueError as error:
                raise StructureError(f"an atom record has no coordinates: {line.rstrip()!r}") from error
            name = line[12:16].strip()
            rows.append((line[6:11].strip(), _element(line[76:78] if len(line) >= 78 else "", line[12:16]), xyz,
                         (line[21:22].strip(), line[22:26].strip(), line[26:27].strip(), line[17:20].strip()),
                         name, line[16:17].strip()))
        elif record.startswith("CONECT"):
            fields = [line[k:k + 5].strip() for k in range(6, min(len(line.rstrip()), 31), 5)]
            fields = [f for f in fields if f]
            conect.extend((fields[0], other) for other in fields[1:])
    keep = _keep([r[5] for r in rows], [r[3] for r in rows])
    s, index = Structure(), {}
    for row, kept in zip(rows, keep):
        if kept:
            index.setdefault(row[0], len(s.elements))
            s.elements.append(row[1]); s.positions.append(row[2]); s.residues.append(row[3]); s.names.append(row[4])
    for a, b in conect:
        if a in index and b in index and index[a] != index[b]:
            s.declared.add(tuple(sorted((index[a], index[b]))))
    return s


_TOKEN = re.compile(r"'(?:[^']|'(?=\S))*'|\"(?:[^\"]|\"(?=\S))*\"|\S+")


def _cif_loops(text: str) -> dict[str, list[dict[str, str]]]:
    """Every category of an mmCIF's first data block as rows of {item: value}, from loops and key-value pairs."""
    tables: dict[str, list[dict[str, str]]] = {}
    lines, k = text.splitlines(), 0
    blocks = 0

    def value(token: str) -> str:
        return token[1:-1] if len(token) > 1 and token[0] == token[-1] and token[0] in "'\"" else token

    while k < len(lines):
        line = lines[k].strip()
        if line.startswith("data_"):
            blocks += 1
            if blocks > 1:
                break
            k += 1
        elif line == "loop_":
            k += 1
            tags: list[str] = []
            while k < len(lines) and lines[k].strip().startswith("_"):
                tags.append(lines[k].strip()); k += 1
            tokens: list[str] = []
            while k < len(lines):
                raw = lines[k]
                stripped = raw.strip()
                if stripped.startswith(("_", "loop_", "data_", "#")) and not raw.startswith(";"):
                    break
                if raw.startswith(";"):
                    text_lines = [raw[1:]]
                    k += 1
                    while k < len(lines) and not lines[k].startswith(";"):
                        text_lines.append(lines[k]); k += 1
                    tokens.append("\n".join(text_lines).strip())
                else:
                    tokens.extend(value(t) for t in _TOKEN.findall(raw))
                k += 1
            if tags:
                category = tags[0].split(".")[0]
                items = [t.split(".", 1)[1] for t in tags]
                tables[category] = [dict(zip(items, tokens[j:j + len(items)]))
                                    for j in range(0, len(tokens) - len(items) + 1, len(items))]
        elif line.startswith("_") and "." in line:
            parts = _TOKEN.findall(line)
            tag = parts[0]
            if len(parts) > 1:
                v = value(parts[1])
            elif k + 1 < len(lines) and lines[k + 1].startswith(";"):
                text_lines, k = [], k + 2
                while k < len(lines) and not lines[k].startswith(";"):
                    text_lines.append(lines[k]); k += 1
                v = "\n".join(text_lines).strip()
            else:
                k += 1
                v = value(_TOKEN.findall(lines[k])[0]) if k < len(lines) and lines[k].strip() else ""
            category, item = tag.split(".", 1)
            rows = tables.setdefault(category, [{}])
            rows[0][item] = v
            k += 1
        else:
            k += 1
    return tables


def read_cif(text: str) -> Structure:
    """The first model of ``_atom_site`` (author fields) and its ``struct_conn`` covalent and disulfide bonds."""
    tables = _cif_loops(text)
    sites = tables.get("_atom_site") or []
    if not sites:
        raise StructureError("the mmCIF has no _atom_site rows")
    models = [r.get("pdbx_PDB_model_num", "1") for r in sites]
    first_model = models[0]
    rows = [r for r, m in zip(sites, models) if m == first_model]

    def res_of(r: dict[str, str]) -> tuple[str, str, str, str]:
        ins = r.get("pdbx_PDB_ins_code", "?")
        return (r.get("auth_asym_id", r.get("label_asym_id", "")), r.get("auth_seq_id", r.get("label_seq_id", "")),
                "" if ins in ("?", ".") else ins, r.get("auth_comp_id", r.get("label_comp_id", "")))

    residues = [res_of(r) for r in rows]
    keep = _keep([r.get("label_alt_id", ".") for r in rows], residues)
    s = Structure()
    lookup: dict[tuple[str, str, str, str], int] = {}
    for r, res, kept in zip(rows, residues, keep):
        if not kept:
            continue
        name = r.get("auth_atom_id", r.get("label_atom_id", ""))
        try:
            xyz = (float(r["Cartn_x"]), float(r["Cartn_y"]), float(r["Cartn_z"]))
        except (KeyError, ValueError) as error:
            raise StructureError("an _atom_site row has no Cartn_x, Cartn_y and Cartn_z") from error
        lookup.setdefault((res[0], res[1], res[2], name), len(s.elements))
        s.elements.append(_element(r.get("type_symbol", ""), name)); s.positions.append(xyz)
        s.residues.append(res); s.names.append(name)
    for c in tables.get("_struct_conn") or []:
        if c.get("conn_type_id", "").lower() not in ("covale", "disulf"):
            continue
        ends = []
        for n in ("1", "2"):
            ins = c.get(f"pdbx_ptnr{n}_PDB_ins_code", "?")
            ends.append(lookup.get((c.get(f"ptnr{n}_auth_asym_id", ""), c.get(f"ptnr{n}_auth_seq_id", ""),
                                    "" if ins in ("?", ".") else ins, c.get(f"ptnr{n}_label_atom_id", ""))))
        if None not in ends and ends[0] != ends[1]:
            s.declared.add(tuple(sorted(ends)))
    return s


def read_structure(path: Path) -> Structure:
    """A ``.pdb`` or an mmCIF by its suffix (a ``.cif`` holding no ``_atom_site`` is refused by name)."""
    suffix = path.suffix.lower()
    text = path.read_text(errors="replace")
    if suffix == ".pdb":
        return read_pdb(text)
    if suffix in (".cif", ".mmcif"):
        return read_cif(text)
    raise StructureError(f"{path.name} is not a structure file: molecules names .pdb, .cif or .mmcif inputs")


def _backbone(s: Structure, pos: np.ndarray) -> set[tuple[int, int]]:
    """The bonds every polymer must show: amino acids' N-CA, CA-C, C-O and C-N to the next residue of the chain,
    nucleotides' O3'-P to the next, each only where both atoms are loaded and, between residues, close enough."""
    by_res: dict[tuple[str, str, str, str], dict[str, int]] = {}
    order: list[tuple[str, str, str, str]] = []
    for k, (res, name) in enumerate(zip(s.residues, s.names)):
        if res not in by_res:
            by_res[res] = {}
            order.append(res)
        by_res[res].setdefault(name, k)
    want: set[tuple[int, int]] = set()
    for i, res in enumerate(order):
        atoms = by_res[res]
        nxt = by_res[order[i + 1]] if i + 1 < len(order) and order[i + 1][0] == res[0] else None
        if res[3] in AMINO_ACIDS:
            for a, b in (("N", "CA"), ("CA", "C"), ("C", "O")):
                if a in atoms and b in atoms:
                    want.add(tuple(sorted((atoms[a], atoms[b]))))
            if nxt is not None and order[i + 1][3] in AMINO_ACIDS and "C" in atoms and "N" in nxt:
                if float(np.linalg.norm(pos[atoms["C"]] - pos[nxt["N"]])) <= PEPTIDE_MAX_A:
                    want.add(tuple(sorted((atoms["C"], nxt["N"]))))
        elif res[3] in NUCLEOTIDES and nxt is not None and "O3'" in atoms and "P" in nxt:
            if float(np.linalg.norm(pos[atoms["O3'"]] - pos[nxt["P"]])) <= PHOSPHODIESTER_MAX_A:
                want.add(tuple(sorted((atoms["O3'"], nxt["P"]))))
    return want


def _check(ok: bool, detail: str, severity: str = "blocker") -> dict[str, Any]:
    return {"ok": bool(ok), "severity": severity, "detail": detail}


def check(path: Path, scene: dict[str, Any]) -> dict[str, Any]:
    """``scene`` is what Blender read back: ``object``, ``positions`` ([n, 3], Blender units), ``atomic_numbers``
    ([n]) and ``edges`` ([m, 2] vertex pairs). Returns the file's ``render.molecules.v1`` entry."""
    data = path.read_bytes()
    s = read_structure(path)
    pos = np.asarray(s.positions, dtype=np.float64).reshape(-1, 3)
    got = np.asarray(scene["positions"], dtype=np.float64).reshape(-1, 3) / WORLD_SCALE
    numbers = np.asarray(scene["atomic_numbers"], dtype=np.int64).reshape(-1)
    edges = np.asarray(scene["edges"], dtype=np.int64).reshape(-1, 2)
    checks: dict[str, dict[str, Any]] = {}
    n_file, n_scene = len(s.elements), len(got)
    error = None
    if n_file == n_scene and n_file:
        want_numbers = np.array([ATOMIC_NUMBER.get(e, 0) for e in s.elements])
        error = float(np.abs(got - pos).max())
        wrong = int((want_numbers != numbers).sum()) if len(numbers) == n_file else n_file
        checks["atoms"] = _check(error <= POSITION_TOLERANCE_A and wrong == 0,
                                 f"{n_file} atoms; largest position difference {error:.5f} A; {wrong} elements differ")
    else:
        checks["atoms"] = _check(False, f"the file loads {n_file} atoms and the scene holds {n_scene}")
    bonds = {tuple(sorted(map(int, e))) for e in edges}
    summary: dict[str, Any] = {"scene": len(bonds), "declared": len(s.declared)}
    missing: list[tuple[int, int]] = []
    if checks["atoms"]["ok"]:
        missing = sorted(s.declared - bonds)
        backbone = _backbone(s, pos)
        missing_backbone = sorted(backbone - bonds)
        too_long, over = [], []
        degree = np.zeros(n_file, dtype=np.int64)
        for a, b in bonds:
            degree[a] += 1; degree[b] += 1
            limit = COVALENT_RADII.get(s.elements[a], 1.5) + COVALENT_RADII.get(s.elements[b], 1.5) + BOND_SLACK_A
            length = float(np.linalg.norm(pos[a] - pos[b]))
            if length > limit:
                too_long.append({"atoms": [a, b], "length_a": round(length, 3), "limit_a": round(limit, 3)})
        for k, d in enumerate(degree):
            cap = MAX_BONDS.get(s.elements[k])
            if cap is not None and d > cap:
                over.append({"atom": k, "element": s.elements[k], "bonds": int(d), "max": cap})
        summary.update(declared_missing=len(missing), backbone=len(backbone), backbone_missing=len(missing_backbone),
                       too_long=len(too_long), over_valence=len(over))
        checks["declared_bonds"] = _check(not missing, f"{len(s.declared)} declared, {len(missing)} missing"
                                          + (f": first {[list(p) for p in missing[:5]]}" if missing else ""))
        checks["backbone"] = _check(not missing_backbone, f"{len(backbone)} backbone bonds, {len(missing_backbone)} "
                                    "missing" + (f": first {[list(p) for p in missing_backbone[:5]]}"
                                                 if missing_backbone else ""))
        checks["bond_lengths"] = _check(not too_long, f"{len(too_long)} of {len(bonds)} bonds too long"
                                        + (f": first {too_long[:3]}" if too_long else ""), "warning")
        checks["valence"] = _check(not over, f"{len(over)} atoms over their valence" + (f": first {over[:3]}" if over else ""))
    return {"file": path.name, "sha256": hashlib.sha256(data).hexdigest(), "format": path.suffix.lower().lstrip("."),
            "object": scene.get("object"), "atoms": {"file": n_file, "scene": n_scene}, "bonds": summary,
            "max_position_error_a": None if error is None else round(error, 6),
            "missing_declared": [list(pair) for pair in missing],
            "checks": checks, "ok": all(c["ok"] for c in checks.values() if c["severity"] == "blocker")}


# -- trajectories: an extended XYZ file's frames, unwrapped across periodic boundaries, played as shape keys ---------

#: The files ``params.molecules`` may also name: a trajectory, one frame after another (``chem.run``'s ``traj.extxyz``).
TRAJECTORY_SUFFIXES = (".extxyz", ".xyz")
#: Frames a trajectory may carry into one render (one shape key each).
MAX_FRAMES = 2000
_KEY = re.compile(r'(\w+)=("[^"]*"|\S+)')


@dataclass
class Frame:
    elements: list[str]
    positions: np.ndarray  # [n, 3], Angstrom
    lattice: np.ndarray | None  # [3, 3], one cell vector a row
    pbc: tuple[bool, bool, bool]


def _columns(props: str) -> tuple[int, int, int]:
    """(species column, first position column, columns a line) from ``Properties=species:S:1:pos:R:3:...``."""
    parts = props.split(":")
    col, species, pos = 0, None, None
    for k in range(0, len(parts) - 2, 3):
        name, width = parts[k].lower(), int(parts[k + 2])
        if name in ("species", "element", "symbols"):
            species = col
        elif name in ("pos", "positions"):
            pos = col
        col += width
    if species is None or pos is None:
        raise ValueError("an extended XYZ frame's Properties names no species or no pos column")
    return species, pos, col


def read_extxyz(text: str) -> list[Frame]:
    """Every frame of a plain or extended XYZ file: elements, positions, the ``Lattice`` and ``pbc`` it states."""
    lines = text.splitlines()
    frames: list[Frame] = []
    k = 0
    while k < len(lines):
        if not lines[k].strip():
            k += 1
            continue
        n = int(lines[k].split()[0])
        head = dict((m.group(1).lower(), m.group(2).strip('"')) for m in _KEY.finditer(lines[k + 1] if k + 1 < len(lines) else ""))
        species, pos, _ = _columns(head.get("properties", "species:S:1:pos:R:3"))
        rows = [line.split() for line in lines[k + 2:k + 2 + n]]
        if len(rows) != n:
            raise ValueError(f"frame {len(frames)} declares {n} atoms and holds {len(rows)}")
        lattice = None
        if "lattice" in head:
            lattice = np.array([float(x) for x in head["lattice"].split()], dtype=np.float64).reshape(3, 3)
        flags = head.get("pbc", "T T T" if lattice is not None else "F F F").split()
        pbc = tuple(f.upper().startswith("T") for f in flags[:3]) if len(flags) >= 3 else (False, False, False)
        frames.append(Frame([_element(r[species], r[species]) for r in rows],
                            np.array([[float(x) for x in r[pos:pos + 3]] for r in rows], dtype=np.float64).reshape(n, 3),
                            lattice, pbc))  # type: ignore[arg-type]
        k += 2 + n
        if len(frames) > MAX_FRAMES:
            raise ValueError(f"a trajectory renders at most {MAX_FRAMES} frames")
    if not frames:
        raise ValueError("the trajectory holds no frame")
    return frames


def unwrap(frames: list[Frame]) -> tuple[np.ndarray, int]:
    """Positions [frames, n, 3] with each atom's step taken as its nearest periodic image (the minimum-image rule
    through each frame's own cell, on its periodic axes), so an atom crossing the box keeps moving instead of
    jumping across it. Also the number of steps that crossed a boundary."""
    n = len(frames[0].elements)
    if any(len(f.elements) != n or f.elements != frames[0].elements for f in frames):
        raise ValueError("every frame of a trajectory holds the same atoms in the same order")
    out = np.empty((len(frames), n, 3), dtype=np.float64)
    out[0] = frames[0].positions
    crossed = 0
    for t in range(1, len(frames)):
        step = frames[t].positions - frames[t - 1].positions
        cell, axes = frames[t].lattice, np.array(frames[t].pbc)
        if cell is not None and axes.any():
            frac = step @ np.linalg.inv(cell)
            shift = np.where(axes, np.round(frac), 0.0)
            crossed += int(np.count_nonzero(shift))
            step = (frac - shift) @ cell
        out[t] = out[t - 1] + step
    return out, crossed


def check_trajectory(path: Path, scene: dict[str, Any]) -> dict[str, Any]:
    """``scene``: ``object``, ``frames`` ([frames, n, 3], Blender units, each shape key read back) and
    ``atomic_numbers``. Every frame is compared with the file's unwrapped positions; the entry has the structure
    entries' form, with ``frames`` and ``boundary_crossings``."""
    data = path.read_bytes()
    frames = read_extxyz(data.decode("utf-8", "replace"))
    want, crossed = unwrap(frames)
    got = np.asarray(scene["frames"], dtype=np.float64) / WORLD_SCALE
    numbers = np.asarray(scene["atomic_numbers"], dtype=np.int64).reshape(-1)
    elements = frames[0].elements
    checks: dict[str, dict[str, Any]] = {}
    error = None
    if got.shape == want.shape:
        error = float(np.abs(got - want).max()) if got.size else 0.0
        wanted = np.array([ATOMIC_NUMBER.get(e, 0) for e in elements])
        wrong = int((wanted != numbers).sum()) if len(numbers) == len(elements) else len(elements)
        checks["atoms"] = _check(error <= POSITION_TOLERANCE_A and wrong == 0,
                                 f"{len(frames)} frames of {len(elements)} atoms; largest position difference "
                                 f"{error:.5f} A; {wrong} elements differ")
    else:
        checks["atoms"] = _check(False, f"the file unwraps to {list(want.shape)} and the scene holds {list(got.shape)}")
    return {"file": path.name, "sha256": hashlib.sha256(data).hexdigest(), "format": path.suffix.lower().lstrip("."),
            "object": scene.get("object"), "atoms": {"file": len(elements), "scene": int(got.shape[1]) if got.ndim == 3 else 0},
            "bonds": {"scene": 0, "declared": 0}, "frames": len(frames), "boundary_crossings": crossed,
            "max_position_error_a": None if error is None else round(error, 6), "missing_declared": [],
            "checks": checks, "ok": all(c["ok"] for c in checks.values() if c["severity"] == "blocker")}
