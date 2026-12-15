"""``tokens.build``'s standard-library half: the Style Dictionary config for the asked platforms, and the judgement of
what it wrote.

Style Dictionary (Apache-2.0) turns one token file (W3C design-token ``$value``/``$type`` or its own ``value``) into
one file a platform. This module names those files, counts each file's declarations against the token file's tokens
(each token must appear exactly once in each output), and flags the two mistakes Style Dictionary makes silently on the
native platforms, measured on 5.8.0: a ``px`` size is read as rem and multiplied by 16 (``4px`` becomes ``64.00dp``),
and a value with no native literal (a duration, a font stack) is written bare, so the Swift or Kotlin does not compile.
"""

from __future__ import annotations

import re
from typing import Any, Mapping

#: Each platform: (Style Dictionary transform group, output path, format, the declaration pattern of its file).
PLATFORMS: dict[str, tuple[str, str, str, str]] = {
    "css": ("css", "out/css/variables.css", "css/variables", r"^\s*--([A-Za-z0-9_-]+)\s*:"),
    "scss": ("scss", "out/scss/_variables.scss", "scss/variables", r"^\$([A-Za-z0-9_-]+)\s*:"),
    "js": ("js", "out/js/tokens.js", "javascript/es6", r"^export const (\w+) ="),
    "ios-swift": ("ios-swift", "out/ios/Tokens.swift", "ios-swift/class.swift", r"^\s*public static let (\w+) ="),
    "android": ("android", "out/android/tokens.xml", "android/resources", r'^\s*<\w+ name="([^"]+)">'),
    "compose": ("compose", "out/compose/Tokens.kt", "compose/object", r"^\s*val (\w+) ="),
}
NATIVE = ("ios-swift", "android", "compose")
REPORT = "out/tokens-report.json"
#: A right-hand side Swift or Kotlin can compile, as Style Dictionary 5.8.0 writes them.
_LITERAL = re.compile(r'^(UIColor\(.*\)|Color\(.*\)|CGFloat\(.*\)|UIFont\b.*|-?\d+(\.\d+)?(\.dp|\.sp|f)?|".*"|true|false)$')
_PX = re.compile(r"^-?\d+(\.\d+)?px$")


def outputs(platforms: list[str]) -> list[str]:
    return [PLATFORMS[name][1] for name in platforms] + [REPORT]


def config(source: str, platforms: list[str]) -> dict[str, Any]:
    """Style Dictionary's config: the one source file, one output file a platform, under ``out/``."""
    built: dict[str, Any] = {}
    for name in platforms:
        group, path, fmt, _ = PLATFORMS[name]
        folder, _, file = path.rpartition("/")
        entry: dict[str, Any] = {"destination": file, "format": fmt}
        if name in ("ios-swift", "compose"):
            entry["options"] = {"className": "Tokens", **({"packageName": "tokens"} if name == "compose" else {})}
        built[name] = {"transformGroup": group, "buildPath": folder + "/", "files": [entry]}
    return {"source": [source], "platforms": built}


def tokens(doc: Any, path: tuple[str, ...] = ()) -> list[tuple[tuple[str, ...], Any, str | None]]:
    """Every token of the file, as (path, value, type): a node with ``$value`` or ``value``; keys starting with ``$``
    (a group's ``$type``, ``$description``) are not tokens. A group's ``$type`` is inherited."""
    found: list[tuple[tuple[str, ...], Any, str | None]] = []

    def walk(node: Any, at: tuple[str, ...], inherited: str | None) -> None:
        if not isinstance(node, Mapping):
            return
        kind = node.get("$type", inherited)
        if "$value" in node or "value" in node:
            found.append((at, node.get("$value", node.get("value")), node.get("$type", node.get("type", inherited))))
            return
        for key, child in node.items():
            if not str(key).startswith("$"):
                walk(child, (*at, str(key)), kind)

    walk(doc, path, None)
    return found


def declared(platform: str, text: str) -> list[str]:
    pattern = re.compile(PLATFORMS[platform][3])
    return [m.group(1) for line in text.splitlines() if (m := pattern.match(line))]


def judge(doc: Any, written: Mapping[str, str]) -> dict[str, Any]:
    """The report: each platform's declaration count against the token count, the names written twice, and the
    native-platform warnings. ``ok`` is false when any file misses a token or writes one twice."""
    found = tokens(doc)
    report: dict[str, Any] = {"tokens": len(found), "platforms": {}, "warnings": []}
    for platform, text in written.items():
        names = declared(platform, text)
        twice = sorted({n for n in names if names.count(n) > 1})
        report["platforms"][platform] = {"file": PLATFORMS[platform][1], "declared": len(names), "twice": twice,
                                         "ok": len(names) == len(found) and not twice}
        if platform in NATIVE:
            px = [".".join(p) for p, value, _ in found if isinstance(value, str) and _PX.match(value.strip())]
            if px:
                report["warnings"].append({"platform": platform, "code": "px_read_as_rem", "tokens": px,
                                           "fix": "write sizes for native platforms in rem or as plain numbers"})
        if platform in ("ios-swift", "compose"):
            bare = []
            for line in text.splitlines():
                m = re.match(PLATFORMS[platform][3] + r"\s*(.*?)\s*;?\s*$", line)
                if m and not _LITERAL.match(m.group(2)):
                    bare.append(m.group(1))
            if bare:
                report["warnings"].append({"platform": platform, "code": "no_native_literal", "tokens": bare,
                                           "fix": "leave durations, font stacks and strings out of this platform, "
                                                  "or give them a quoted string value"})
    report["ok"] = all(p["ok"] for p in report["platforms"].values())
    return report
