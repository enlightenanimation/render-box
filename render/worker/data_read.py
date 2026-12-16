"""``data.read``: a scientific dataset (NetCDF, HDF5, DICOM or GeoTIFF) to plain arrays with its units, coordinates
and geometry kept, so a visualisation step reads numbers and never guesses a file format.

``tool_run.py`` loads this file beside itself in the tool interpreter (numpy, SciPy, h5py) and calls ``read`` with the
call's params; it writes ``out/arrays.npz`` and ``out/data.json``. ``Refusal`` is a call that cannot be read as asked,
``Absent`` a library the image lacks, ``Failure`` a file that gave nothing worth using.

- NetCDF classic and 64-bit offset (CDF-1, CDF-2) through SciPy's reader; NetCDF-4 and any HDF5 file through h5py,
  dimension scales giving each variable its dimension names. CF conventions are applied: ``_FillValue`` and
  ``missing_value`` become NaN, then ``valid_min``, ``valid_max`` and ``valid_range``, ``_Unsigned``, and finally
  ``scale_factor`` and ``add_offset`` (CF Conventions 1.11, section 2.5.1 and 8.1).
- DICOM (PS3.10 files, or raw datasets) read here with the standard library: implicit and explicit VR little endian,
  deflated explicit, explicit big endian and RLE Lossless; a ``.zip`` of slices becomes one volume, ordered by Image
  Position (Patient) along the slice normal, rescaled by slope and intercept (Hounsfield units for CT), with its voxel
  spacing in millimetres. JPEG-family transfer syntaxes are refused by name.
- GeoTIFF through ``georead.py`` beside this file, with its georeference.
"""
from __future__ import annotations

import json
import math
import struct
import sys
import zipfile
import zlib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

OUT = Path("out")
#: The most numbers one call decodes into its arrays (a gigabyte of float32).
VALUES_MAX = 256 * 1024 * 1024
ATTRIBUTE_TEXT_MAX = 400


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be read as asked."""


class Failure(Exception):
    """The input gave no result worth using."""


def _beside(name: str) -> Any:
    """A module beside this file, loaded by path once (``-I`` keeps this folder off ``sys.path``)."""
    import importlib.util  # noqa: PLC0415

    stem = name.removesuffix(".py")
    if stem not in sys.modules:
        spec = importlib.util.spec_from_file_location(stem, Path(__file__).with_name(name))
        module = importlib.util.module_from_spec(spec)
        sys.modules[stem] = module
        spec.loader.exec_module(module)
    return sys.modules[stem]


def _plain(value: Any) -> Any:
    """An attribute value as JSON: bytes decoded, arrays as lists, long text cut."""
    if isinstance(value, bytes):
        value = value.decode("utf-8", "replace")
    if isinstance(value, np.ndarray):
        value = value.tolist() if value.size <= 16 else f"array {value.shape} {value.dtype}"
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, list):
        return [_plain(v) for v in value[:16]]
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, str):
        return value[:ATTRIBUTE_TEXT_MAX]
    return value if isinstance(value, (int, float, bool)) or value is None else str(value)[:ATTRIBUTE_TEXT_MAX]


def _scalar(attrs: Mapping[str, Any], key: str) -> Any:
    value = attrs.get(key)
    if value is None:
        return None
    value = np.asarray(value).ravel()
    return value if value.size else None


def apply_cf(raw: np.ndarray, attrs: Mapping[str, Any]) -> tuple[np.ndarray, dict[str, Any]]:
    """CF packing undone: fill and missing values to NaN, the valid range kept, ``_Unsigned`` read, scale and offset
    applied; ``(values, what was applied)``."""
    applied: dict[str, Any] = {}
    data = raw
    unsigned = str(_plain(attrs.get("_Unsigned", ""))).lower() == "true"
    if unsigned and data.dtype.kind == "i":
        data = data.view(data.dtype.str.replace("i", "u"))
        applied["_Unsigned"] = True
    packed_float = np.issubdtype(data.dtype, np.floating)

    def packed(key: str) -> np.ndarray | None:
        value = _scalar(attrs, key)
        if value is not None and unsigned and value.dtype.kind == "i":
            value = value.view(value.dtype.str.replace("i", "u"))
        return value

    out = data.astype(np.float64 if data.dtype.itemsize >= 8 or data.dtype == np.float64 else np.float32)
    bad = np.zeros(out.shape, bool)
    for key in ("_FillValue", "missing_value"):
        value = packed(key)
        if value is not None:
            for v in value:
                bad |= np.isnan(out) if isinstance(v, (float, np.floating)) and math.isnan(v) else (data == v)
            applied[key] = _plain(value.tolist() if value.size > 1 else value[0])
    lo, hi = packed("valid_min"), packed("valid_max")
    valid_range = packed("valid_range")
    if valid_range is not None and valid_range.size == 2:
        lo, hi = valid_range[:1], valid_range[1:]
    if lo is not None:
        bad |= data < lo[0]
        applied["valid_min"] = _plain(lo[0])
    if hi is not None:
        bad |= data > hi[0]
        applied["valid_max"] = _plain(hi[0])
    if packed_float:
        bad |= ~np.isfinite(out)
    scale, offset = _scalar(attrs, "scale_factor"), _scalar(attrs, "add_offset")
    if scale is not None or offset is not None:
        wide = np.float64 if (scale is not None and scale.dtype == np.float64) or (offset is not None and offset.dtype == np.float64) else out.dtype
        out = out.astype(wide)
        if scale is not None:
            out = out * scale[0]
            applied["scale_factor"] = _plain(scale[0])
        if offset is not None:
            out = out + offset[0]
            applied["add_offset"] = _plain(offset[0])
    out[bad] = np.nan
    return out, applied


def _describe(values: np.ndarray) -> dict[str, Any]:
    finite = values[np.isfinite(values)] if values.size else values
    return {"shape": list(values.shape), "dtype": str(values.dtype),
            "min": _plain(float(finite.min())) if finite.size else None,
            "max": _plain(float(finite.max())) if finite.size else None,
            "mean": _plain(round(float(finite.mean()), 9)) if finite.size else None,
            "nan_share": round(float(1 - finite.size / values.size), 6) if values.size else 0.0}


def _stride(values: np.ndarray, stride: int) -> np.ndarray:
    return values[tuple(slice(None, None, stride) for _ in values.shape)] if stride > 1 else values


def _wanted(names: list[str], asked: list[str] | None) -> list[str]:
    if not asked:
        return names
    missing = [a for a in asked if a not in names]
    if missing:
        raise Refusal(f"variables {missing} are not in the file (it holds {names[:40]})")
    return list(asked)


def _check_budget(sizes: Mapping[str, int], stride: int) -> None:
    total = sum(math.ceil(n / stride) for n in sizes.values())
    if total > VALUES_MAX:
        biggest = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
        raise Refusal(f"{total:,} values is more than a call decodes ({VALUES_MAX:,}): name variables or raise stride; "
                      f"largest: {biggest}")


# -- NetCDF classic ----------------------------------------------------------------------------------------------------

def read_netcdf_classic(path: Path, asked: list[str] | None, stride: int) -> tuple[dict, dict]:
    try:
        from scipy.io import netcdf_file  # noqa: PLC0415
    except ImportError:
        raise Absent("SciPy is not in this interpreter: NetCDF classic files need it") from None
    arrays, doc = {}, {"format": "netcdf-classic", "variables": {}, "skipped": {}}
    with netcdf_file(str(path), "r", mmap=False, maskandscale=False) as nc:
        doc["global"] = {k.decode() if isinstance(k, bytes) else k: _plain(v) for k, v in nc._attributes.items()}
        doc["dimensions"] = {k: v for k, v in nc.dimensions.items()}
        numeric = [n for n, v in nc.variables.items() if v.data.dtype.kind in "iuf"]
        for n, v in nc.variables.items():
            if n not in numeric:
                doc["skipped"][n] = f"{v.data.dtype} values are not numbers"
        names = _wanted(numeric, asked)
        _check_budget({n: int(np.prod(nc.variables[n].shape or (1,))) for n in names}, stride)
        for n in names:
            v = nc.variables[n]
            attrs = {k: v._attributes[k] for k in v._attributes}
            values, applied = apply_cf(np.array(v.data), attrs)
            values = _stride(values, stride)
            arrays[n] = values
            doc["variables"][n] = {**_describe(values), "dims": list(v.dimensions), "source_dtype": str(v.data.dtype),
                                   "attributes": {k: _plain(a) for k, a in attrs.items()}, "applied": applied,
                                   **{k: _plain(attrs[k]) for k in ("units", "long_name", "standard_name") if k in attrs}}
    return arrays, doc


# -- HDF5 and NetCDF-4 -------------------------------------------------------------------------------------------------

def read_hdf5(path: Path, asked: list[str] | None, stride: int) -> tuple[dict, dict]:
    try:
        import h5py  # noqa: PLC0415
    except ImportError:
        raise Absent("h5py is not in this interpreter: HDF5 and NetCDF-4 files need it") from None
    arrays, doc = {}, {"variables": {}, "skipped": {}}
    with h5py.File(path, "r") as f:
        netcdf4 = "_NCProperties" in f.attrs or any("DIMENSION_LIST" in d.attrs for d in _datasets(f))
        doc["format"] = "netcdf4" if netcdf4 else "hdf5"
        doc["global"] = {k: _plain(v) for k, v in f.attrs.items() if k != "_NCProperties"}
        found = {}
        for d in _datasets(f):
            name = d.name.lstrip("/")
            if d.dtype.kind not in "iufb":
                doc["skipped"][name] = f"{d.dtype} values are not numbers"
            elif d.attrs.get("CLASS") == b"DIMENSION_SCALE" and not d.shape:
                doc["skipped"][name] = "a dimension without values"
            elif str(_plain(d.attrs.get("NAME", ""))).startswith("This is a netCDF dimension but not a netCDF variable"):
                doc["skipped"][name] = "a netCDF dimension, not a variable"
            else:
                found[name] = d
        names = _wanted(sorted(found), asked)
        _check_budget({n: int(np.prod(found[n].shape or (1,))) for n in names}, stride)
        for n in names:
            d = found[n]
            attrs = {k: v for k, v in d.attrs.items() if k not in ("DIMENSION_LIST", "REFERENCE_LIST", "CLASS", "NAME", "_Netcdf4Dimid", "_Netcdf4Coordinates")}
            raw = d[()] if not d.shape else d[tuple(slice(None, None, stride) for _ in d.shape)]
            values, applied = apply_cf(np.asarray(raw).astype(np.uint8) if d.dtype.kind == "b" else np.asarray(raw), attrs)
            dims = []
            if "DIMENSION_LIST" in d.attrs:
                for refs in d.attrs["DIMENSION_LIST"]:
                    dims.append(f[refs[0]].name.lstrip("/") if len(refs) else None)
            arrays[n] = values
            doc["variables"][n] = {**_describe(values), "dims": dims, "source_dtype": str(d.dtype),
                                   "chunks": list(d.chunks) if d.chunks else None, "compression": d.compression,
                                   "attributes": {k: _plain(a) for k, a in attrs.items()}, "applied": applied,
                                   **{k: _plain(attrs[k]) for k in ("units", "long_name", "standard_name") if k in attrs}}
    return arrays, doc


def _datasets(f: Any) -> list[Any]:
    import h5py  # noqa: PLC0415

    found: list[Any] = []
    f.visititems(lambda _, obj: found.append(obj) if isinstance(obj, h5py.Dataset) else None)
    return found


# -- DICOM -------------------------------------------------------------------------------------------------------------

IMPLICIT_LE, EXPLICIT_LE, DEFLATED_LE, EXPLICIT_BE, RLE = (
    "1.2.840.10008.1.2", "1.2.840.10008.1.2.1", "1.2.840.10008.1.2.1.99", "1.2.840.10008.1.2.2", "1.2.840.10008.1.2.5")
LONG_VRS = {b"OB", b"OW", b"OF", b"SQ", b"UT", b"UN", b"OD", b"OL", b"OV", b"UC", b"UR", b"SV", b"UV"}
#: The tags read, with the value representation an implicit-VR file does not spell.
TAGS = {(0x0002, 0x0010): ("transfer_syntax", "UI"), (0x0008, 0x0060): ("modality", "CS"),
        (0x0008, 0x103E): ("series_description", "LO"), (0x0020, 0x000E): ("series_uid", "UI"),
        (0x0020, 0x0013): ("instance", "IS"), (0x0020, 0x0032): ("position", "DS"),
        (0x0020, 0x0037): ("orientation", "DS"), (0x0018, 0x0050): ("slice_thickness", "DS"),
        (0x0018, 0x0088): ("spacing_between_slices", "DS"), (0x0028, 0x0002): ("samples", "US"),
        (0x0028, 0x0004): ("photometric", "CS"), (0x0028, 0x0006): ("planar", "US"), (0x0028, 0x0008): ("frames", "IS"),
        (0x0028, 0x0010): ("rows", "US"), (0x0028, 0x0011): ("columns", "US"), (0x0028, 0x0030): ("pixel_spacing", "DS"),
        (0x0028, 0x0100): ("bits_allocated", "US"), (0x0028, 0x0101): ("bits_stored", "US"),
        (0x0028, 0x0103): ("pixel_representation", "US"), (0x0028, 0x1050): ("window_center", "DS"),
        (0x0028, 0x1051): ("window_width", "DS"), (0x0028, 0x1052): ("rescale_intercept", "DS"),
        (0x0028, 0x1053): ("rescale_slope", "DS"), (0x0028, 0x1054): ("rescale_type", "LO")}
_NAMED_SYNTAX = {"1.2.840.10008.1.2.4.50": "JPEG Baseline", "1.2.840.10008.1.2.4.51": "JPEG Extended",
                 "1.2.840.10008.1.2.4.57": "JPEG Lossless", "1.2.840.10008.1.2.4.70": "JPEG Lossless SV1",
                 "1.2.840.10008.1.2.4.80": "JPEG-LS Lossless", "1.2.840.10008.1.2.4.81": "JPEG-LS Near-Lossless",
                 "1.2.840.10008.1.2.4.90": "JPEG 2000 Lossless", "1.2.840.10008.1.2.4.91": "JPEG 2000",
                 "1.2.840.10008.1.2.4.201": "HTJ2K Lossless", "1.2.840.10008.1.2.4.203": "HTJ2K"}


class _Reader:
    def __init__(self, blob: bytes, pos: int, little: bool, explicit: bool):
        self.blob, self.pos, self.bo, self.explicit = blob, pos, "<" if little else ">", explicit

    def element(self) -> tuple[tuple[int, int], bytes | None, int, bytes]:
        """``(tag, vr, length, value)``; an undefined length (0xFFFFFFFF) returns the value read up to its end."""
        group, elem = struct.unpack_from(self.bo + "HH", self.blob, self.pos)
        self.pos += 4
        vr = None
        if group == 0xFFFE:
            length = struct.unpack_from(self.bo + "I", self.blob, self.pos)[0]
            self.pos += 4
        elif self.explicit:
            vr = self.blob[self.pos:self.pos + 2]
            if vr in LONG_VRS:
                length = struct.unpack_from(self.bo + "I", self.blob, self.pos + 4)[0]
                self.pos += 8
            else:
                length = struct.unpack_from(self.bo + "H", self.blob, self.pos + 2)[0]
                self.pos += 4
        else:
            length = struct.unpack_from(self.bo + "I", self.blob, self.pos)[0]
            self.pos += 4
        if length == 0xFFFFFFFF:
            start = self.pos
            self._skip_undefined((group, elem))
            return (group, elem), vr, length, self.blob[start:self.pos]
        value = self.blob[self.pos:self.pos + length]
        self.pos += length
        return (group, elem), vr, length, value

    def _skip_undefined(self, tag: tuple[int, int]) -> None:
        """Past a sequence or encapsulated pixel data: items until the sequence delimiter (FFFE,E0DD)."""
        while self.pos < len(self.blob):
            (group, elem), _, length, _ = self.element()
            if (group, elem) == (0xFFFE, 0xE0DD):
                return
            if (group, elem) == (0xFFFE, 0xE00D):
                return


def _items(value: bytes, bo: str) -> list[bytes]:
    """The fragments of encapsulated pixel data (the first is the basic offset table)."""
    pos, out = 0, []
    while pos + 8 <= len(value):
        group, elem, length = struct.unpack_from(bo + "HHI", value, pos)
        pos += 8
        if (group, elem) == (0xFFFE, 0xE0DD):
            break
        out.append(value[pos:pos + length])
        pos += length
    return out


def _decode_tag(raw: bytes, vr: str, bo: str) -> Any:
    if vr == "US":
        return struct.unpack(bo + "H", raw[:2])[0] if len(raw) >= 2 else None
    text = raw.decode("latin-1").strip("\0 ")
    if vr == "DS":
        try:
            values = [float(v) for v in text.split("\\") if v.strip()]
        except ValueError:
            return None
        return values[0] if len(values) == 1 else values
    if vr == "IS":
        try:
            return int(text.split("\\")[0])
        except ValueError:
            return None
    return text


def parse_dicom(blob: bytes) -> dict[str, Any]:
    """The read tags of one DICOM file and its pixel data, decoded to ``pixels`` (frames, rows, columns, samples)."""
    start = 132 if blob[128:132] == b"DICM" else 0
    r = _Reader(blob, start, little=True, explicit=start == 132)
    info: dict[str, Any] = {}
    syntax = IMPLICIT_LE
    pixel = None
    if start:
        while r.pos + 8 <= len(blob):
            group = struct.unpack_from("<H", blob, r.pos)[0]
            if group != 0x0002:
                break
            tag, _, _, value = r.element()
            if tag == (0x0002, 0x0010):
                syntax = value.decode("latin-1").strip("\0 ")
    if syntax in _NAMED_SYNTAX or syntax not in (IMPLICIT_LE, EXPLICIT_LE, DEFLATED_LE, EXPLICIT_BE, RLE):
        name = _NAMED_SYNTAX.get(syntax, f"transfer syntax {syntax}")
        raise Refusal(f"{name} pixel data is not decoded here (implicit or explicit VR, deflated, big endian and RLE "
                      "Lossless are): convert the series to explicit VR little endian before the call")
    info["transfer_syntax"] = syntax
    body = blob
    if syntax == DEFLATED_LE:
        body = blob[:r.pos] + zlib.decompress(blob[r.pos:], -15)
    r = _Reader(body, r.pos, little=syntax != EXPLICIT_BE, explicit=syntax != IMPLICIT_LE)
    while r.pos + 8 <= len(body):
        tag, vr, length, value = r.element()
        if tag == (0x7FE0, 0x0010):
            pixel = (value, length == 0xFFFFFFFF)
            break
        if tag in TAGS:
            key, known_vr = TAGS[tag]
            info[key] = _decode_tag(value, vr.decode() if vr else known_vr, r.bo)
    if pixel is None:
        raise Failure("the DICOM file holds no pixel data (7FE0,0010)")
    rows, cols = int(info.get("rows") or 0), int(info.get("columns") or 0)
    bits, samples = int(info.get("bits_allocated") or 16), int(info.get("samples") or 1)
    frames = int(info.get("frames") or 1)
    signed = int(info.get("pixel_representation") or 0) == 1
    if not rows or not cols or bits not in (8, 16, 32):
        raise Failure(f"the DICOM file's image is {cols} x {rows} at {bits} bits: nothing to read")
    dtype = np.dtype(f"{r.bo}{'i' if signed else 'u'}{bits // 8}")
    per_frame = rows * cols * samples
    value, encapsulated = pixel
    if encapsulated:
        if syntax != RLE:
            raise Refusal("encapsulated pixel data outside RLE Lossless is not decoded here")
        fragments = _items(value, r.bo)[1:]
        if len(fragments) != frames:
            raise Failure(f"{len(fragments)} RLE fragments for {frames} frames")
        flat = np.concatenate([_rle_frame(frag, rows, cols, samples, bits) for frag in fragments])
        dtype = dtype.newbyteorder("=")
    else:
        flat = np.frombuffer(value[:frames * per_frame * dtype.itemsize], dtype)
        if flat.size < frames * per_frame:
            raise Failure(f"pixel data holds {flat.size} samples, {frames * per_frame} expected")
    if samples > 1 and int(info.get("planar") or 0) == 1 and not encapsulated:
        pixels = flat.reshape(frames, samples, rows, cols).transpose(0, 2, 3, 1)
    else:
        pixels = flat.reshape(frames, rows, cols, samples)
    stored = int(info.get("bits_stored") or bits)
    pixels = pixels.astype(dtype.newbyteorder("="))
    if stored < bits:
        if signed:
            shift = bits - stored
            pixels = (pixels << shift) >> shift
        else:
            pixels = pixels & ((1 << stored) - 1)
    info["pixels"] = pixels
    return info


def _rle_frame(fragment: bytes, rows: int, cols: int, samples: int, bits: int) -> np.ndarray:
    """One RLE Lossless frame (PS3.5 annex G): byte segments, most significant first, sample by sample."""
    georead = _beside("georead.py")
    count = struct.unpack_from("<I", fragment, 0)[0]
    offsets = list(struct.unpack_from("<15I", fragment, 4))[:count] + [len(fragment)]
    size = bits // 8
    if count != samples * size:
        raise Failure(f"an RLE frame with {count} segments for {samples} samples of {bits} bits")
    planes = [np.frombuffer(georead.packbits_decode(fragment[offsets[k]:offsets[k + 1]])[:rows * cols], np.uint8)
              for k in range(count)]
    out = np.zeros((rows * cols, samples), np.uint64)
    for s in range(samples):
        for b in range(size):
            out[:, s] = (out[:, s] << np.uint64(8)) | planes[s * size + b].astype(np.uint64)
    kind = np.dtype(f"u{size}")
    return out.astype(kind).ravel()


def read_dicom(path: Path, stride: int) -> tuple[dict, dict]:
    """One DICOM file or a ``.zip`` of slices as one volume (z, y, x) in rescaled units, with its geometry."""
    blobs: list[tuple[str, bytes]] = []
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            blobs = [(n, archive.read(n)) for n in sorted(archive.namelist()) if not n.endswith("/")]
    else:
        blobs = [(path.name, path.read_bytes())]
    slices, skipped = [], {}
    for name, blob in blobs:
        try:
            slices.append((name, parse_dicom(blob)))
        except Refusal:
            raise
        except (Failure, struct.error, ValueError, zlib.error) as error:
            skipped[name] = f"not a readable DICOM image: {error}"
    if not slices:
        raise Failure(f"no DICOM image in {path.name}: {list(skipped.items())[:3]}")
    series: dict[str, list] = {}
    for name, s in slices:
        series.setdefault(str(s.get("series_uid") or ""), []).append((name, s))
    uid, chosen = max(series.items(), key=lambda kv: len(kv[1]))
    for other, members in series.items():
        if other != uid:
            for name, _ in members:
                skipped[name] = f"another series ({other or 'no series id'})"
    shapes = {(s["pixels"].shape[1], s["pixels"].shape[2], s["pixels"].shape[3]) for _, s in chosen}
    if len(shapes) != 1:
        raise Failure(f"the series mixes image sizes {sorted(shapes)}")
    first = chosen[0][1]
    orientation = first.get("orientation")
    normal = None
    if isinstance(orientation, list) and len(orientation) == 6:
        row_dir, col_dir = np.array(orientation[:3]), np.array(orientation[3:])
        normal = np.cross(row_dir, col_dir)
    positions = [s.get("position") for _, s in chosen]
    if normal is not None and all(isinstance(p, list) and len(p) == 3 for p in positions):
        keyed = [(float(np.dot(normal, p)), name, s) for (name, s), p in zip(chosen, positions)]
        sorted_by = "image position along the slice normal"
    else:
        keyed = [(float(s.get("instance") or k), name, s) for k, (name, s) in enumerate(chosen)]
        sorted_by = "instance number"
    keyed.sort(key=lambda t: t[0])
    _check_budget({"volume": sum(int(s["pixels"].size) for _, _, s in keyed)}, stride)
    planes = []
    for _, _, s in keyed:
        slope = float(s.get("rescale_slope") or 1.0)
        intercept = float(s.get("rescale_intercept") or 0.0)
        planes.append(s["pixels"].astype(np.float32) * np.float32(slope) + np.float32(intercept))
    volume = np.concatenate(planes, axis=0)
    if volume.shape[-1] == 1:
        volume = volume[..., 0]
    volume = _stride(volume, stride)
    gaps = np.diff([k for k, _, _ in keyed]) if sorted_by.startswith("image") and len(keyed) > 1 else np.array([])
    spacing_z = float(np.median(gaps)) if gaps.size else (first.get("spacing_between_slices") or first.get("slice_thickness"))
    pixel_spacing = first.get("pixel_spacing") if isinstance(first.get("pixel_spacing"), list) else None
    modality = first.get("modality")
    unit = first.get("rescale_type") or ("HU" if modality == "CT" else None)
    geometry = {"spacing_mm": [_plain(spacing_z * stride) if spacing_z else None,
                               *(_plain(v * stride) for v in pixel_spacing)] if pixel_spacing else [spacing_z, None, None],
                "origin_mm": keyed[0][2].get("position"), "orientation": orientation, "sorted_by": sorted_by,
                "slice_gap_spread_mm": round(float(np.ptp(gaps)), 6) if gaps.size else None}
    doc = {"format": "dicom", "transfer_syntax": first["transfer_syntax"], "series_uid": uid or None,
           "series_description": first.get("series_description"), "modality": modality,
           "photometric": first.get("photometric"), "slices": len(keyed), "files": [n for _, n, _ in keyed],
           "geometry": geometry, "window": {"center": first.get("window_center"), "width": first.get("window_width")},
           "rescale": {"slope": first.get("rescale_slope") or 1.0, "intercept": first.get("rescale_intercept") or 0.0},
           "variables": {"volume": {**_describe(volume), "dims": ["z", "y", "x"] + (["sample"] if volume.ndim == 4 else []),
                                    "units": unit}},
           "skipped": skipped}
    if first.get("photometric") == "MONOCHROME1":
        doc["note"] = "MONOCHROME1: low values are drawn bright; invert the colour scale, not the numbers"
    return {"volume": volume}, doc


# -- the call ----------------------------------------------------------------------------------------------------------

HDF5_MAGIC = b"\x89HDF\r\n\x1a\n"


def sniff(path: Path) -> str:
    with path.open("rb") as handle:
        head = handle.read(2048)
    suffix = path.suffix.lower()
    if head[:3] == b"CDF":
        if head[3:4] == b"\x05":
            raise Refusal("CDF-5 (64-bit data) NetCDF is not read: rewrite it as NetCDF-4 (nccopy -k nc4) first")
        return "netcdf-classic"
    if any(head[o:o + 8] == HDF5_MAGIC for o in (0, 512, 1024)):
        return "hdf5"
    if head[128:132] == b"DICM" or suffix == ".dcm":
        return "dicom"
    if suffix == ".zip":
        return "dicom"
    if head[:4] in (b"II*\0", b"MM\0*", b"II+\0", b"MM\0+"):
        return "geotiff"
    raise Refusal(f"{path.name} is not NetCDF, HDF5, DICOM or GeoTIFF (its first bytes are {head[:8]!r})")


def read(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/arrays.npz`` and ``out/data.json`` from ``params.data``."""
    path = Path(str(params["data"]))
    asked = [str(v) for v in params.get("variables") or []] or None
    stride = int(params.get("stride") or 1)
    kind = sniff(path)
    if kind == "netcdf-classic":
        arrays, doc = read_netcdf_classic(path, asked, stride)
    elif kind == "hdf5":
        arrays, doc = read_hdf5(path, asked, stride)
    elif kind == "dicom":
        arrays, doc = read_dicom(path, stride)
    else:
        georead = _beside("georead.py")
        try:
            raster, info = georead.read_geotiff(path)
        except georead.GeoError as error:
            raise Refusal(f"params.data ({path.name}): {error}") from None
        values = raster.astype(np.float64 if raster.dtype == np.float64 else np.float32)
        if info.get("nodata") is not None:
            values[raster == info["nodata"]] = np.nan
        values = _stride(values if values.shape[2] > 1 else values[..., 0], stride)
        arrays = {"raster": values}
        doc = {"format": "geotiff", "georeference": {k: info[k] for k in ("crs", "transform", "raster_type", "nodata", "linear_unit_m")},
               "variables": {"raster": {**_describe(values), "dims": ["y", "x"] + (["band"] if values.ndim == 3 else [])}},
               "skipped": {}}
        if stride > 1:
            a, b, c, d, e, f = info["transform"]
            doc["georeference"]["transform"] = [a * stride, b * stride, c, d * stride, e * stride, f]
    if not arrays:
        raise Failure(f"{path.name} holds no numeric variable to read (skipped: {list(doc.get('skipped', {}))[:10]})")
    doc["stride"] = stride
    doc["source"] = path.name
    OUT.mkdir(exist_ok=True)
    np.savez(OUT / "arrays.npz", **arrays)
    (OUT / "data.json").write_text(json.dumps(doc, indent=1, sort_keys=True, default=_plain) + "\n", encoding="utf-8")
    return {"format": doc["format"], "variables": len(arrays),
            "values": int(sum(int(a.size) for a in arrays.values()))}
