"""The engine's command line, built at run time from the engine's own verb list (``GET /render/verbs``).

``python -m execution.video.render.cli <noun> <verb> [--name value ...] [--json @file]``. A verb's name is its
command: ``world_change`` is ``world change``. The command line holds no verb by name: it fetches the manifest once,
finds the row, sends one flat object of arguments split the way the row's route takes them (``verbs.split_args``) and
prints the engine's answer as one JSON object, signed links included, since they are the answer. Beside the
engine's ``verbs.py`` and ``protocol.py`` (the one splitting rule) it uses the standard library only.

- ``RENDER_URL`` is the engine's address (``https://host``, no path) and ``RENDER_KEY`` the tenant key, sent only as
  ``Authorization: Bearer``. Neither is ever printed, and nothing printed to stderr carries a link.
- ``--name value`` sets one argument. A value whose schema type is ``string`` is sent as written; any other value is
  read as JSON when it is JSON (``0``, ``true``, ``[1,2]``) and as written otherwise. ``--json`` gives every argument as
  one JSON object, inline or ``@file``; a ``--name`` beside it replaces that one argument. Nothing is checked against
  the row's schema: the engine is the only validator.
- ``--help`` alone lists the commands; after a command it prints the row's route, grant, description and arguments.
- Exit 0 for an answer, 2 for a refusal (the engine's JSON on stdout) or a command line it cannot send (a line on
  stderr), 3 when the engine did not answer with JSON.

The installed command ``render`` is ``entry``: local commands come first, ``render serve`` (``serve.main``, the
same as ``python3 -m render.serve``), ``render setup`` (``toolchain.main``: find and fetch the host's tools),
``render key`` (prints the local tenant key from the data folder), ``render world pack`` and ``render world fetch``
(``download.main``: a compressed ``.rwb.gz`` world download, made from an export and checked on the way back in),
``render ale export`` and ``render ale lint`` (``ale.main``: an ALE task folder from a world export, and its lint),
``render env lint``, ``render env seal`` and ``render env export`` (``robot_env.main``: a robot environment package
checked, and written as a benchmark's own files, on this host)
and ``render --version``; every other word goes to ``main``, the remote client above. No verb is named ``serve``,
``setup``, ``key``, ``ale`` or ``env``, nor ``world_pack`` or ``world_fetch``. Each is imported only when named, so the client stays
standard-library only.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Mapping, Sequence, TextIO

from .protocol import RenderRefusal
from .verbs import Verb, split_args

#: Longer than any hold the engine offers (a call wait's longest), so a wait is never cut short here.
TIMEOUT_S = 300.0


class Unanswered(Exception):
    """The engine did not answer with JSON; the message names no link and no key."""


def _send(url: str, key: str, method: str, path: str, query: Mapping[str, str], body: Any) -> tuple[int, Any]:
    address = url + path + ("?" + urllib.parse.urlencode(query) if query else "")
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json"}
    data = None
    if method == "POST":
        data = b"" if body is None else json.dumps(body).encode()
        if body is not None:
            headers["Content-Type"] = "application/json"
    request = urllib.request.Request(address, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:  # noqa: S310 - the engine's address
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read()
    except (urllib.error.URLError, OSError) as error:
        reason = getattr(error, "reason", None) or type(error).__name__
        raise Unanswered(f"the engine did not answer ({reason})") from None
    try:
        return status, json.loads(raw)
    except ValueError:
        raise Unanswered(f"the engine answered HTTP {status} with no JSON") from None


def _row(entry: Mapping[str, Any]) -> Verb:
    return Verb(entry["name"], entry["method"], entry["path"], entry["input"], entry["output"], entry["description"],
                entry["grant"], entry["state"], query=tuple(entry["query"]))


def _command(name: str) -> str:
    return name.replace("_", " ", 1)


def _value(schema: Mapping[str, Any] | None, text: str) -> Any:
    if (schema or {}).get("type") == "string":
        return text
    try:
        return json.loads(text)
    except ValueError:
        return text


def _help(row: Verb) -> str:
    properties, required = row.input.get("properties") or {}, set(row.input.get("required") or ())
    width = max([len(name) for name in properties] + [4]) + 2
    lines = [f"render {_command(row.name)}   ({row.method} {row.path}, grant {row.grant})", "", row.description, "",
             "Arguments:"]
    for name, schema in properties.items():
        kind = schema.get("type", "any")
        kind = "/".join(kind) if isinstance(kind, list) else kind
        lines.append(f"  --{name.ljust(width)}{kind}{', required' if name in required else ''}")
    lines.append(f"  --{'json'.ljust(width)}every argument as one JSON object, inline or @file")
    return "\n".join(lines)


def _arguments(row: Verb, words: Sequence[str]) -> Any:
    """The flat object the words give; ``ValueError`` names a command line that cannot be sent."""
    properties = row.input.get("properties") or {}
    whole: Any = None
    named: dict[str, Any] = {}
    for index in range(0, len(words), 2):
        flag = words[index]
        if not flag.startswith("--") or len(flag) == 2:
            raise ValueError(f"{flag} is not --name")
        if index + 1 == len(words):
            raise ValueError(f"{flag} needs a value")
        name, text = flag[2:], words[index + 1]
        if name == "json":
            if text.startswith("@"):
                try:
                    with open(text[1:], encoding="utf-8") as handle:
                        text = handle.read()
                except OSError as error:
                    raise ValueError(f"--json cannot read {text[1:]} ({error.strerror})") from None
            try:
                whole = json.loads(text)
            except ValueError:
                raise ValueError("--json is not JSON") from None
        else:
            named[name] = _value(properties.get(name), text)
    if whole is None:
        return named
    return {**whole, **named} if isinstance(whole, dict) else whole


def _print(out: TextIO, doc: Any) -> None:
    out.write(json.dumps(doc, indent=2) + "\n")


def main(argv: Sequence[str], env: Mapping[str, str] | None = None, out: TextIO | None = None,
         err: TextIO | None = None) -> int:
    env = os.environ if env is None else env
    out, err = out or sys.stdout, err or sys.stderr
    url, key = (env.get("RENDER_URL") or "").rstrip("/"), env.get("RENDER_KEY") or ""
    if not url or not key:
        err.write("render: set RENDER_URL to the engine's address and RENDER_KEY to your key\n")
        return 2
    if not url.startswith(("https://", "http://")):
        err.write("render: RENDER_URL is an http or https address\n")
        return 2
    try:
        status, listing = _send(url, key, "GET", "/render/verbs", {}, None)
        if status >= 400:
            _print(out, listing)
            return 2
        rows = {entry["name"]: _row(entry) for entry in listing["verbs"]}
        words = list(argv)
        if not words or words == ["--help"]:
            out.write("render <noun> <verb> [--name value ...] [--json @file]   (--help after one for its words)\n\n")
            width = max(len(_command(name)) for name in rows) + 2
            for name, row in rows.items():
                out.write(f"  {_command(name).ljust(width)}{row.description.split('. ')[0].rstrip('.')}.\n")
            return 0
        if len(words) >= 2 and f"{words[0]}_{words[1]}" in rows:
            row, words = rows[f"{words[0]}_{words[1]}"], words[2:]
        elif words[0] in rows:
            row, words = rows[words[0]], words[1:]
        else:
            err.write(f"render: there is no command {' '.join(words[:2])}; render --help lists them\n")
            return 2
        if words == ["--help"]:
            out.write(_help(row) + "\n")
            return 0
        try:
            flat = _arguments(row, words)
        except ValueError as fault:
            err.write(f"render: {fault}\n")
            return 2
        try:
            path_args, query_args, body = split_args(row, flat)
        except RenderRefusal as refusal:
            _print(out, {"error": refusal.doc()})
            return 2
        path = row.path.format(**{name: urllib.parse.quote(value, safe="") for name, value in path_args.items()})
        status, answer = _send(url, key, row.method, path, query_args, body)
    except Unanswered as fault:
        err.write(f"render: {fault}\n")
        return 3
    _print(out, answer)
    return 0 if status < 400 else 2


#: The commands that run on this host instead of calling an engine.
LOCAL = ("serve", "setup", "key", "ale", "env")
#: The ``world`` commands that run on this host (``download.main``); every other ``world`` word is a verb.
LOCAL_WORLD = ("pack", "fetch")


def _version() -> str:
    from importlib import metadata  # noqa: PLC0415

    for dist in ("render-box-engine", "render-box"):
        try:
            return metadata.version(dist)
        except metadata.PackageNotFoundError:
            continue
    return "unknown"


def _key(out: TextIO, err: TextIO) -> int:
    """``render key``: the first key of this host's ``tenants.json`` (the data folder's), the one ``render serve`` wrote."""
    from . import toolchain  # noqa: PLC0415

    path = toolchain.data_dir(os.environ) / "tenants.json"
    try:
        key = next(iter(json.loads(path.read_text())))
    except (OSError, ValueError, StopIteration):
        err.write(f"render: no key in {path}: run render serve once to write it\n")
        return 1
    out.write(f"{key}\n")
    return 0


def entry(argv: Sequence[str] | None = None) -> int:
    """The ``render`` console script: ``render serve``, ``render setup``, ``render key``, ``render world pack``,
    ``render world fetch``, ``render ale``, ``render env``, ``render --version``, else the remote client (``main``)."""
    words = list(sys.argv[1:] if argv is None else argv)
    if words == ["--version"]:
        sys.stdout.write(f"render {_version()}\n")
        return 0
    if words == ["key"]:
        return _key(sys.stdout, sys.stderr)
    if words and words[0] == "serve":
        from . import serve  # noqa: PLC0415 - only the server loads aiohttp

        return serve.main(words[1:])
    if words and words[0] == "setup":
        from . import toolchain  # noqa: PLC0415

        return toolchain.main(words[1:])
    if words and words[0] == "ale":
        from . import ale  # noqa: PLC0415

        return ale.main(words[1:])
    if words and words[0] == "env":
        from . import robot_env  # noqa: PLC0415

        return robot_env.main(words[1:])
    if words[:1] == ["world"] and words[1:2] and words[1] in LOCAL_WORLD:
        from . import download  # noqa: PLC0415

        return download.main(words[1:])
    return main(words)


if __name__ == "__main__":
    sys.exit(entry())
