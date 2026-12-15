"""``color.film_lut``: a film-stock 3D LUT from published stock datasheets, with spectral_film_lut (Jan Lohse, MIT).

``tool_run.py`` loads this file beside itself in the film LUT interpreter (``python.filmlut``: spectral_film_lut on
numba, colour-science and SciPy, no GUI) and calls ``film_lut``. The library models the negative's spectral
sensitivities, dye densities and, when a print stock is named, the print, from the stocks' data; ``create_lut``
evaluates it on an N-point lattice. This file writes ``out/film.cube`` (Rec. 709, gamma 2.4 out, for ``video.grade``)
and measures it: the neutral ramp (the lattice's grey diagonal) must rise in luma from black to white, and the LUT's
mean distance from the identity says how strong the look is, so two stocks can be told apart by number.

``Refusal`` is a call that cannot be run as asked; ``Failure`` a LUT that failed its check; ``Absent`` the image's lack
of the interpreter's packages.
"""
from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
#: The input encodings a LUT may be built for (colour-science names; their transfer function is decoded first).
INPUTS = ("ITU-R BT.709", "sRGB", "ARRI Wide Gamut 3", "ARRI Wide Gamut 4", "S-Gamut3.Cine")
#: The most a grey step's luma may fall from the step before and still count as rising (numerical noise).
RAMP_SLACK = 1e-4


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The LUT did not pass its check."""


def film_lut(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    stocks = params.get("stocks")
    if not isinstance(stocks, list) or not 1 <= len(stocks) <= 2 or not all(isinstance(s, str) for s in stocks):
        raise Refusal("stocks is [negative] or [negative, print]: one or two stock names")
    source = params.get("input", "ITU-R BT.709")
    if source not in INPUTS:
        raise Refusal(f"input is one of {', '.join(INPUTS)}")
    size = int(params.get("size", 33))
    os.environ.setdefault("NUMBA_CACHE_DIR", tempfile.mkdtemp(prefix="numba-"))
    os.environ.setdefault("MPLBACKEND", "Agg")
    try:
        import colour
        import numpy as np
        import spectral_film_lut as sfl
        from spectral_film_lut.utils import create_lut
        from spectral_film_lut.film_spectral import FilmSpectral
    except ImportError as missing:
        raise Absent(f"spectral_film_lut is not in this image's film LUT interpreter ({missing})") from None
    takes = {s.name: s for s in sfl.NEGATIVE_FILM + sfl.REVERSAL_FILM}
    prints = {s.name: s for s in sfl.PRINT_FILM + sfl.REVERSAL_PRINT}
    if stocks[0] not in takes:
        raise Refusal(f"{stocks[0]!r} is not a negative or reversal stock; one of: {', '.join(sorted(takes))}")
    if len(stocks) == 2 and stocks[1] not in prints:
        raise Refusal(f"{stocks[1]!r} is not a print stock; one of: {', '.join(sorted(prints))}")
    # The lists hold datasheet records (FilmData); a conversion needs each profiled as FilmSpectral, with its
    # ColorChecker set as the library's own loader does it (a Status A print against the negative it prints).
    negative = FilmSpectral(takes[stocks[0]])
    negative.set_color_checker()
    printed = None
    if len(stocks) == 2:
        printed = FilmSpectral(prints[stocks[1]])
        if printed.stage == "print" and printed.density_measure == "status_a":
            printed.set_color_checker(negative=negative)
        else:
            printed.set_color_checker()
    # A negative with no print stock is scanned and inverted, as the library shows a lone negative; projected as it
    # is, its grey ramp falls from white to black (farm T: 0.993 down to 0.367).
    alone = printed is None and negative.film_type == "negative"
    table = np.asarray(create_lut(negative, printed, lut_size=size, cube=False, input_colorspace=source, inversion=alone,
                                  exp_comp=float(params.get("exposure", 0.0)),
                                  exp_kelvin=float(params.get("kelvin", 6500))), dtype=np.float64)
    if table.shape != (size, size, size, 3) or not np.isfinite(table).all():
        raise Failure(f"the library returned a table of shape {table.shape} with non-finite values")
    table = np.clip(table, 0.0, 1.0)
    OUT.mkdir(exist_ok=True)
    name = " + ".join(stocks)
    colour.io.write_LUT(colour.LUT3D(table=table.astype(np.float32), name=name), str(OUT / "film.cube"))
    grey = table[np.arange(size), np.arange(size), np.arange(size)]
    luma = grey @ np.array([0.2126, 0.7152, 0.0722])
    falls = float(np.max(np.maximum(luma[:-1] - luma[1:], 0.0)))
    identity = colour.LUT3D(size=size).table
    facts = {"stocks": stocks, "input": source, "size": size, "exposure": float(params.get("exposure", 0.0)),
             "kelvin": float(params.get("kelvin", 6500)), "ramp_luma": [round(float(v), 4) for v in luma],
             "ramp_largest_fall": round(falls, 6), "black": round(float(luma[0]), 4), "white": round(float(luma[-1]), 4),
             "mean_distance_from_identity": round(float(np.mean(np.abs(table - identity))), 4),
             "library": "spectral_film_lut " + getattr(sfl, "__version__", "")}
    (OUT / "film.json").write_text(json.dumps(facts, indent=1) + "\n")
    if falls > RAMP_SLACK or luma[-1] - luma[0] < 0.2:
        raise Failure(f"the neutral ramp does not rise from black to white (largest fall {falls:.4f}, black "
                      f"{luma[0]:.3f}, white {luma[-1]:.3f}): try less exposure or another input encoding")
    return {"film_lut": {k: facts[k] for k in ("stocks", "size", "mean_distance_from_identity")}}
