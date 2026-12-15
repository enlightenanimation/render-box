"""``glsl.render``'s ``noise`` param: textureless GLSL noise functions put in front of a shader, from webgl-noise
(Ashima Arts and Stefan Gustavson, MIT; the files under ``glsl_noise/`` are the project's ``src/*.glsl`` unchanged, at
commit 6abed1e77ed1e18b181627c35f688eb30c9fe75e of github.com/ashima/webgl-noise, 15 November 2024).

Each library is one of those files. To let a shader take several at once, and keep them from colliding with each
other or with the shader's own code, the assembler drops each file's ``#version`` line and comments, renames the
file's helpers (``mod289``, ``permute``, ``taylorInvSqrt``, ``fade``, ``mod7``, ``rgrad2``) with the library's name,
and undoes each ``#define`` it makes after its last function. Only the public functions keep their names; two
libraries whose public functions share a signature (``simplex2d`` and ``psrdnoise2d`` both define ``snoise(vec2)``)
are refused together. Standard library only (the page interpreter runs it).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

FOLDER = Path(__file__).with_name("glsl_noise")
#: library name -> (file, its public functions). Everything else a file defines is a helper and is renamed.
LIBRARIES: dict[str, tuple[str, tuple[str, ...]]] = {
    "simplex2d": ("noise2D.glsl", ("snoise",)),
    "simplex3d": ("noise3D.glsl", ("snoise",)),
    "simplex3d_grad": ("noise3Dgrad.glsl", ("snoise",)),
    "simplex4d": ("noise4D.glsl", ("snoise",)),
    "classic2d": ("classicnoise2D.glsl", ("cnoise", "pnoise")),
    "classic3d": ("classicnoise3D.glsl", ("cnoise", "pnoise")),
    "classic4d": ("classicnoise4D.glsl", ("cnoise", "pnoise")),
    "cellular2d": ("cellular2D.glsl", ("cellular",)),
    "cellular2x2": ("cellular2x2.glsl", ("cellular2x2",)),
    "cellular2x2x2": ("cellular2x2x2.glsl", ("cellular2x2x2",)),
    "cellular3d": ("cellular3D.glsl", ("cellular",)),
    "psrdnoise2d": ("psrdnoise2D.glsl", ("psrdnoise", "psdnoise", "psrnoise", "psnoise", "srdnoise", "sdnoise",
                                         "srnoise", "snoise")),
}
NOTICE = ("// Noise functions from webgl-noise (github.com/ashima/webgl-noise), MIT License:\n"
          "// Copyright (C) 2011 by Ashima Arts (Simplex noise)\n"
          "// Copyright (C) 2011-2016 by Stefan Gustavson (Classic noise and others)\n")
FUNCTION = re.compile(r"^(float|vec2|vec3|vec4)\s+(\w+)\s*\(([^)]*)\)\s*\{", re.M)
DEFINE = re.compile(r"^[ \t]*#[ \t]*define[ \t]+(\w+)", re.M)
VERSION = re.compile(r"^[ \t]*#[ \t]*version\b[^\n]*\n?", re.M)


class NoiseRefusal(ValueError):
    """A ``noise`` list that cannot be put in front of a shader as asked."""


def _no_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def _types(params: str) -> tuple[str, ...]:
    """A parameter list's types, with ``out`` / ``inout`` kept: ``vec3 v, out vec3 g`` -> ``('vec3', 'out vec3')``."""
    kinds = []
    for part in (p.split() for p in params.split(",") if p.strip()):
        kinds.append(" ".join(part[:-1]) if len(part) > 1 else part[0])
    return tuple(kinds)


def functions(text: str) -> list[tuple[str, str, tuple[str, ...]]]:
    """The top-level functions a (comment-free) source defines: return type, name, parameter types."""
    return [(m.group(1), m.group(2), _types(m.group(3))) for m in FUNCTION.finditer(text)]


#: Lines a vendored file needs before a strict compiler takes it, put in front of the named function and never written
#: into the file: psrdnoise2D.glsl calls permute(float) but defines only permute(vec3), which glslang refuses (no matching
#: overloaded function); the float forms are noise4D.glsl's own mod289(float) and permute(float).
FIXES = {"psrdnoise2d": ("vec2 rgrad2(", "float mod289(float x) {\n  return x - floor(x * (1.0 / 289.0)) * 289.0;\n}\n"
                                        "float permute(float x) {\n  return mod289(((x*34.0)+10.0)*x);\n}\n")}


def library(name: str) -> str:
    """One library ready to share a shader: no version line or comments, the file's fix in place (``FIXES``), helpers
    renamed, defines undone."""
    file, public = LIBRARIES[name]
    text = _no_comments(VERSION.sub("", (FOLDER / file).read_text()))
    if name in FIXES:
        before, lines = FIXES[name]
        assert text.count(before) == 1, (name, before)
        text = text.replace(before, lines + before)
    for helper in sorted({fn for _t, fn, _p in functions(text)} - set(public)):
        text = re.sub(rf"\b{helper}\b", f"{helper}_{name}", text)
    defined = list(dict.fromkeys(DEFINE.findall(text)))
    text = re.sub(r"\n[ \t]*\n+", "\n", text).strip() + "\n"
    return f"// webgl-noise: {name} ({file})\n" + text + "".join(f"#undef {d}\n" for d in defined)


def assemble(names: Iterable[str]) -> str:
    """The notice and the libraries ``names`` asked for, in that order, each once; refused when a name is unknown or
    two libraries define the same public function."""
    asked = list(dict.fromkeys(names))
    if not asked:
        raise NoiseRefusal("noise names at least one library")
    unknown = [n for n in asked if n not in LIBRARIES]
    if unknown:
        raise NoiseRefusal(f"unknown noise library {', '.join(unknown)}: one of {', '.join(LIBRARIES)}")
    seen: dict[tuple[str, tuple[str, ...]], str] = {}
    parts = [NOTICE]
    for name in asked:
        text = library(name)
        for _kind, fn, params in functions(text):
            if fn not in LIBRARIES[name][1]:
                continue
            key = (fn, params)
            if key in seen:
                raise NoiseRefusal(f"noise libraries {seen[key]} and {name} both define {fn}({', '.join(params)}): "
                                   "take one of them")
            seen[key] = name
        parts.append(text)
    return "".join(parts)


def public(names: Iterable[str]) -> list[str]:
    """The functions a shader may call after ``assemble(names)``, as ``name(types)`` lines."""
    return [f"{kind} {fn}({', '.join(params)})" for name in dict.fromkeys(names)
            for kind, fn, params in functions(library(name)) if fn in LIBRARIES[name][1]]
