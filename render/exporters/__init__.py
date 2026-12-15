"""Benchmark exporters: each module writes one benchmark's own files from a robot environment package
(``render.robot_env.v1``, the files ``robot_env.read_dir`` returns, by path). An exporter is a pure function,
``export(files) -> {path: bytes}``: it reads no disk, runs no simulator and imports no benchmark, so what it writes
is checked by the benchmark's own loader somewhere else. What a package holds that the benchmark's form cannot say
is refused by name or listed in the export's notes file, never dropped in silence."""
from __future__ import annotations

import functools
import io
import json
import re
import struct
import zipfile
from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal


def doc(files: Mapping[str, bytes], path: str, *, required: bool = True) -> Any:
    """The JSON document at ``path`` of the package, or None when it may be absent."""
    if path not in files:
        if required:
            raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", f"the package holds no {path}")
        return None
    try:
        return json.loads(files[path])
    except ValueError as error:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", f"{path} is not JSON: {error}") from None


def joint_reads(key: Mapping[str, Any]) -> list[Any]:
    """The reads of one observation key, a joint each where the key says so: ``qpos`` or ``qvel`` with
    ``joints: [names]`` is the same numbers as one ``joint:<name>/qpos`` read a joint, in that order, so an exporter
    that addresses joints by name takes it. Any other key is its one read."""
    read, joints = key.get("read"), key.get("joints")
    if read in ("qpos", "qvel") and isinstance(joints, list) and joints and "slice" not in key:
        return [f"joint:{name}/{read}" for name in joints]
    return [read]


def module_name(env_id: str) -> str:
    """A Python identifier for a package id: ``maniskill-pickcube-v1`` is ``maniskill_pickcube_v1``."""
    name = re.sub(r"[^a-z0-9]+", "_", str(env_id).lower()).strip("_")
    if not name:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/env.json has no usable id")
    return name if name[0].isalpha() else f"env_{name}"


def class_name(env_id: str) -> str:
    """``maniskill-pickcube-v1`` is ``ManiskillPickcubeV1``."""
    return "".join(part.capitalize() for part in module_name(env_id).split("_"))


def name_of(ref: Any) -> tuple[str, str]:
    """``(kind, name)`` of a reference such as ``body:cube/pos.xy`` or ``site:goal``; a bare name is a body."""
    text = str(ref).split("/", 1)[0]
    kind, _, name = text.rpartition(":")
    return (kind or "body", name)


def threshold(atom: Mapping[str, Any]) -> float:
    """An atom's upper bound: ``lt``, or the ``hi`` of a band."""
    for key in ("lt", "hi"):
        if isinstance(atom.get(key), (int, float)) and not isinstance(atom.get(key), bool):
            return float(atom[key])
    raise RenderRefusal("EXPORT_PREDICATE_UNREADABLE", f"the atom {atom.get('atom')!r} has no upper bound")


def draw_of(variable: Mapping[str, Any]) -> tuple[str, Any, Any]:
    """``(kind, a, b)`` of a reset variable in the package form: ``{"uniform": {"lo", "hi"}}`` or
    ``{"normal": {"mean", "sd"}}``. A list of one number is given as that number."""
    one = lambda value: value[0] if isinstance(value, list) and len(value) == 1 else value  # noqa: E731
    for kind, first, second in (("uniform", "lo", "hi"), ("normal", "mean", "sd")):
        inner = variable.get(kind)
        if isinstance(inner, Mapping):
            return kind, one(inner.get(first, 0.0 if first == "mean" else None)), one(inner.get(second))
    raise RenderRefusal("EXPORT_RESET_UNREADABLE", f"the reset variable {variable.get('target')!r} is neither a uniform nor a normal draw")


def named_refusals(form: str):
    """An exporter's entry: a package document of a shape it does not read (a word where an object belongs, a
    missing key) is refused as ``EXPORT_SHAPE_UNSUPPORTED`` with the form's name, never an AttributeError."""
    def wrap(export):
        @functools.wraps(export)
        def guarded(files, *args, **kwargs):
            try:
                return export(files, *args, **kwargs)
            except (AttributeError, KeyError, TypeError, IndexError) as error:
                raise RenderRefusal("EXPORT_SHAPE_UNSUPPORTED", f"{form}: the package holds a shape this exporter does not read "
                                    f"({type(error).__name__}: {error})") from None
        return guarded
    return wrap


def dump(value: Any) -> bytes:
    return (json.dumps(value, indent=1, sort_keys=True) + "\n").encode()


def frozen_starts(files: Mapping[str, bytes]) -> tuple[str, int, dict[str, tuple[int, ...]]]:
    """Where the package keeps its frozen starts (``hidden/episodes.npz`` or, as text, ``hidden/episodes.json``),
    the row count and each column's shape."""
    from .. import robot_env

    for path, read in ((robot_env.EPISODES, robot_env.episode_rows), (robot_env.EPISODES_TEXT, robot_env.episode_rows_text)):
        if path in files:
            try:
                rows, shapes = read(files[path])
            except ValueError as error:
                raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", f"{path}: {error}") from None
            return path, rows, shapes
    raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "the package holds no frozen starts: hidden/episodes.npz or hidden/episodes.json")


def npz_of(columns: Mapping[str, Any]) -> bytes:
    """Columns of numbers (nested lists, as ``hidden/episodes.json`` holds them) as an ``.npz`` of float64 arrays,
    written without NumPy and the same bytes every time."""
    def flat(value: Any, dims: list[int], depth: int) -> list[float]:
        if not isinstance(value, list):
            return [float(value)]
        if depth == len(dims):
            dims.append(len(value))
        if dims[depth] != len(value):
            raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "hidden/episodes.json: a column's rows differ in length")
        return [number for item in value for number in flat(item, dims, depth + 1)]

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as archive:
        for name in sorted(columns):
            dims: list[int] = []
            numbers = flat(columns[name], dims, 0)
            head = "{'descr': '<f8', 'fortran_order': False, 'shape': %s, }" % (tuple(dims),)
            head = head.ljust(-(-(len(head) + 11) // 64) * 64 - 11) + "\n"
            body = b"\x93NUMPY\x01\x00" + struct.pack("<H", len(head)) + head.encode("latin-1") + struct.pack(f"<{len(numbers)}d", *numbers)
            archive.writestr(zipfile.ZipInfo(f"{name}.npy", date_time=(1980, 1, 1, 0, 0, 0)), body)
    return buffer.getvalue()
