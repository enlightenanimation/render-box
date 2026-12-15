"""Reading supplied map data: a GeoTIFF raster with its georeference, and supplied web map tiles (an MBTiles file or a
zip of ``z/x/y`` images) mosaicked into one raster, in numpy and the standard library alone.

``procgen.terrain`` (``dem``, ``imagery``, ``points``) and ``data.read`` load this file beside themselves. A render
machine's network is closed, so nothing here fetches a tile: every byte comes from a file the call supplies.

GeoTIFF is TIFF 6.0 with the GeoTIFF tags (OGC GeoTIFF Standard 1.1, published 14 September 2019): classic TIFF or
BigTIFF, either byte order, strips or tiles, chunky or planar samples, 8 to 64 bit unsigned, signed or floating
samples, compression none, LZW, Deflate or PackBits, and predictor 2 (horizontal) or 3 (floating point). Only the
chunks that cross the asked window are decoded, so a crop of a large file stays small. The georeference is the
pixel-corner affine ``(a, b, c, d, e, f)``: ``x = c + a * col + b * row``, ``y = f + d * col + e * row`` (a
PixelIsPoint file is moved half a pixel to that convention), the CRS from the GeoKeys (``EPSG:<code>``), the linear
unit and the GDAL no-data value.

Coordinates convert to longitude and latitude for geographic CRSs (WGS 84, NAD83, ETRS89 and kin), Web Mercator and
UTM (WGS 84 north and south, NAD83 north) by closed forms (Krüger's series for transverse Mercator, millimetres inside a
zone); a file in any other CRS still reads, in its own coordinates.

Elevation tiles decode as Terrarium (``R * 256 + G + B / 256 - 32768``) or Terrain-RGB (``-10000 + (R * 65536 + G *
256 + B) / 10``); imagery tiles keep their colours. A mosaic must be a whole rectangle of tiles at one zoom.
"""
from __future__ import annotations

import io
import math
import re
import sqlite3
import struct
import zipfile
import zlib
from pathlib import Path
from typing import Any

import numpy as np

#: The most pixels one read decodes (a window of a larger file is fine) and the most tiles a mosaic takes.
READ_PIXELS_MAX = 8192 * 8192
TILES_MAX = 400
#: WGS 84 and GRS 80 (NAD83) differ by 0.1 mm in the semi-minor axis: one ellipsoid serves both here.
WGS84_A, WGS84_F = 6378137.0, 1 / 298.257223563
#: Metres a degree of latitude on the mean sphere (IUGG mean radius 6,371,008.8 m), for a scene's local frame.
METRES_PER_DEGREE = math.pi * 6371008.8 / 180

GEOGRAPHIC_EPSG = frozenset({4326, 4269, 4258, 4283, 4167, 4617, 4619, 4152, 4759, 4322, 4979})
MERCATOR_EPSG = frozenset({3857, 900913, 3785, 102100, 102113})
LINEAR_UNITS = {9001: 1.0, 9002: 0.3048, 9003: 1200 / 3937, 9036: 1000.0}


class GeoError(Exception):
    """A supplied file that cannot be read as asked; the text says what and where."""


# -- TIFF structure ------------------------------------------------------------------------------------------------

_TYPES = {1: "B", 2: "s", 3: "H", 4: "I", 5: "II", 6: "b", 7: "B", 8: "h", 9: "i", 10: "ii", 11: "f", 12: "d",
          16: "Q", 17: "q", 18: "Q"}
_SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8, 11: 4, 12: 8, 16: 8, 17: 8, 18: 8}
COMPRESSIONS = {1: "none", 5: "LZW", 8: "Deflate", 32946: "Deflate", 32773: "PackBits"}
_NAMED = {6: "old JPEG", 7: "JPEG", 34712: "JPEG 2000", 34887: "LERC", 50000: "ZSTD", 50001: "WebP", 34925: "LZMA"}


def _tags(blob: bytes) -> tuple[str, dict[int, Any]]:
    """The byte order and the first image file directory's tags (``tag: tuple of values``, ASCII as text)."""
    if blob[:2] not in (b"II", b"MM"):
        raise GeoError("not a TIFF file (no II or MM byte-order mark)")
    bo = "<" if blob[:2] == b"II" else ">"
    magic = struct.unpack(bo + "H", blob[2:4])[0]
    if magic == 42:
        offset, count_fmt, entry_fmt, entry_size, inline = struct.unpack(bo + "I", blob[4:8])[0], "H", "HHI4s", 12, 4
    elif magic == 43:
        offset, count_fmt, entry_fmt, entry_size, inline = struct.unpack(bo + "Q", blob[8:16])[0], "Q", "HHQ8s", 20, 8
    else:
        raise GeoError(f"TIFF version {magic} is neither classic (42) nor BigTIFF (43)")
    count = struct.unpack_from(bo + count_fmt, blob, offset)[0]
    head = struct.calcsize(bo + count_fmt)
    tags: dict[int, Any] = {}
    for k in range(count):
        tag, kind, n, raw = struct.unpack_from(bo + entry_fmt, blob, offset + head + k * entry_size)
        if kind not in _TYPES:
            continue
        size = _SIZES[kind] * n
        data = raw[:size] if size <= inline else blob[(p := struct.unpack(bo + ("I" if inline == 4 else "Q"), raw)[0]):
                                                       p + size]
        if kind == 2:
            tags[tag] = data.split(b"\0")[0].decode("latin-1")
        else:
            values = struct.unpack(bo + _TYPES[kind][0] * (n * len(_TYPES[kind])), data)
            if kind in (5, 10):
                values = tuple(values[i] / values[i + 1] if values[i + 1] else math.nan for i in range(0, len(values), 2))
            tags[tag] = values
    return bo, tags


def lzw_decode(data: bytes) -> bytes:
    """TIFF LZW (most significant bit first, codes of 9 to 12 bits, early change)."""
    out, table = bytearray(), [bytes([i]) for i in range(256)] + [b"", b""]
    width, pos, total, prev = 9, 0, len(data) * 8, b""
    padded = bytes(data) + b"\0\0\0"
    while pos + width <= total:
        byte = pos >> 3
        code = (int.from_bytes(padded[byte:byte + 3], "big") >> (24 - (pos & 7) - width)) & ((1 << width) - 1)
        pos += width
        if code == 256:
            del table[258:]
            width, prev = 9, b""
            continue
        if code == 257:
            break
        if not prev:
            if code >= len(table):
                raise GeoError("LZW stream starts with a code it never defined")
            entry = table[code]
        else:
            entry = table[code] if code < len(table) else prev + prev[:1]
            table.append(prev + entry[:1])
        out += entry
        prev = entry
        if len(table) >= (1 << width) - 1 and width < 12:
            width += 1
    return bytes(out)


def packbits_decode(data: bytes) -> bytes:
    out, i = bytearray(), 0
    while i < len(data):
        n = data[i] - 256 if data[i] > 127 else data[i]
        i += 1
        if 0 <= n:
            out += data[i:i + n + 1]
            i += n + 1
        elif n != -128:
            out += data[i:i + 1] * (1 - n)
            i += 1
    return bytes(out)


def _sample_dtype(bits: int, fmt: int, bo: str) -> np.dtype:
    kind = {1: "u", 2: "i", 3: "f"}.get(fmt)
    if kind is None or bits not in (8, 16, 32, 64) or (kind == "f" and bits == 8):
        raise GeoError(f"{bits}-bit samples of format {fmt} are not read (8 to 64 bit integers, 32 or 64 bit floats)")
    return np.dtype(f"{bo}{kind}{bits // 8}")


def _undo_predictor(raw: bytes, predictor: int, rows: int, cols: int, spp: int, dtype: np.dtype) -> np.ndarray:
    """A decoded chunk as ``(rows, cols, spp)`` samples, the predictor undone."""
    need = rows * cols * spp * dtype.itemsize
    if len(raw) < need:
        raw = raw + b"\0" * (need - len(raw))
    if predictor == 3:
        planes = np.frombuffer(raw[:need], np.uint8).reshape(rows, cols * spp * dtype.itemsize)
        planes = np.cumsum(planes, axis=1, dtype=np.uint8).reshape(rows, dtype.itemsize, cols * spp)
        big = np.ascontiguousarray(planes.transpose(0, 2, 1)).view(dtype.newbyteorder(">"))
        return big.reshape(rows, cols, spp).astype(dtype.newbyteorder("="))
    values = np.frombuffer(raw[:need], dtype).reshape(rows, cols, spp).astype(dtype.newbyteorder("="))
    if predictor == 2:
        values = np.cumsum(values, axis=1, dtype=values.dtype)
    elif predictor != 1:
        raise GeoError(f"predictor {predictor} is not read (1, 2 or 3)")
    return values


def read_geotiff(path: str | Path, window: tuple[int, int, int, int] | None = None) -> tuple[np.ndarray, dict[str, Any]]:
    """``(samples (rows, cols, bands), info)`` of a GeoTIFF's first image, or of ``window`` = ``(row0, col0, rows,
    cols)`` of it; ``info`` holds the size, the georeference (of the window), the CRS and the no-data value."""
    blob = Path(path).read_bytes()
    bo, t = _tags(blob)
    width, height = int(t[256][0]), int(t[257][0])
    spp = int(t.get(277, (1,))[0])
    bits = t.get(258, (1,))
    if len(set(bits)) != 1:
        raise GeoError(f"bands of different sizes {bits} are not read")
    fmt = int(t.get(339, (1,))[0])
    dtype = _sample_dtype(int(bits[0]), fmt, bo)
    compression = int(t.get(259, (1,))[0])
    if compression not in COMPRESSIONS:
        name = _NAMED.get(compression, f"code {compression}")
        raise GeoError(f"{name} compression is not read (none, LZW, Deflate, PackBits): rewrite the file with one of "
                       "those (gdal_translate -co COMPRESS=DEFLATE) before the call")
    predictor, planar = int(t.get(317, (1,))[0]), int(t.get(284, (1,))[0])
    row0, col0, rows, cols = window or (0, 0, height, width)
    if rows <= 0 or cols <= 0 or row0 < 0 or col0 < 0 or row0 + rows > height or col0 + cols > width:
        raise GeoError(f"window rows {row0}+{rows}, cols {col0}+{cols} is outside the {width} x {height} raster")
    if rows * cols > READ_PIXELS_MAX:
        raise GeoError(f"{cols} x {rows} pixels is more than one read takes ({READ_PIXELS_MAX:,}): pass bbox to crop")
    tiled = 322 in t
    if tiled:
        cw, ch = int(t[322][0]), int(t[323][0])
        offsets, counts = t[324], t[325]
    else:
        cw, ch = width, int(t.get(278, (height,))[0])
        ch = min(ch, height)
        offsets, counts = t[273], t[279]
    across, down = math.ceil(width / cw), math.ceil(height / ch)
    chunk_spp = spp if planar == 1 else 1
    out = np.zeros((rows, cols, spp), dtype.newbyteorder("="))
    decode = {1: bytes, 5: lzw_decode, 8: zlib.decompress, 32946: zlib.decompress, 32773: packbits_decode}[compression]
    for plane in range(spp if planar == 2 else 1):
        for cy in range(row0 // ch, (row0 + rows - 1) // ch + 1):
            for cx in range(col0 // cw, (col0 + cols - 1) // cw + 1):
                index = plane * across * down + cy * across + cx
                start, size = int(offsets[index]), int(counts[index])
                chunk_rows = ch if tiled else min(ch, height - cy * ch)
                values = _undo_predictor(decode(blob[start:start + size]), predictor, chunk_rows, cw, chunk_spp, dtype)
                y0, x0 = cy * ch, cx * cw
                ys = slice(max(row0, y0), min(row0 + rows, y0 + chunk_rows))
                xs = slice(max(col0, x0), min(col0 + cols, x0 + cw, width))
                piece = values[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
                target = (slice(ys.start - row0, ys.stop - row0), slice(xs.start - col0, xs.stop - col0))
                if planar == 2:
                    out[target + (plane,)] = piece[..., 0]
                else:
                    out[target] = piece
    info = _georeference(t, width, height)
    info.update({"compression": COMPRESSIONS[compression], "predictor": predictor, "tiled": tiled,
                 "sample_type": str(np.dtype(dtype.newbyteorder("="))), "bands": spp})
    if window:
        a, b, c, d, e, f = info["transform"]
        info["transform"] = [a, b, c + a * col0 + b * row0, d, e, f + d * col0 + e * row0]
        info["window"] = [row0, col0, rows, cols]
    return out, info


def _georeference(t: dict[int, Any], width: int, height: int) -> dict[str, Any]:
    keys: dict[int, Any] = {}
    directory = t.get(34735, ())
    doubles, ascii_text = t.get(34736, ()), t.get(34737, "")
    for k in range(4, 4 + 4 * int(directory[3] if len(directory) > 3 else 0), 4):
        key, where, count, value = directory[k:k + 4]
        keys[key] = (value if where == 0 else doubles[value:value + count] if where == 34736
                     else ascii_text[value:value + count].rstrip("|") if where == 34737 else None)
    if 34264 in t:
        m = t[34264]
        transform = [m[0], m[1], m[3], m[4], m[5], m[7]]
    elif 33550 in t and 33922 in t:
        sx, sy = t[33550][:2]
        i, j, _, x, y, _ = t[33922][:6]
        transform = [sx, 0.0, x - i * sx, 0.0, -sy, y + j * sy]
    else:
        raise GeoError("the TIFF carries no georeference (no ModelPixelScale and ModelTiepoint, no ModelTransformation)")
    raster_type = int(keys.get(1025, 1) or 1)
    if raster_type == 2:
        a, b, c, d, e, f = transform
        transform = [a, b, c - 0.5 * a - 0.5 * b, d, e, f - 0.5 * d - 0.5 * e]
    model = int(keys.get(1024, 0) or 0)
    epsg = keys.get(3072) if model == 1 else keys.get(2048) if model == 2 else keys.get(3072) or keys.get(2048)
    epsg = int(epsg) if isinstance(epsg, int) and 0 < epsg < 32767 else None
    unit = LINEAR_UNITS.get(int(keys.get(3076, 9001) or 9001), 1.0)
    nodata = None
    if 42113 in t:
        try:
            nodata = float(str(t[42113]).strip())
        except ValueError:
            nodata = None
    info = {"width": width, "height": height, "transform": [float(v) for v in transform],
            "crs": f"EPSG:{epsg}" if epsg else None, "model": {1: "projected", 2: "geographic"}.get(model, "unknown"),
            "raster_type": {1: "PixelIsArea", 2: "PixelIsPoint"}.get(raster_type, "PixelIsArea"),
            "linear_unit_m": unit, "nodata": nodata, "citation": keys.get(1026) or keys.get(3073) or keys.get(2049)}
    if epsg is None and model == 2:
        info["crs"] = "EPSG:4326"
    return info


# -- coordinates ---------------------------------------------------------------------------------------------------

def _utm(epsg: int) -> tuple[int, bool] | None:
    if 32601 <= epsg <= 32660:
        return epsg - 32600, True
    if 32701 <= epsg <= 32760:
        return epsg - 32700, False
    if 26901 <= epsg <= 26923:
        return epsg - 26900, True
    return None


def _krueger():
    n = WGS84_F / (2 - WGS84_F)
    big_a = WGS84_A / (1 + n) * (1 + n ** 2 / 4 + n ** 4 / 64)
    alpha = (n / 2 - 2 * n ** 2 / 3 + 5 * n ** 3 / 16, 13 * n ** 2 / 48 - 3 * n ** 3 / 5, 61 * n ** 3 / 240)
    beta = (n / 2 - 2 * n ** 2 / 3 + 37 * n ** 3 / 96, n ** 2 / 48 + n ** 3 / 15, 17 * n ** 3 / 480)
    delta = (2 * n - 2 * n ** 2 / 3 - 2 * n ** 3, 7 * n ** 2 / 3 - 8 * n ** 3 / 5, 56 * n ** 3 / 15)
    return n, big_a, alpha, beta, delta


def tm_forward(lon, lat, lon0: float, k0: float = 0.9996, e0: float = 500000.0, n0: float = 0.0):
    """Transverse Mercator easting and northing (metres) of longitude and latitude (degrees), Krüger's series."""
    n, big_a, alpha, _, _ = _krueger()
    phi, lam = np.radians(lat), np.radians(np.asarray(lon) - lon0)
    e = 2 * math.sqrt(n) / (1 + n)
    t = np.sinh(np.arctanh(np.sin(phi)) - e * np.arctanh(e * np.sin(phi)))
    xi, eta = np.arctan2(t, np.cos(lam)), np.arctanh(np.sin(lam) / np.sqrt(1 + t * t))
    east = eta + sum(a * np.cos(2 * j * xi) * np.sinh(2 * j * eta) for j, a in enumerate(alpha, 1))
    north = xi + sum(a * np.sin(2 * j * xi) * np.cosh(2 * j * eta) for j, a in enumerate(alpha, 1))
    return e0 + k0 * big_a * east, n0 + k0 * big_a * north


def tm_inverse(east, north, lon0: float, k0: float = 0.9996, e0: float = 500000.0, n0: float = 0.0):
    n, big_a, _, beta, delta = _krueger()
    xi, eta = (np.asarray(north) - n0) / (k0 * big_a), (np.asarray(east) - e0) / (k0 * big_a)
    xi2 = xi - sum(b * np.sin(2 * j * xi) * np.cosh(2 * j * eta) for j, b in enumerate(beta, 1))
    eta2 = eta - sum(b * np.cos(2 * j * xi) * np.sinh(2 * j * eta) for j, b in enumerate(beta, 1))
    chi = np.arcsin(np.sin(xi2) / np.cosh(eta2))
    phi = chi + sum(d * np.sin(2 * j * chi) for j, d in enumerate(delta, 1))
    return lon0 + np.degrees(np.arctan2(np.sinh(eta2), np.cos(xi2))), np.degrees(phi)


def lonlat_convertible(crs: str | None) -> bool:
    code = _code(crs)
    return code is not None and (code in GEOGRAPHIC_EPSG or code in MERCATOR_EPSG or _utm(code) is not None)


def _code(crs: str | None) -> int | None:
    match = re.fullmatch(r"EPSG:(\d+)", crs or "")
    return int(match.group(1)) if match else None


def to_lonlat(crs: str | None, x, y):
    """Longitude and latitude (degrees) of CRS coordinates; a ``GeoError`` for a CRS with no closed form here."""
    code = _code(crs)
    if code in GEOGRAPHIC_EPSG:
        return np.asarray(x, float), np.asarray(y, float)
    if code in MERCATOR_EPSG:
        return (np.degrees(np.asarray(x) / WGS84_A),
                np.degrees(2 * np.arctan(np.exp(np.asarray(y) / WGS84_A)) - math.pi / 2))
    zone = _utm(code) if code else None
    if zone:
        return tm_inverse(x, y, zone[0] * 6 - 183, n0=0.0 if zone[1] else 10000000.0)
    raise GeoError(f"{crs or 'an unnamed CRS'} has no longitude-latitude form here (geographic, EPSG:3857 and UTM do): "
                   "give the points as x and y in the file's own coordinates")


def from_lonlat(crs: str | None, lon, lat):
    code = _code(crs)
    if code in GEOGRAPHIC_EPSG:
        return np.asarray(lon, float), np.asarray(lat, float)
    if code in MERCATOR_EPSG:
        lat = np.clip(np.asarray(lat, float), -85.05112878, 85.05112878)
        return WGS84_A * np.radians(lon), WGS84_A * np.log(np.tan(math.pi / 4 + np.radians(lat) / 2))
    zone = _utm(code) if code else None
    if zone:
        return tm_forward(lon, lat, zone[0] * 6 - 183, n0=0.0 if zone[1] else 10000000.0)
    raise GeoError(f"{crs or 'an unnamed CRS'} has no longitude-latitude form here (geographic, EPSG:3857 and UTM do)")


def pixel_to_native(transform, col, row):
    a, b, c, d, e, f = transform
    return c + a * np.asarray(col) + b * np.asarray(row), f + d * np.asarray(col) + e * np.asarray(row)


def native_to_pixel(transform, x, y):
    a, b, c, d, e, f = transform
    det = a * e - b * d
    if not det:
        raise GeoError("the georeference transform is singular")
    dx, dy = np.asarray(x) - c, np.asarray(y) - f
    return (e * dx - b * dy) / det, (-d * dx + a * dy) / det


def bounds(transform, width: int, height: int) -> list[float]:
    xs, ys = pixel_to_native(transform, np.array([0, width, 0, width]), np.array([0, 0, height, height]))
    return [float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())]


def window_for(info: dict[str, Any], bbox: list[float], lonlat: bool) -> tuple[int, int, int, int]:
    """The pixel window ``(row0, col0, rows, cols)`` covering ``bbox`` = ``[west, south, east, north]`` (degrees when
    ``lonlat``, else the file's own coordinates), clipped to the raster; a ``GeoError`` when they do not meet."""
    w, s, e, n = bbox
    xs, ys = np.array([w, e, w, e]), np.array([s, s, n, n])
    if lonlat:
        xs, ys = from_lonlat(info["crs"], xs, ys)
    cols, rows = native_to_pixel(info["transform"], xs, ys)
    c0, c1 = max(0, int(math.floor(cols.min()))), min(info["width"], int(math.ceil(cols.max())))
    r0, r1 = max(0, int(math.floor(rows.min()))), min(info["height"], int(math.ceil(rows.max())))
    if c1 - c0 < 2 or r1 - r0 < 2:
        raise GeoError(f"bbox {bbox} does not cover two pixels of the raster ({bounds(info['transform'], info['width'], info['height'])})")
    return r0, c0, r1 - r0, c1 - c0


def sample(grid: np.ndarray, rows, cols) -> np.ndarray:
    """Bilinear samples of a 2-D (or ``(h, w, c)``) grid at fractional pixel-centre positions, edges clamped."""
    h, w = grid.shape[:2]
    r = np.clip(np.asarray(rows, float), 0, h - 1)
    c = np.clip(np.asarray(cols, float), 0, w - 1)
    r0, c0 = np.minimum(r.astype(int), h - 2 if h > 1 else 0), np.minimum(c.astype(int), w - 2 if w > 1 else 0)
    fr, fc = r - r0, c - c0
    r1, c1 = np.minimum(r0 + 1, h - 1), np.minimum(c0 + 1, w - 1)
    if grid.ndim == 3:
        fr, fc = fr[..., None], fc[..., None]
    top = grid[r0, c0] * (1 - fc) + grid[r0, c1] * fc
    bottom = grid[r1, c0] * (1 - fc) + grid[r1, c1] * fc
    return top * (1 - fr) + bottom * fr


# -- web map tiles -------------------------------------------------------------------------------------------------

def _tile_source(path: Path) -> tuple[dict[tuple[int, int, int], bytes], dict[str, str]]:
    """``{(z, x, y): bytes}`` (XYZ rows, north first) and the metadata of an MBTiles file or a zip of z/x/y images."""
    tiles, meta = {}, {}
    if path.suffix.lower() == ".mbtiles":
        try:
            db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            meta = {str(k): str(v) for k, v in db.execute("select name, value from metadata")} \
                if db.execute("select 1 from sqlite_master where name='metadata'").fetchone() else {}
            for z, x, y, data in db.execute("select zoom_level, tile_column, tile_row, tile_data from tiles"):
                tiles[(int(z), int(x), (1 << int(z)) - 1 - int(y))] = bytes(data)
            db.close()
        except sqlite3.Error as error:
            raise GeoError(f"{path.name} is not an MBTiles file: {error}") from None
    elif path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                parts = re.findall(r"(\d+)/(\d+)/(\d+)\.(png|webp|jpe?g)$", name.lower())
                if parts:
                    z, x, y, _ = parts[0]
                    tiles[(int(z), int(x), int(y))] = archive.read(name)
    else:
        raise GeoError(f"{path.name}: tiles come as an .mbtiles file or a .zip of z/x/y.png images")
    if not tiles:
        raise GeoError(f"{path.name} holds no tiles")
    return tiles, meta


def decode_elevation(rgb: np.ndarray, encoding: str) -> np.ndarray:
    r, g, b = (rgb[..., k].astype(np.float64) for k in range(3))
    if encoding == "terrarium":
        return r * 256 + g + b / 256 - 32768
    if encoding == "terrain-rgb":
        return -10000 + (r * 65536 + g * 256 + b) * 0.1
    raise GeoError(f"elevation encoding {encoding!r} is terrarium or terrain-rgb")


def read_tiles(path: str | Path, encoding: str | None, zoom: int | None = None) -> tuple[np.ndarray, dict[str, Any]]:
    """One raster mosaicked from supplied tiles at ``zoom`` (default the deepest present): elevation in metres
    ``(rows, cols, 1)`` for ``terrarium`` or ``terrain-rgb``, colours ``(rows, cols, 3 or 4)`` uint8 for ``image``
    (``None``: the MBTiles metadata's own encoding, else image); ``info`` as ``read_geotiff``'s, in EPSG:3857."""
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    path = Path(path)
    tiles, meta = _tile_source(path)
    encoding = encoding or {"terrarium": "terrarium", "mapbox": "terrain-rgb"}.get(meta.get("encoding", ""), "image")
    zooms = sorted({z for z, _, _ in tiles})
    z = int(zoom) if zoom is not None else zooms[-1]
    level = {(x, y): data for (tz, x, y), data in tiles.items() if tz == z}
    if not level:
        raise GeoError(f"no tile at zoom {z} (present: {zooms})")
    xs, ys = sorted({x for x, _ in level}), sorted({y for _, y in level})
    if len(level) > TILES_MAX:
        raise GeoError(f"{len(level)} tiles at zoom {z} is more than a mosaic takes ({TILES_MAX}): pass a lower zoom")
    missing = [(x, y) for y in range(ys[0], ys[-1] + 1) for x in range(xs[0], xs[-1] + 1) if (x, y) not in level]
    if missing:
        raise GeoError(f"zoom {z} is not a whole rectangle of tiles: missing {[f'{z}/{x}/{y}' for x, y in missing[:8]]}")
    first = Image.open(io.BytesIO(next(iter(level.values()))))
    size = first.size[0]
    if encoding != "image" and first.format == "JPEG":
        raise GeoError("elevation tiles must be lossless (PNG or lossless WebP): JPEG scrambles the encoded heights")
    cols, rows = (xs[-1] - xs[0] + 1) * size, (ys[-1] - ys[0] + 1) * size
    bands = 1 if encoding != "image" else (4 if first.mode in ("RGBA", "LA", "P") else 3)
    out = np.zeros((rows, cols, bands), np.float64 if encoding != "image" else np.uint8)
    for (x, y), data in level.items():
        picture = Image.open(io.BytesIO(data))
        if picture.size != (size, size):
            raise GeoError(f"tile {z}/{x}/{y} is {picture.size}, not {size} x {size} like the others")
        pixels = np.asarray(picture.convert("RGBA" if bands == 4 else "RGB"))
        cell = (slice((y - ys[0]) * size, (y - ys[0] + 1) * size), slice((x - xs[0]) * size, (x - xs[0] + 1) * size))
        out[cell] = decode_elevation(pixels, encoding)[..., None] if encoding != "image" else pixels
    world = 2 * math.pi * WGS84_A
    span = world / (1 << z)
    transform = [span / size, 0.0, -world / 2 + xs[0] * span, 0.0, -span / size, world / 2 - ys[0] * span]
    info = {"width": cols, "height": rows, "transform": transform, "crs": "EPSG:3857", "model": "projected",
            "raster_type": "PixelIsArea", "linear_unit_m": 1.0, "nodata": None, "zoom": z, "tiles": len(level),
            "tile_px": size, "encoding": encoding, "tile_range": {"x": [xs[0], xs[-1]], "y": [ys[0], ys[-1]]},
            "bands": bands}
    return out, info


def read_raster(path: str | Path, *, encoding: str | None = None, zoom: int | None = None,
                bbox: list[float] | None = None) -> tuple[np.ndarray, dict[str, Any]]:
    """A GeoTIFF (``.tif``/``.tiff``) or a tile archive (``.mbtiles``/``.zip``) as ``(samples, info)``, cropped to
    ``bbox`` (``[west, south, east, north]``, degrees when the CRS converts, else its own coordinates)."""
    path = Path(path)
    if path.suffix.lower() in (".tif", ".tiff"):
        if bbox is None:
            return read_geotiff(path)
        _, tags = _tags(path.read_bytes())
        info = _georeference(tags, int(tags[256][0]), int(tags[257][0]))
        return read_geotiff(path, window_for(info, bbox, lonlat_convertible(info["crs"])))
    data, info = read_tiles(path, encoding, zoom)
    if bbox is not None:
        r0, c0, rows, cols = window_for(info, bbox, True)
        data = data[r0:r0 + rows, c0:c0 + cols]
        a, b, c, d, e, f = info["transform"]
        info.update({"transform": [a, b, c + a * c0, d, e, f + e * r0], "width": cols, "height": rows,
                     "window": [r0, c0, rows, cols]})
    return data, info
