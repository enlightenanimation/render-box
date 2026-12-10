#!/usr/bin/env python3
"""Exercise a running Render Box over HTTP, MCP and, when supplied, the CLI.

The driver uses the standard library and reuses the first-render HTTP client and PNG reader.

Modes:

    passlist.py walk    [--out out] [--frames 2400] [--fixture fixture.blend] [--exec CMD --data DIR] [--restart CMD]
                        [--cli CMD] [--setup-json setup.json] [--expect-isolation user]
    passlist.py export  --world <id> --out bundle.rwb [--print-link]
    passlist.py import  --bundle bundle.rwb [--out out/import] [--load-each] [--exec CMD --data DIR]
    passlist.py compare --a outA --b outB [--out out/compare]

The engine and the keys come from the environment, never a file or an argument: ``RENDER_URL``, ``RENDER_KEY`` (tenant
T1) and ``RENDER_KEY_2`` (tenant T2, optional: without it every two-tenant row is not testable), with
``RENDER_SCOPE`` and ``RENDER_SCOPE_2`` naming each key's scope when it is not the default one. No key is printed or
written.

``walk`` writes ``<out>/report.json`` (one row per pass-list line: ``pass``, ``fail`` or ``not testable`` with the
reason, the world, call and session ids, and every number measured), ``<out>/summary.md``, ``<out>/answers/`` (the
engine's answers the rows judged, for ``compare``), ``<out>/worlds.json`` (the worlds the walk made; ``transfer`` is
the one to export) and ``<out>/files/`` (every downloaded output, with ``SHA256SUMS``). Rows that need the engine's
host (a data folder listing, a killed worker, a killed engine) run only with ``--exec`` (a command prefix that runs a
shell command beside the engine, such as ``docker exec eng``), ``--data`` (the engine's data folder as that command
sees it) and ``--restart`` (a command that kills the engine hard and starts it again on the same data folder, then
returns). Without them those rows are not testable, with that reason; against a hosted engine they always are.

``export`` writes the world's bundle and checks its bytes against the export answer. ``import`` puts a bundle to an
upload slot, imports it and compares the new world's history and every file hash with the bundle's own manifest, so a
world goes A to B and back as a file. ``compare`` judges the rows that need two engines' answers side by side (the verb
tables, the shape of the step 1 answers, the same renders on both).

Exit 0 only when no row failed.
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import math
import os
import re
import shlex
import subprocess
import sys
import tarfile
import threading
import time
import traceback
import urllib.parse
import zlib
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent

#: The Blender code the session checks send as ``exec``: it uses Blender's Python API, so it is GPL-3.0-or-later and
#: lives in render-box-blender beside ``passlist_scene.py`` (``render/blender_files.py engine`` puts both here).
EXEC_FILE = HERE / "passlist_exec.json"


def blender_exec(name: str, **values: float) -> str:
    """One of ``passlist_exec.json``'s snippets with its numbers filled in."""
    if not EXEC_FILE.is_file():
        raise SystemExit(f"{EXEC_FILE.name} is not here: run python3 render/blender_files.py engine first")
    return json.loads(EXEC_FILE.read_text(encoding="utf-8"))[name].format(**values)
sys.path.insert(0, str(HERE))
from first_render import Engine, Fail, read_png, redact_signed_links, sha256, write_json_receipt, write_lf  # noqa: E402

RENDER_DIR = HERE.parent
RUN = time.strftime("%Y%m%d%H%M%S", time.gmtime()) + os.urandom(3).hex()
WORLD_ID_RE = re.compile(r"^w_[0-9a-f]{20}$")
FRAME_RE = re.compile(r"frame_(\d+)\.(?:png|exr)$")
MAX_ITEMS, FRAME_CHUNK, ITEM_MAX_FRAMES = 64, 24, 48
PSNR_MIN = 45.0


class NotTestable(Exception):
    """The row cannot be judged here; the message says why."""


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


#: How long a call resumed after a restart may go with no item settling before the walk calls it stuck.
STALL_S = 900


def settled_items(rec: dict[str, Any]) -> int:
    """How many of a call's items have settled (a call without items counts its frames)."""
    items = rec.get("items") or []
    return sum(1 for it in items if it.get("state") not in ("queued", "running")) if items else len(frames_of(rec))


def code_of(doc: Any) -> str | None:
    return (doc.get("error") or {}).get("code") if isinstance(doc, dict) else None


def placed(session: dict[str, Any]) -> tuple[str | None, dict[str, Any]]:
    """A session record's host name and slot ``{index, memory_gib}``: the engine writes both in its ``worker`` block
    (dispatcher.py, "Hosts and slots"), not at the record's top level."""
    worker = session.get("worker") or {}
    return worker.get("host"), worker.get("slot") or {}


def write_png(width: int, height: int, rgb: tuple[int, int, int]) -> bytes:
    """A plain one-colour 8-bit RGB PNG."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return len(data).to_bytes(4, "big") + kind + data + zlib.crc32(kind + data).to_bytes(4, "big")
    row = b"\x00" + bytes(rgb) * width
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", width.to_bytes(4, "big") + height.to_bytes(4, "big") + b"\x08\x02\x00\x00\x00")
            + chunk(b"IDAT", zlib.compress(row * height, 9)) + chunk(b"IEND", b""))


def psnr(a: bytes, b: bytes) -> float:
    """PSNR in dB of two PNGs of one size over their RGB values; inf when equal."""
    wa, ha, ra = read_png(a)
    wb, hb, rb = read_png(b)
    if (wa, ha) != (wb, hb):
        raise Fail(f"the frames differ in size: {wa}x{ha} and {wb}x{hb}")
    total = 0
    for x, y in zip(ra, rb):
        total += sum((p - q) * (p - q) for p, q in zip(x, y))
    if total == 0:
        return math.inf
    return 10 * math.log10(255 * 255 / (total / (wa * ha * 3)))


def mean_rgb(png: bytes, lower_half: bool = False) -> list[int]:
    width, height, rows = read_png(png)
    rows = rows[height // 2:] if lower_half else rows
    total, n = [0, 0, 0], 0
    for row in rows:
        for i in range(0, len(row), 3):
            total[0] += row[i]
            total[1] += row[i + 1]
            total[2] += row[i + 2]
            n += 1
    return [round(t / max(n, 1)) for t in total]


def outputs_of(rec: dict[str, Any]) -> list[dict[str, Any]]:
    """Every output of a call, its own and its items', each once."""
    seen, out = set(), []
    for o in list(rec.get("outputs") or []) + [o for it in rec.get("items") or [] for o in it.get("outputs") or []]:
        key = (o.get("path"), o.get("sha256"))
        if key not in seen:
            seen.add(key)
            out.append(o)
    return out


def frames_of(rec: dict[str, Any]) -> dict[int, list[dict[str, Any]]]:
    found: dict[int, list[dict[str, Any]]] = {}
    for o in outputs_of(rec):
        m = FRAME_RE.search(str(o.get("path", "")))
        if m:
            found.setdefault(int(m.group(1)), []).append(o)
    return found


def file_rows(version_doc: dict[str, Any]) -> list[tuple[str, str, int]]:
    return sorted((f["path"], f["sha256"], int(f["bytes"])) for f in version_doc.get("files") or [])


# -- one key, one scope -----------------------------------------------------------------------------------------------

class Client:
    def __init__(self, url: str, key: str, scope: str | None, label: str) -> None:
        self.e, self.scope, self.label = Engine(url, key), scope or None, label

    def _q(self, **extra: Any) -> str:
        pairs = {k: v for k, v in {"scope": self.scope, **extra}.items() if v is not None}
        return ("?" + urllib.parse.urlencode(pairs)) if pairs else ""

    def _b(self, doc: dict[str, Any]) -> dict[str, Any]:
        return {**doc, **({"scope": self.scope} if self.scope else {})}

    def get(self, path: str, **q: Any) -> tuple[int, Any]:
        return self.e.json("GET", path + self._q(**q))

    def post(self, path: str, doc: dict[str, Any] | None = None, **q: Any) -> tuple[int, Any]:
        """A body route: ``scope`` goes in the body (``doc`` given) or the query (no body)."""
        if doc is None:
            return self.e.json("POST", path + self._q(**q))
        return self.e.json("POST", path + (("?" + urllib.parse.urlencode(q)) if q else ""), self._b(doc))

    def download(self, url: str) -> bytes:
        status, body = self.e.raw("GET", url, key="", timeout=900)
        if status != 200:
            raise Fail(f"downloading a signed link answered {status}")
        return body

    def upload(self, name: str, data: bytes) -> dict[str, Any]:
        status, doc = self.post("/render/uploads", {"files": [{"name": name, "sha256": sha256(data), "bytes": len(data)}]})
        if status != 200 or not doc.get("uploads"):
            raise Fail(f"{self.label}: POST /render/uploads answered {status}: {json.dumps(doc)[:200]}")
        slot = doc["uploads"][0]
        if not slot.get("present"):
            put, body = self.e.raw("PUT", slot["upload_url"], body=data, key="", headers={"x-ms-blob-type": "BlockBlob"}, timeout=900)
            if put >= 300:
                raise Fail(f"{self.label}: putting {name} answered {put}: {body[:200].decode('utf-8', 'replace')}")
        return {"name": name, "url": slot["url"], "sha256": sha256(data), "bytes": len(data)}

    # worlds
    def create(self, **doc: Any) -> tuple[int, Any]:
        return self.post("/render/worlds", {k: v for k, v in doc.items() if v is not None})

    def change(self, wid: str, **doc: Any) -> tuple[int, Any]:
        return self.post(f"/render/worlds/{wid}/files", {k: v for k, v in doc.items() if v is not None})

    def history(self, wid: str) -> tuple[int, Any]:
        return self.get(f"/render/worlds/{wid}")

    def version(self, wid: str, version: Any) -> tuple[int, Any]:
        return self.get(f"/render/worlds/{wid}/versions/{version}")

    def events(self, wid: str, since: Any = None) -> tuple[int, Any]:
        return self.get(f"/render/worlds/{wid}/events", since=since)

    def delete(self, wid: str, **doc: Any) -> tuple[int, Any]:
        return self.post(f"/render/worlds/{wid}/delete", {k: v for k, v in doc.items() if v is not None})

    def export(self, wid: str) -> tuple[int, Any]:
        return self.post(f"/render/worlds/{wid}/export", {})

    def import_bundle(self, url: str, nbytes: int) -> tuple[int, Any]:
        return self.post("/render/worlds/import", {"bundle": {"url": url, "bytes": nbytes}})

    # calls
    def start(self, body: dict[str, Any]) -> tuple[int, Any]:
        return self.post("/render/calls", body)

    def call_get(self, cid: str) -> dict[str, Any]:
        return self.get(f"/render/calls/{cid}")[1]

    def cancel(self, cid: str) -> tuple[int, Any]:
        return self.post(f"/render/calls/{cid}/cancel")

    def wait(self, rec: dict[str, Any], timeout_s: float) -> dict[str, Any]:
        deadline = time.time() + timeout_s
        while rec.get("state") in ("queued", "running") and time.time() < deadline:
            status, got = self.post(f"/render/calls/{rec['call_id']}/wait", seconds=45)
            if status == 200 and isinstance(got, dict) and "call_id" in got:
                rec = got
            else:
                time.sleep(5)
        return rec

    def run(self, body: dict[str, Any], timeout_s: float = 1800) -> dict[str, Any]:
        status, rec = self.start(body)
        if status >= 300 or "call_id" not in rec:
            raise Fail(f"{self.label}: {body['op']} was refused ({status}): {json.dumps(rec)[:300]}")
        return self.wait(rec, timeout_s)

    # sessions
    def session_open(self, body: dict[str, Any]) -> tuple[int, Any]:
        return self.post("/render/sessions", body)

    def session_get(self, sid: str) -> dict[str, Any]:
        return self.get(f"/render/sessions/{sid}")[1]

    def session_ready(self, sid: str, timeout_s: float = 420) -> dict[str, Any]:
        deadline, rec = time.time() + timeout_s, {}
        while time.time() < deadline:
            rec = self.session_get(sid)
            if rec.get("state") not in ("opening", "starting", "queued", "loading", None):
                return rec
            time.sleep(3)
        return rec

    def session_call(self, sid: str, body: dict[str, Any]) -> tuple[int, Any]:
        return self.e.json("POST", f"/render/sessions/{sid}/calls" + self._q(), body)

    def session_close(self, sid: str) -> tuple[int, Any]:
        return self.post(f"/render/sessions/{sid}/close")

    # MCP
    def mcp(self, method: str, params: dict[str, Any] | None = None) -> Any:
        status, doc = self.e.json("POST", "/render/mcp", {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}})
        if status != 200 or "result" not in doc:
            raise Fail(f"MCP {method} answered {status}: {json.dumps(doc)[:300]}")
        return doc["result"]

    def tool(self, name: str, arguments: dict[str, Any]) -> tuple[bool, Any]:
        result = self.mcp("tools/call", {"name": name, "arguments": self._b(arguments)})
        text = (result.get("content") or [{}])[0].get("text", "null")
        try:
            doc = json.loads(text)
        except ValueError:
            doc = {"text": text}
        return bool(result.get("isError")), doc


# -- the walk ---------------------------------------------------------------------------------------------------------

class Walk:
    def __init__(self, args: argparse.Namespace, t1: Client, t2: Client | None) -> None:
        self.a, self.t1, self.t2 = args, t1, t2
        self.out = Path(args.out)
        self.rows: list[dict[str, Any]] = []
        self.files: dict[str, str] = {}
        self.worlds: dict[str, Any] = {}
        self.ops: dict[str, dict[str, Any]] = {}
        self.verbs: dict[str, dict[str, Any]] = {}
        self.host: dict[str, Any] = {}
        self.health: dict[str, Any] = {}
        self.sessions: list[tuple[Client, str]] = []
        self.scene: dict[str, Any] = {}
        self.restarted_at: float | None = None
        self.n = 0

    # recording -------------------------------------------------------------------------------------------------------
    def row(self, rid: str, step: str, case: str, fn: Callable[[], tuple[str, dict[str, Any], dict[str, Any]]]) -> None:
        started = time.time()
        try:
            detail, ids, numbers = fn()
            result = "pass"
        except NotTestable as why:
            result, detail, ids, numbers = "not testable", str(why), {}, {}
        except Fail as failure:
            result, detail, ids, numbers = "fail", str(failure), getattr(failure, "ids", {}), getattr(failure, "numbers", {})
        except Exception as error:  # a row that crashes is a failed row, with where
            tail = traceback.format_exc().strip().splitlines()[-1]
            result, detail, ids, numbers = "fail", f"{type(error).__name__} while running the row: {tail[:300]}", {}, {}
        detail = redact_signed_links(detail)
        numbers = {**numbers, "row_s": round(time.time() - started, 1)}
        self.rows.append({"id": rid, "step": step, "case": case, "result": result, "detail": detail, "ids": ids, "numbers": numbers})
        print(f"{result.upper():13} {rid} {case}: {detail[:300]}", flush=True)
        self.write_report()

    def fail(self, message: str, ids: dict[str, Any] | None = None, numbers: dict[str, Any] | None = None) -> Fail:
        failure = Fail(message)
        failure.ids, failure.numbers = ids or {}, numbers or {}  # type: ignore[attr-defined]
        return failure

    def answer(self, name: str, doc: Any) -> None:
        folder = self.out / "answers"
        folder.mkdir(parents=True, exist_ok=True)
        write_json_receipt(folder / f"{name}.json", doc, sort_keys=True)

    def save(self, rel: str, data: bytes) -> str:
        path = self.out / "files" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files[rel] = sha256(data)
        return rel

    def take(self, client: Client, output: dict[str, Any], rel: str) -> bytes:
        data = client.download(output["url"])
        if sha256(data) != output.get("sha256"):
            raise Fail(f"{output.get('path')}: the downloaded bytes' sha256 differs from the record's")
        self.save(rel, data)
        return data

    # preconditions ---------------------------------------------------------------------------------------------------
    def need_verbs(self, *names: str) -> None:
        missing = [n for n in names if n not in self.verbs]
        if missing:
            raise NotTestable(f"the engine offers no {', '.join(missing)} (GET /render/verbs)")

    def session_hosts_shared(self) -> tuple[str, bool]:
        """The tier blender sessions run on and its declared promise (``/health``'s ``shared_hosts``, from
        ``tiers/base.py``'s ``holds_slots``): True when sessions of one key share a host in slots held to their memory,
        False when each session has a host of its own with no memory limit."""
        tier = (self.ops.get("blender.preview") or {}).get("tier")
        shared = (self.health.get("shared_hosts") or {}).get(tier)
        if not isinstance(shared, bool):
            raise Fail(f"/health states no shared_hosts for tier {tier}, the session tier's promise")
        return tier, shared

    def need_t2(self) -> Client:
        if self.t2 is None:
            raise NotTestable("no second key: RENDER_KEY_2 is not set")
        return self.t2

    def need_host(self) -> None:
        if not (self.a.exec and self.a.data):
            raise NotTestable("needs the engine's host: --exec and --data are not given (a hosted engine never is)")

    def need_scene(self) -> dict[str, Any]:
        if not self.scene.get("blend"):
            raise NotTestable("needs the fixture .blend (--fixture): a scene session loads a .blend")
        return self.scene

    def op_version(self, name: str) -> int:
        row = self.ops.get(name)
        if row is None:
            raise NotTestable(f"{name} is not in the engine's table")
        if row.get("unavailable") or not row.get("available", True):
            raise NotTestable(f"{name} is listed unavailable: {json.dumps(row.get('unavailable'))[:240]}")
        return int(row["version"])

    def sh(self, command: str, timeout: int = 600) -> tuple[int, str]:
        self.need_host()
        argv = shlex.split(self.a.exec) + ["sh", "-c", command]
        done = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        return done.returncode, (done.stdout + done.stderr).strip()

    def du_k(self, rel: str) -> int:
        rc, out = self.sh(f"du -sk {shlex.quote(self.a.data.rstrip('/') + '/' + rel)} 2>/dev/null | cut -f1")
        return int(out.split()[0]) if rc == 0 and out.split() and out.split()[0].isdigit() else -1

    def key(self, tag: str) -> str:
        self.n += 1
        return f"pl-{RUN}-{tag}-{self.n}"[:128]

    def call_body(self, op: str, params: dict[str, Any], tag: str, *, world: dict[str, Any] | None = None,
                  inputs: list[dict[str, Any]] | None = None, items: list[dict[str, Any]] | None = None,
                  limits: dict[str, Any] | None = None) -> dict[str, Any]:
        body: dict[str, Any] = {"schema": "render.call.v2", "op": op, "op_version": self.op_version(op),
                                "idempotency_key": self.key(tag), "params": params, "tag": f"pl-{RUN}"[:63]}
        for name, value in (("world", world), ("inputs", inputs), ("items", items), ("limits", limits)):
            if value is not None:
                body[name] = value
        return body

    def ffmpeg_tiny(self, world: dict[str, Any], tag: str, client: Client | None = None) -> dict[str, Any]:
        """One cheap call that loads a world version (each file checked against its hash on load) and writes one PNG."""
        client = client or self.t1
        body = self.call_body("ffmpeg.run", {"args": ["-f", "lavfi", "-i", "color=c=black:s=16x16:d=0.04", "-frames:v", "1",
                                                      "out/one.png"]}, tag, world=world)
        return client.run(body, 900)

    # the scene world -------------------------------------------------------------------------------------------------
    def make_scene(self) -> None:
        """The fixture world: scene.blend (or scene.py in script mode), tex.png (red) and notes.txt."""
        tex = write_png(8, 8, (220, 30, 30))
        files: list[dict[str, Any]] = [{"path": "tex.png", "content_base64": b64(tex)},
                                       {"path": "notes.txt", "content_base64": b64(b"pass list fixture\n")}]
        if self.a.fixture:
            blend = Path(self.a.fixture).read_bytes()
            slot = self.t1.upload("scene.blend", blend)
            files.append({"path": "scene.blend", "url": slot["url"], "sha256": slot["sha256"], "bytes": slot["bytes"]})
            self.scene = {"blend": "scene.blend", "fixture_sha256": sha256(blend), "fixture_bytes": len(blend), "mode": "blend"}
        else:
            script = (HERE / "passlist_scene.py").read_bytes()
            files.append({"path": "scene.py", "content_base64": b64(script)})
            self.scene = {"script": "scene.py", "fixture_sha256": sha256(script), "mode": "script"}
        status, made = self.t1.create(files=files, actor="passlist")
        if status >= 300 or "world" not in made:
            raise Fail(f"creating the fixture world answered {status}: {json.dumps(made)[:300]}")
        self.scene.update({"world": made["world"], "version": made["version"], "tex_red_sha256": sha256(tex)})
        self.worlds["scene"] = made["world"]

    def scene_params(self, first: int, last: int) -> dict[str, Any]:
        source = {"blend": self.scene["blend"]} if self.scene.get("blend") else {"script": self.scene["script"]}
        return {**source, "frame_start": first, "frame_end": last, "samples": 8, "resolution_x": 640, "resolution_y": 360}

    def long_items(self, frames: int) -> list[dict[str, int]] | None:
        """None when the engine splits the range itself; else the items, each at most 48 frames, at most 64."""
        if frames <= FRAME_CHUNK * MAX_ITEMS:
            return None
        size = math.ceil(frames / MAX_ITEMS)
        if size > ITEM_MAX_FRAMES:
            raise Fail(f"{frames} frames do not fit one call: at most {MAX_ITEMS} items of {ITEM_MAX_FRAMES} frames")
        return [{"frame_start": s, "frame_end": min(frames, s + size - 1)} for s in range(1, frames + 1, size)]

    # setup -------------------------------------------------------------------------------------------------------------
    def setup(self) -> None:
        def health() -> tuple[str, dict, dict]:
            started, last = time.time(), "no answer"
            while time.time() - started < self.a.wait:
                try:
                    status, doc = self.t1.e.json("GET", "/health", key="")
                    if status == 200:
                        self.host, self.health = doc.get("host") or {}, doc
                        self.answer("health", doc)
                        return f"/health answered: host {json.dumps(self.host)[:200]}", {}, {"health_s": round(time.time() - started, 1)}
                    last = f"status {status}"
                except OSError as error:
                    last = type(error).__name__
                time.sleep(2)
            raise SystemExit(f"FAIL /health did not answer in {self.a.wait} s ({last})")

        def verbs() -> tuple[str, dict, dict]:
            status, doc = self.t1.get("/render/verbs")
            if status != 200:
                raise Fail(f"GET /render/verbs answered {status}")
            self.verbs = {v["name"]: v for v in doc.get("verbs", [])}
            self.answer("verbs", doc)
            problems = []
            if doc.get("contract") != 2:
                problems.append(f"contract is {doc.get('contract')}, not 2")
            shipped = RENDER_DIR / "VERBS.json"
            if shipped.exists():
                want = json.loads(shipped.read_text())
                got = [(v["name"], v.get("method"), v.get("path"), v.get("grant")) for v in doc.get("verbs", [])]
                exp = [(v["name"], v.get("method"), v.get("path"), v.get("grant")) for v in want.get("verbs", [])]
                if got != exp:
                    extra = sorted({g[0] for g in got} ^ {e[0] for e in exp})
                    problems.append(f"the verb table differs from VERBS.json beside this script (names not on both: {extra})")
            if problems:
                raise self.fail("; ".join(problems), numbers={"verbs": len(self.verbs)})
            return f"{len(self.verbs)} verbs, contract 2, equal to VERBS.json beside this script (names, methods, routes, grants)", {}, {"verbs": len(self.verbs)}

        def ops_list() -> tuple[str, dict, dict]:
            status, doc = self.t1.get("/render/ops")
            if status != 200 or not doc.get("ops"):
                raise SystemExit(f"FAIL GET /render/ops answered {status}")
            self.ops = {r["name"]: r for r in doc["ops"]}
            self.host = doc.get("host") or self.host
            self.answer("ops", doc)
            down = {n: r.get("unavailable") for n, r in self.ops.items() if r.get("unavailable") or not r.get("available", True)}
            reasonless = sorted(n for n, why in down.items() if not why)
            numbers = {"ops": len(self.ops), "unavailable": len(down)}
            if reasonless:
                raise self.fail(f"unavailable without a reason: {reasonless}", numbers=numbers)
            note = "every unavailable op names its reason"
            if self.a.setup_json:
                setup = json.loads(Path(self.a.setup_json).read_text())
                listed = {x if isinstance(x, str) else (x.get("op") or x.get("name")) for x in (setup.get("ops") or {}).get("unavailable", [])}
                if listed != set(down):
                    raise self.fail(f"render setup lists {sorted(listed - set(down))} unavailable that the engine does not, and the engine "
                               f"{sorted(set(down) - listed)} that setup does not", numbers=numbers)
                note += "; the list equals render setup --json's"
            else:
                note += "; render setup --json was not given, so the one-source match is unjudged here"
            return f"{len(self.ops)} ops, {len(down)} unavailable ({', '.join(sorted(down))[:300]}); {note}", {}, numbers

        def fixture() -> tuple[str, dict, dict]:
            self.make_scene()
            return (f"fixture world made in {self.scene['mode']} mode; fixture sha256 {self.scene['fixture_sha256']}",
                    {"world": self.scene["world"]}, {"fixture_bytes": self.scene.get("fixture_bytes")})

        self.row("S.health", "setup", "health", health)
        self.row("S.verbs", "setup", "render verb list", verbs)
        self.row("S.ops", "setup", "render ops list", ops_list)
        self.row("S.fixture", "setup", "fixture scene uploaded once", fixture)

    # step 1 ------------------------------------------------------------------------------------------------------------
    def step1(self) -> None:
        t1 = self.t1

        def small() -> tuple[str, dict, dict]:
            self.need_verbs("world_create", "world_change", "world_history", "world_version")
            status, v0 = t1.create(files=[{"path": "a.txt", "content_base64": b64(b"alpha\n")},
                                          {"path": "b.txt", "content_base64": b64(b"bravo\n")}], actor="passlist")
            if status >= 300:
                raise Fail(f"world create answered {status}: {json.dumps(v0)[:200]}")
            w = v0["world"]
            self.worlds["small"] = w
            ids = {"world": w}
            # Version 1 is written as text ({path, content}); head below holds its UTF-8 bytes at their hash.
            _, v1 = t1.change(w, if_version=0, write=[{"path": "a.txt", "content": "alpha two\n"}])
            _, v2 = t1.change(w, if_version=1, move=[{"from": "b.txt", "to": "dir/b.txt"}])
            moved_status, moved = t1.change(w, if_version=0, write=[{"path": "a.txt", "content_base64": b64(b"stale\n")}])
            _, hist = t1.history(w)
            versions = [v.get("version") for v in hist.get("versions", [])]
            whole = {n: t1.version(w, n)[1] for n in (0, "head")}
            self.answer("step1-small", {"create": v0, "v1": v1, "v2": v2, "moved": moved, "history": hist, "v0": whole[0], "head": whole["head"]})
            problems = []
            if not WORLD_ID_RE.match(w):
                problems.append(f"the id {w!r} is not w_ plus 20 hex")
            if versions != [0, 1, 2]:
                problems.append(f"the versions are {versions}, not [0, 1, 2]")
            err = moved.get("error") or {}
            if moved_status != 409 or err.get("code") != "WORLD_MOVED" or "head" not in json.dumps(moved) or "a.txt" not in json.dumps(moved):
                problems.append(f"the stale change answered {moved_status} {json.dumps(moved)[:200]}, not WORLD_MOVED with head and paths [a.txt]")
            if file_rows(whole["head"]) != [("a.txt", sha256(b"alpha two\n"), 10), ("dir/b.txt", sha256(b"bravo\n"), 6)]:
                problems.append(f"head lists {file_rows(whole['head'])}")
            got0 = {f["path"]: sha256(t1.download(f["url"])) for f in whole[0].get("files", [])}
            if got0 != {"a.txt": sha256(b"alpha\n"), "b.txt": sha256(b"bravo\n")}:
                problems.append(f"version 0's links downloaded {got0}")
            if problems:
                raise self.fail("; ".join(problems), ids)
            return "id shape right; versions 0, 1, 2 each whole; the stale change is WORLD_MOVED naming head and a.txt; version 0 downloads byte for byte", ids, {"versions": 3}

        def fork() -> tuple[str, dict, dict]:
            w = self.worlds.get("small") or self.skip_without("small")
            before = self.du_k("worlds") if self.a.exec and self.a.data else None
            _, head_before = t1.history(w)
            status, f0 = t1.create(fork={"world": w, "version": 1})
            if status >= 300:
                raise Fail(f"the fork answered {status}: {json.dumps(f0)[:200]}")
            fw = f0["world"]
            self.worlds["fork"] = fw
            _, src1 = t1.version(w, 1)
            _, head_after = t1.history(w)
            after = self.du_k("worlds") if before is not None else None
            self.answer("step1-fork", {"fork_v0": f0, "source_v1": src1})
            ids = {"world": w, "fork": fw}
            numbers = {"du_worlds_k_before": before, "du_worlds_k_after": after}
            if file_rows(f0) != file_rows(src1) and file_rows(t1.version(fw, 0)[1]) != file_rows(src1):
                raise self.fail("the fork's version 0 hashes differ from the source's version 1", ids, numbers)
            if head_before.get("head") != head_after.get("head"):
                raise self.fail(f"the source's head moved: {head_before.get('head')} -> {head_after.get('head')}", ids, numbers)
            grew = f"; the data folder grew {after - before} KiB" if before is not None and after is not None and before >= 0 else "; data folder size not read (no --exec)"
            return f"the fork's version 0 equals the source's version 1, the source's head stayed{grew}", ids, numbers

        def writers() -> tuple[str, dict, dict]:
            status, v0 = t1.create(files=[{"path": "seed.txt", "content_base64": b64(b"seed\n")}])
            if status >= 300:
                raise Fail(f"world create answered {status}")
            w = v0["world"]
            n = 0
            answers: dict[str, Any] = {}

            def put(name: str, path: str, text: bytes) -> None:
                answers[name] = t1.change(w, if_version=n, write=[{"path": path, "content_base64": b64(text)}])

            threads = [threading.Thread(target=put, args=("a", "a.txt", b"one\n")), threading.Thread(target=put, args=("b", "b.txt", b"two\n"))]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            both = sorted(d.get("version", -1) for s, d in answers.values() if s < 300)
            n = max(both) if both else 0
            same: dict[str, Any] = {}
            threads = [threading.Thread(target=lambda k=k: same.__setitem__(k, t1.change(w, if_version=n, write=[{"path": "a.txt", "content_base64": b64(k.encode())}])))
                       for k in ("x", "y")]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            _, hist = t1.history(w)
            self.answer("step1-writers", {"different": answers, "same": same, "history": hist})
            landed = [d for s, d in same.values() if s < 300]
            refused = [d for s, d in same.values() if code_of(d) == "WORLD_MOVED"]
            ids = {"world": w}
            if both != [1, 2]:
                raise self.fail(f"two writers on different paths landed as {both}, not versions 1 and 2", ids)
            if len(landed) != 1 or len(refused) != 1 or "a.txt" not in json.dumps(refused[0]):
                raise self.fail(f"two writers on a.txt: {len(landed)} landed, refused {json.dumps(refused)[:200]}", ids)
            return "different paths both landed (1, 2); the same path: one landed, the other WORLD_MOVED naming a.txt", ids, {"head": hist.get("head")}

        def tenants() -> tuple[str, dict, dict]:
            t2 = self.need_t2()
            w = self.worlds.get("small") or self.skip_without("small")
            seen = {"t2_history": t2.history(w), "t2_version": t2.version(w, 0), "t2_fork": t2.create(fork={"world": w, "version": 0})}
            other = Client(t1.e.url, t1.e.key or "", (t1.scope or "default") + "-other", "T1 other scope")
            seen["t1_other_scope"] = other.history(w)
            self.answer("step1-tenants", {k: v[1] for k, v in seen.items()})
            bad = {k: f"{s} {code_of(d)}" for k, (s, d) in seen.items() if not (s == 404 and code_of(d) == "WORLD_NOT_FOUND")}
            messages = {d.get("error", {}).get("message", "").replace(w, "<id>") for _, d in seen.values()}
            _, unknown = t1.history("w_" + "0" * 20)
            hint = unknown.get("error", {}).get("message", "").replace("w_" + "0" * 20, "<id>") not in messages
            if bad:
                raise self.fail(f"not WORLD_NOT_FOUND (404): {bad}", {"world": w})
            if hint:
                raise self.fail("the refusal text differs from an unknown id's, which hints that the id exists", {"world": w})
            return "T2's read, version read and fork, and T1 in another scope, all WORLD_NOT_FOUND, worded as an unknown id", {"world": w}, {}

        def delete() -> tuple[str, dict, dict]:
            self.need_verbs("world_delete")
            w = self.worlds.get("small") or self.skip_without("small")
            fw = self.worlds.get("fork") or self.skip_without("fork")
            # a file only the fork lists, so the sweep (8.sweep) has bytes to remove
            only = f"only in the fork {RUN}\n".encode()
            t1.change(fw, write=[{"path": "fork-only.txt", "content_base64": b64(only)}])
            self.worlds["deleted"] = {"world": fw, "only_sha256": sha256(only), "shared_sha256": sha256(b"bravo\n"), "at": time.time()}
            s1, d1 = t1.delete(fw)
            s2, h2 = t1.history(fw)
            _, src1 = t1.version(w, 1)
            ok_src = all(sha256(t1.download(f["url"])) == f["sha256"] for f in src1.get("files", []))
            s3, d3 = t1.delete(fw)
            self.answer("step1-delete", {"delete": d1, "history_after": h2, "repeat": d3})
            ids = {"world": w, "fork": fw}
            problems = []
            if s1 >= 300:
                problems.append(f"delete answered {s1} {json.dumps(d1)[:200]}")
            if not (s2 == 404 and code_of(h2) == "WORLD_NOT_FOUND"):
                problems.append(f"the deleted fork's history answered {s2} {code_of(h2)}")
            if not ok_src:
                problems.append("the source's version 1 no longer downloads every file with its sha256")
            if not (s3 < 300 and d3.get("already") is True):
                problems.append(f"the repeat answered {s3} {json.dumps(d3)[:200]}, not already: true")
            if problems:
                raise self.fail("; ".join(problems), ids)
            return "the fork is WORLD_NOT_FOUND after delete, the source downloads every file, the repeat says already: true (the sweep is row 8.sweep)", ids, {}

        self.row("1.small", "1", "world, versions, guarded change", small)
        self.row("1.fork", "1", "fork copies nothing", fork)
        self.row("1.writers", "1", "two writers", writers)
        self.row("1.tenants", "1", "two tenants", tenants)
        self.row("1.delete", "1", "delete", delete)

    def skip_without(self, name: str) -> str:
        raise NotTestable(f"an earlier row did not make the {name} world")

    # step 2 ------------------------------------------------------------------------------------------------------------
    def bitexact(self, world: dict[str, Any], tag: str, client: Client | None = None) -> dict[str, Any]:
        args = ["-i", "tex.png", "-vf", "scale=64:36", "-flags", "+bitexact", "-fflags", "+bitexact", "out/scaled.png"]
        return (client or self.t1).run(self.call_body("ffmpeg.run", {"args": args}, tag, world=world), 900)

    def step2(self) -> None:
        t1 = self.t1

        def worker() -> tuple[str, dict, dict]:
            w = self.scene.get("world") or self.skip_without("scene")
            version = self.scene["version"]
            recs = [self.bitexact({"id": w, "version": version}, f"worker{k}") for k in (1, 2)]
            for r in recs:
                if r.get("state") != "succeeded":
                    raise self.fail(f"a call ended {r.get('state')}: {json.dumps(r.get('error'))}", {"calls": [x.get("call_id") for x in recs]})
            data = [self.take(t1, outputs_of(r)[0], f"worker/{k}-scaled.png") for k, r in enumerate(recs)]
            workers = [json.dumps(r.get("worker"), sort_keys=True) for r in recs]
            named = [(r.get("world") or {}).get("version") for r in recs]
            ids = {"world": w, "calls": [r["call_id"] for r in recs], "workers": [r.get("worker") for r in recs]}
            if data[0] != data[1]:
                raise self.fail("the two outputs differ", ids)
            if named != [version, version]:
                raise self.fail(f"the records name versions {named}, not {version}", ids)
            fresh = "on two different workers" if workers[0] != workers[1] else "on the same worker record (the engine reused one)"
            return f"byte-equal outputs, both records name version {version}, {fresh}", ids, {}

        def transfer() -> tuple[str, dict, dict]:
            self.need_verbs("world_export", "world_import")
            w = self.worlds.get("small") or self.skip_without("small")
            self.worlds["transfer"] = w
            s, ex = t1.export(w)
            if s >= 300:
                raise Fail(f"export answered {s}: {json.dumps(ex)[:200]}")
            raw = t1.download(ex["url"])
            self.save("transfer/small.rwb", raw)
            manifest, bundle_id = read_bundle(raw)
            s, imp = import_bytes(t1, raw, "transfer.rwb")
            s2, again = import_bytes(t1, raw, "transfer.rwb")
            self.answer("step2-transfer", {"export": ex, "import": imp, "again": again})
            ids = {"world": w, "imported": imp.get("world"), "bundle": ex.get("bundle")}
            if s >= 300:
                raise self.fail(f"import answered {s}: {json.dumps(imp)[:300]}", ids)
            self.worlds["imported"] = imp["world"]
            checked = compare_import(t1, imp, manifest, bundle_id, ex)
            problems = checked["problems"]
            if len(raw) != ex.get("bytes"):
                problems.append(f"the file is {len(raw)} bytes, the answer says {ex.get('bytes')}")
            if (imp.get("imported") or {}).get("already") is not False:
                problems.append(f"the first import says already {json.dumps((imp.get('imported') or {}).get('already'))}")
            if not (s2 < 300 and again.get("world") == imp["world"] and (again.get("imported") or {}).get("already") is True):
                problems.append(f"the repeat answered {s2}, world {again.get('world')}, already {(again.get('imported') or {}).get('already')}")
            numbers = {"bundle_bytes": len(raw), "versions": len(manifest.get("versions", [])), "file_sha256": sha256(raw)}
            if problems:
                raise self.fail("; ".join(problems), ids, numbers)
            return ("export downloaded and read; imported here as a new id with the same content, versions, parents, paths, "
                    "hashes and sizes, each naming its origin; the repeat answered the same world, already: true"), ids, numbers

        def every_byte() -> tuple[str, dict, dict]:
            wi = self.worlds.get("imported") or self.skip_without("imported")
            _, hist = t1.history(wi)
            recs = [self.ffmpeg_tiny({"id": wi, "version": v["version"]}, f"byte{v['version']}") for v in hist.get("versions", [])]
            bad = [(r.get("call_id"), r.get("state"), code_of(r)) for r in recs if r.get("state") != "succeeded"]
            ids = {"world": wi, "calls": [r.get("call_id") for r in recs]}
            if bad or not recs:
                raise self.fail(f"calls that did not succeed: {bad}", ids)
            return f"{len(recs)} calls, one per version of the imported world, all succeeded (each file hash-checked on load)", ids, {"calls": len(recs)}

        def same_render() -> tuple[str, dict, dict]:
            w = self.scene.get("world") or self.skip_without("scene")
            world = {"id": w, "version": self.scene["version"]}
            ff = self.bitexact(world, "same-ffmpeg")
            bl = t1.run(self.call_body("blender.render", self.scene_params(1, 48), "same-blender", world=world), 3 * 3600)
            ids = {"world": w, "ffmpeg_call": ff.get("call_id"), "blender_call": bl.get("call_id"),
                   "images": [ff.get("image_id"), bl.get("image_id")]}
            if ff.get("state") != "succeeded" or bl.get("state") != "succeeded":
                raise self.fail(f"ffmpeg ended {ff.get('state')} {code_of(ff)}, blender ended {bl.get('state')} {json.dumps(bl.get('error'))}", ids)
            self.take(t1, outputs_of(ff)[0], "same/ffmpeg-scaled.png")
            frames = frames_of(bl)
            for n in sorted(frames):
                self.take(t1, frames[n][0], f"same/blender/frame_{n:04d}.png")
            if sorted(frames) != list(range(1, 49)):
                raise self.fail(f"blender wrote frames {sorted(frames)[:5]}..., {len(frames)} of 48", ids)
            return "ffmpeg -bitexact and blender frames 1-48 written and downloaded; side by side with the other engine in compare", ids, {"frames": len(frames)}

        def killed() -> tuple[str, dict, dict]:
            w = self.scene.get("world") or self.skip_without("scene")
            world = {"id": w, "version": self.scene["version"]}
            frames = self.a.frames
            body = self.call_body("blender.render", self.scene_params(1, frames), "cancel", world=world, items=self.long_items(frames))
            s, rec = t1.start(body)
            if s >= 300:
                raise Fail(f"the long call was refused ({s}): {json.dumps(rec)[:300]}")
            first = self.until_outputs(t1, rec["call_id"], 900)
            s, cancelled = t1.cancel(rec["call_id"])
            end = t1.wait(cancelled, 600)
            ids = {"call": rec["call_id"], "world": w}
            numbers = {"outputs_before_cancel": first}
            parts = [f"cancel after {first} outputs: the call ended {end.get('state')}"]
            problems = []
            if end.get("state") != "cancelled":
                problems.append(f"the cancelled call ended {end.get('state')}")
            # A: kill the op's process, then the record must end honestly
            if self.a.exec and self.a.data:
                body2 = self.call_body("blender.render", self.scene_params(1, min(frames, ITEM_MAX_FRAMES)), "kill", world=world)
                s, rec2 = t1.start(body2)
                ids["killed_call"] = rec2.get("call_id")
                self.until_outputs(t1, rec2["call_id"], 900)
                self.sh("pkill -9 -f '[b]lender' ; echo killed")
                end2 = t1.wait(rec2, 1800)
                numbers["killed_attempts"] = end2.get("attempts")
                parts.append(f"a killed worker's call ended {end2.get('state')} {code_of(end2) or ''}".strip())
                if end2.get("state") == "succeeded" and len(frames_of(end2)) != min(frames, ITEM_MAX_FRAMES):
                    problems.append("the killed call says succeeded without every frame")
                elif end2.get("state") == "succeeded":
                    parts.append("(it re-ran and wrote every frame)")
                elif not code_of(end2):
                    problems.append(f"the killed call ended {end2.get('state')} with no error code")
            else:
                parts.append("the worker kill is not testable here (no --exec)")
            _, hist = t1.history(w)
            if hist.get("head") != self.scene["version"]:
                problems.append(f"the world's head moved to {hist.get('head')}")
            if "world_export" in self.verbs:
                c1, c2 = t1.export(w)[1].get("content"), t1.export(w)[1].get("content")
                if c1 != c2:
                    problems.append("two exports gave different content")
            if problems:
                raise self.fail("; ".join(problems), ids, numbers)
            return "; ".join(parts) + "; the head did not move; two exports give the same content", ids, numbers

        def tenants() -> tuple[str, dict, dict]:
            t2 = self.need_t2()
            self.need_verbs("world_import", "world_delete")
            raw_path = self.out / "files" / "transfer" / "small.rwb"
            if not raw_path.exists():
                raise NotTestable("the transfer row made no bundle")
            raw = raw_path.read_bytes()
            s, imp2 = import_bytes(t2, raw, "transfer.rwb")
            w1 = self.worlds.get("imported")
            ids = {"t1_world": w1, "t2_world": imp2.get("world")}
            if s >= 300:
                raise self.fail(f"T2's import answered {s}: {json.dumps(imp2)[:200]}", ids)
            w2 = imp2["world"]
            cross = {"t1_reads_t2": t1.history(w2)[0], "t2_reads_t1": t2.history(w1)[0]}
            sd, _ = t2.delete(w2)
            _, hist = t1.history(w1)
            loads = [self.ffmpeg_tiny({"id": w1, "version": v["version"]}, f"t1after{v['version']}") for v in hist.get("versions", [])]
            problems = []
            if w2 == w1:
                problems.append("both tenants got the same world id")
            if cross != {"t1_reads_t2": 404, "t2_reads_t1": 404}:
                problems.append(f"cross reads answered {cross}")
            if sd >= 300:
                problems.append(f"T2's delete answered {sd}")
            if any(r.get("state") != "succeeded" for r in loads):
                problems.append("T1's copy no longer loads every version after T2 deleted its own")
            if problems:
                raise self.fail("; ".join(problems), ids)
            return "two ids, each readable only by its own key; T2's delete left T1's copy loading every version", ids, {}

        self.row("2.worker", "2", "another worker, same engine", worker)
        self.row("2.transfer", "2", "export, import, repeat (one engine; across engines: export/import modes)", transfer)
        self.row("2.every_byte", "2", "every byte", every_byte)
        self.row("2.same_render", "2", "same render (outputs; judged by compare)", same_render)
        self.row("2.killed", "2", "killed job", killed)
        self.row("2.tenants", "2", "two tenants", tenants)

    def until_outputs(self, client: Client, cid: str, timeout_s: float) -> int:
        """Polls a call until it has its first outputs (or settles, or the time runs out); answers how many."""
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            rec = client.call_get(cid)
            n = len(frames_of(rec)) or len([it for it in rec.get("items") or [] if it.get("state") not in ("queued", "running")])
            if n or rec.get("state") not in ("queued", "running"):
                return n
            time.sleep(10)
        return 0

    def long_range(self) -> None:
        def long() -> tuple[str, dict, dict]:
            w = self.scene.get("world") or self.skip_without("scene")
            world = {"id": w, "version": self.scene["version"]}
            frames = self.a.frames
            numbers: dict[str, Any] = {"frames_asked": frames}
            items = self.long_items(frames)
            if items is not None:
                # the instructions say one call for a whole range; record what the engine says to the bare range
                s, bare = t1.start(self.call_body("blender.render", self.scene_params(1, frames), "long-bare", world=world))
                numbers["bare_range_status"] = s
                numbers["bare_range_refusal"] = (bare.get("error") or {}).get("message", "")[:300] if s >= 300 else None
                if s < 300:
                    t1.cancel(bare["call_id"])
                numbers["items"] = len(items)
            neighbours = self.open_neighbours() if self.a.neighbours else []
            started = time.time()
            s, rec = t1.start(self.call_body("blender.render", self.scene_params(1, frames), "long", world=world, items=items))
            if s >= 300:
                raise self.fail(f"the long call was refused ({s}): {json.dumps(rec)[:300]}", {"world": w}, numbers)
            latencies = self.ping_neighbours(neighbours, rec["call_id"])
            end = t1.wait(rec, 12 * 3600)
            numbers.update({"wall_s": round(time.time() - started, 1), "state": end.get("state"),
                            "attempts": sum(int((it.get("meters") or {}).get("attempts") or 1) for it in end.get("items") or []) or end.get("attempts"),
                            "neighbour_latency_s": latencies})
            numbers["running_s_sum"] = round(sum(float((it.get("meters") or {}).get("running_s") or 0) for it in end.get("items") or []) or float((end.get("meters") or {}).get("running_s") or 0), 1)
            ids = {"world": w, "call": rec["call_id"]}
            frames_got = frames_of(end)
            missing = [n for n in range(1, frames + 1) if n not in frames_got]
            twice = [n for n, o in frames_got.items() if len(o) > 1]
            numbers.update({"frames_written": len(frames_got), "missing": len(missing), "twice": len(twice)})
            for n in sorted({1, frames // 2, frames}):
                if n in frames_got:
                    self.take(t1, frames_got[n][0], f"long/frame_{n:04d}.png")
            self.close_neighbours(neighbours)
            if end.get("state") != "succeeded" or missing or twice:
                raise self.fail(f"ended {end.get('state')} {code_of(end) or ''}; {len(missing)} frames missing (first {missing[:5]}), {len(twice)} twice", ids, numbers)
            return f"{frames} frames in one call ({len(items or [])} items), none missing or twice, in {numbers['wall_s']} s; spot frames saved", ids, numbers

        t1 = self.t1
        self.row("2.long", "2", "long frame range (one call; PSNR against the other engine in compare)", long)
        neighbour_row = next((r for r in self.rows if r["id"] == "2.long"), None)

        def shared() -> tuple[str, dict, dict]:
            if not self.a.neighbours:
                raise NotTestable("--no-neighbours was given")
            lat = (neighbour_row or {}).get("numbers", {}).get("neighbour_latency_s")
            if lat is None:
                raise NotTestable("the long call did not run with neighbours (needs the fixture .blend for sessions)")
            if not lat or any(x is None for x in lat):
                raise Fail(f"a neighbour did not answer during the long call: {lat}")
            return f"two sessions answered {len(lat)} calls during the long call, slowest {max(lat)} s", {}, {"latency_s": lat}

        self.row("7.long_shared", "7", "long range on a shared host", shared)

    def open_neighbours(self) -> list[tuple[str, dict[str, Any]]]:
        if not self.scene.get("blend") or "session_open" not in self.verbs:
            return []
        made = []
        for k in range(2):
            try:
                made.append(self.open_session(self.t1, {"id": self.fork_scene(f"neighbour{k}")}, version=True, tag=f"pl-{RUN}-nb"[:63]))
            except (Fail, NotTestable):
                pass
        return made

    def ping_neighbours(self, neighbours: list[tuple[str, dict[str, Any]]], cid: str) -> list[float | None] | None:
        if not neighbours:
            return None
        latencies: list[float | None] = []
        for _ in range(6):
            rec = self.t1.call_get(cid)
            if rec.get("state") not in ("queued", "running"):
                break
            for sid, _ in neighbours:
                started = time.time()
                end = self.exec_call(self.t1, sid, "x = 1", "nb")
                latencies.append(round(time.time() - started, 1) if end.get("state") == "succeeded" else None)
            time.sleep(30)
        return latencies

    def close_neighbours(self, neighbours: list[tuple[str, dict[str, Any]]]) -> None:
        for sid, _ in neighbours:
            self.t1.session_close(sid)

    # sessions (steps 4 and 7) -------------------------------------------------------------------------------------------
    def fork_scene(self, name: str) -> str:
        status, made = self.t1.create(fork={"world": self.scene["world"], "version": self.scene["version"]})
        if status >= 300:
            raise Fail(f"forking the fixture world answered {status}: {json.dumps(made)[:200]}")
        self.worlds[name] = made["world"]
        return made["world"]

    def open_session(self, client: Client, world: dict[str, Any], *, version: bool = False, tag: str | None = None,
                     memory_gib: int | None = None) -> tuple[str, dict[str, Any]]:
        self.need_verbs("session_open", "session_call", "session_close")
        self.op_version("blender.preview")
        body: dict[str, Any] = {"schema": "render.session_open.v1", "op_family": "blender", "compute": "cpu",
                                "idempotency_key": self.key("sess"), "limits": {"idle_s": 300, "max_s": 3600}}
        body["world"] = dict(world)
        if version and "version" not in world:
            body["world"]["version"] = 0
        if tag:
            body["tag"] = tag
        if memory_gib:
            body["limits"]["memory_gib"] = memory_gib
        status, rec = client.session_open(body)
        if status >= 300 or "session_id" not in rec:
            raise Fail(f"session open answered {status}: {json.dumps(rec)[:300]}")
        self.sessions.append((client, rec["session_id"]))
        ready = client.session_ready(rec["session_id"])
        if ready.get("state") != "ready":
            raise Fail(f"session {rec['session_id']} is {ready.get('state')}: {json.dumps(ready.get('error'))}")
        return rec["session_id"], ready

    def exec_call(self, client: Client, sid: str, code: str, tag: str, actor: str | None = None,
                  params: dict[str, Any] | None = None) -> dict[str, Any]:
        body = {"schema": "render.session_call.v1", "op": "blender.preview", "op_version": self.op_version("blender.preview"),
                "idempotency_key": self.key(tag), "params": params or {"exec": code}}
        if actor:
            body["actor"] = actor
        status, rec = client.session_call(sid, body)
        if status >= 300 or "call_id" not in rec:
            return {"state": "refused", "status": status, "error": rec.get("error") if isinstance(rec, dict) else rec}
        return client.wait(rec, 900)

    def close_all(self) -> None:
        for client, sid in self.sessions:
            try:
                client.session_close(sid)
            except OSError:
                pass
        self.sessions.clear()

    def step4(self) -> None:
        t1 = self.t1

        def small() -> tuple[str, dict, dict]:
            self.need_scene()
            w = self.fork_scene("writer")
            sid, _ = self.open_session(t1, {"id": w})
            moves = [self.exec_call(t1, sid, blender_exec("move_z", by=0.1 * k), f"move{k}") for k in (1, 2)]
            t1.session_close(sid)
            _, hist = t1.history(w)
            self.answer("step4-small", {"history": hist})
            by = [v.get("by") for v in hist.get("versions", [])[1:]]
            ids = {"world": w, "session": sid, "calls": [m.get("call_id") for m in moves]}
            if any(m.get("state") != "succeeded" for m in moves):
                raise self.fail(f"an exec ended {[m.get('state') for m in moves]}", ids)
            if len(by) != 2 or not all(isinstance(b, dict) and b.get("session") == sid and b.get("call") for b in by):
                raise self.fail(f"the saves are {json.dumps(by)[:300]}, not two versions by {{session, call}}", ids)
            return "each exec saved its own version, by {session, call}; nobody called save", ids, {"versions": len(hist.get("versions", []))}

        def by_id() -> tuple[str, dict, dict]:
            w = self.scene.get("world") or self.skip_without("scene")
            rec = self.bitexact({"id": w}, "byid")
            ids = {"world": w, "call": rec.get("call_id")}
            names = {i.get("name") for i in rec.get("inputs") or []}
            if rec.get("state") != "succeeded" or (rec.get("world") or {}).get("version") is None:
                raise self.fail(f"ended {rec.get('state')}, world {json.dumps(rec.get('world'))}", ids)
            if names and "tex.png" not in names:
                raise self.fail(f"the record's inputs {sorted(names)} do not hold the world's files", ids)
            return f"the world's files were the inputs, at version {rec['world']['version']}, named by path", ids, {}

        def killed() -> tuple[str, dict, dict]:
            self.need_scene()
            w = self.fork_scene("killed-writer")
            sid, _ = self.open_session(t1, {"id": w})
            done = self.exec_call(t1, sid, blender_exec("move_x", by=0.5), "before-kill")
            head_before = t1.history(w)[1].get("head")
            body = {"schema": "render.session_call.v1", "op": "blender.preview", "op_version": self.op_version("blender.preview"),
                    "idempotency_key": self.key("long-exec"),
                    "params": {"exec": blender_exec("move_y_then_wait", by=1, seconds=60)}}
            s, rec = t1.session_call(sid, body)
            time.sleep(15)
            how = "session_close in the middle of the exec"
            if self.a.exec and self.a.data:
                self.sh("pkill -9 -f '[s]ession_blender' ; echo killed")
                how = "the session's slot process killed from the host"
                time.sleep(20)
            t1.session_close(sid)
            _, hist = t1.history(w)
            _, ev = t1.events(w, since=0)
            sid2, _ = self.open_session(t1, {"id": w})
            t1.session_close(sid2)
            ids = {"world": w, "session": sid, "second_session": sid2, "call": rec.get("call_id") if isinstance(rec, dict) else None}
            head = hist.get("head")
            writer = (ev.get("present") or {}).get("writer")
            numbers = {"head_before": head_before, "head_after": head}
            if done.get("state") != "succeeded":
                raise self.fail(f"the first exec ended {done.get('state')}", ids, numbers)
            if head not in (head_before, (head_before or 0) + 1):
                raise self.fail(f"the head is {head}, not the last save {head_before} or the one after it", ids, numbers)
            if writer:
                raise self.fail(f"world events still name a writer: {json.dumps(writer)[:200]}", ids, numbers)
            return f"{how}: no half-written version (head {head_before} -> {head}), no writer left, a new session got the writer", ids, numbers

        def delete() -> tuple[str, dict, dict]:
            self.need_scene()
            self.need_verbs("world_delete")
            w = self.fork_scene("held")
            sid, _ = self.open_session(t1, {"id": w})
            s1, d1 = t1.delete(w)
            t1.session_close(sid)
            time.sleep(3)
            s2, d2 = t1.delete(w)
            s3, d3 = t1.session_open({"schema": "render.session_open.v1", "op_family": "blender", "compute": "cpu",
                                      "idempotency_key": self.key("after-delete"), "world": {"id": w}})
            self.answer("step4-delete", {"held": d1, "deleted": d2, "open_after": d3})
            ids = {"world": w, "session": sid}
            problems = []
            if code_of(d1) != "WORLD_HELD" or sid not in json.dumps(d1):
                problems.append(f"the first delete answered {s1} {json.dumps(d1)[:200]}, not WORLD_HELD naming the session")
            if s2 >= 300:
                problems.append(f"the second delete answered {s2} {json.dumps(d2)[:200]}")
            if code_of(d3) != "WORLD_NOT_FOUND":
                problems.append(f"a session open after the delete answered {s3} {code_of(d3)}")
                if isinstance(d3, dict) and d3.get("session_id"):
                    t1.session_close(d3["session_id"])
            if problems:
                raise self.fail("; ".join(problems), ids)
            return "WORLD_HELD naming the session, then deleted, then session open is WORLD_NOT_FOUND", ids, {}

        self.row("4.small", "4", "open, load and save are automatic", small)
        self.row("4.by_id", "4", "load by id", by_id)
        self.row("4.killed", "4", "killed job", killed)
        self.row("4.delete", "4", "delete", delete)

    def step7(self) -> None:
        t1 = self.t1

        def packing() -> tuple[str, dict, dict]:
            self.need_scene()
            opened = [self.open_session(t1, {"id": self.fork_scene(f"pack{k}")}, version=True, tag=f"pl-{RUN}-pack"[:63]) for k in range(3)]
            hosts = [placed(r)[0] for _, r in opened]
            slots = [placed(r)[1].get("index") for _, r in opened]
            oom_world = opened[0][0]
            self._pack = opened
            ids = {"sessions": [s for s, _ in opened], "hosts": hosts}
            _, health = t1.e.json("GET", "/health", key="")
            numbers = {"slots": slots, "health_hosts": (health.get("load") or health).get("hosts") if isinstance(health, dict) else None}
            tier, shared = self.session_hosts_shared()
            if not shared:   # the tier's own promise: every session alone on its host, in slot 1
                if None in hosts or len(set(hosts)) != 3 or slots != [1, 1, 1]:
                    raise self.fail(f"hosts {hosts}, slots {slots}: the {tier} tier promises three hosts, each session in slot 1", ids, numbers)
                return f"three sessions, three hosts, each in slot 1: the {tier} tier holds no slot to a memory limit, so it shares no host", ids, numbers
            if len(set(hosts)) != 1 or None in hosts or len(set(slots)) != 3:
                raise self.fail(f"hosts {hosts}, slots {slots}: not one host with three slots", ids, numbers)
            return f"three sessions share host {hosts[0]} in slots {slots} (session {oom_world} is the one the next row overfills)", ids, numbers

        def oom() -> tuple[str, dict, dict]:
            self.need_scene()
            pack = getattr(self, "_pack", None)
            if not pack:
                raise NotTestable("the packing row opened no sessions")
            tier, shared = self.session_hosts_shared()
            if not shared:
                raise NotTestable(f"the {tier} tier holds no slot to a memory limit (holds_slots false), so no session can end SLOT_OUT_OF_MEMORY")
            sid, rec = pack[0]
            big = int((placed(rec)[1].get("memory_gib") or 6) + 2)
            end = self.exec_call(t1, sid, f"b = b'\\x01' * ({big} * 1024 ** 3)", "oom")
            others = [self.exec_call(t1, s, "x = 1", "after-oom") for s, _ in pack[1:]]
            ids = {"session": sid, "calls": [end.get("call_id")] + [o.get("call_id") for o in others]}
            code = code_of(end) or code_of(t1.session_get(sid))
            if code != "SLOT_OUT_OF_MEMORY":
                raise self.fail(f"the overfilled session ended {end.get('state')} {code}, not SLOT_OUT_OF_MEMORY", ids, {"gib": big})
            if any(o.get("state") != "succeeded" for o in others):
                raise self.fail(f"a neighbour did not answer: {[o.get('state') for o in others]}", ids, {"gib": big})
            return f"allocating {big} GiB ended SLOT_OUT_OF_MEMORY; the other two answered", ids, {"gib": big}

        def tenants() -> tuple[str, dict, dict]:
            t2 = self.need_t2()
            self.need_scene()
            tag = f"pl-{RUN}-tenants"[:63]
            s1, r1 = self.open_session(t1, {"id": self.scene["world"], "version": self.scene["version"]}, tag=tag)
            s2w = import_scene_for(self, t2)
            s2, r2 = self.open_session(t2, {"id": s2w, "version": 0}, tag=tag)
            h1, h2 = placed(r1)[0], placed(r2)[0]
            ids = {"sessions": [s1, s2], "hosts": [h1, h2]}
            t1.session_close(s1)
            t2.session_close(s2)
            if h1 is None or h2 is None or h1 == h2:
                raise self.fail(f"the tenants' sessions are on hosts {h1} and {h2}, not two named hosts", ids)
            return f"two tenants, two hosts ({h1}, {h2})", ids, {}

        def agents() -> tuple[str, dict, dict]:
            self.need_scene()
            self.need_verbs("world_call", "world_events")
            w = self.fork_scene("agents")
            sid, _ = self.open_session(t1, {"id": w})
            start = t1.history(w)[1].get("head")
            results: dict[str, list[dict[str, Any]]] = {}
            peaks: list[int] = []

            def agent(actor: str) -> None:
                got = []
                for k in range(5):
                    body = {"schema": "render.session_call.v1", "op": "blender.preview", "op_version": self.op_version("blender.preview"),
                            "idempotency_key": self.key(f"{actor}-{k}"), "actor": actor,
                            "params": {"exec": blender_exec("move_x", by=0.01)}}
                    s, rec = t1.post(f"/render/worlds/{w}/calls", body)
                    got.append(rec if s < 300 else {"state": "refused", "status": s, "error": rec.get("error")})
                results[actor] = got

            def watch() -> None:
                for _ in range(20):
                    _, ev = t1.events(w, since="head")
                    line = ((ev.get("present") or {}).get("writer") or {}).get("line") or []
                    peaks.append(len(line))
                    time.sleep(1)

            threads = [threading.Thread(target=agent, args=(f"agent{k}",)) for k in range(3)] + [threading.Thread(target=watch)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            ends = [t1.wait(r, 900) if r.get("call_id") else r for rs in results.values() for r in rs]
            _, ev = t1.events(w, since=start)
            t1.session_close(sid)
            actors = [e.get("actor") for e in ev.get("events", [])]
            ids = {"world": w, "session": sid}
            numbers = {"accepted": sum(1 for e in ends if e.get("call_id")), "succeeded": sum(1 for e in ends if e.get("state") == "succeeded"),
                       "versions": len(actors), "line_peak": max(peaks or [0])}
            busy = [e for e in ends if code_of(e) == "SESSION_BUSY"]
            if numbers["succeeded"] != 15 or len(actors) != 15 or sorted(set(actors)) != ["agent0", "agent1", "agent2"]:
                raise self.fail(f"{numbers['succeeded']} of 15 succeeded, {len(actors)} versions by {sorted(set(map(str, actors)))}, {len(busy)} SESSION_BUSY", ids, numbers)
            return f"15 versions in the accepted order, each with its actor; the line peaked at {numbers['line_peak']} waiting", ids, numbers

        def texture() -> tuple[str, dict, dict]:
            self.need_scene()
            w = self.fork_scene("texture")
            sid, _ = self.open_session(t1, {"id": w})
            patch = {"frame_start": 1, "frame_end": 1, "samples": 4}
            red = self.exec_call(t1, sid, "", "red", params=patch)
            blue_png = write_png(8, 8, (30, 30, 220))
            t1.change(w, write=[{"path": "tex.png", "content_base64": b64(blue_png)}], actor="other-agent")
            # a writer's exec is what brings the head's changed files to the live scene (dispatcher.py, ``_world_push``);
            # a render alone keeps the copies the scene loaded
            sync = self.exec_call(t1, sid, "pass", "sync")
            blue = self.exec_call(t1, sid, "", "blue", params=patch)
            t1.session_close(sid)
            ids = {"world": w, "session": sid, "calls": [red.get("call_id"), sync.get("call_id"), blue.get("call_id")]}
            if red.get("state") != "succeeded" or sync.get("state") != "succeeded" or blue.get("state") != "succeeded":
                raise self.fail(f"the calls ended {red.get('state')}, {sync.get('state')} {code_of(sync) or ''}, {blue.get('state')}", ids)
            stale = (sync.get("world") or {}).get("stale")
            if stale:
                raise self.fail(f"after the exec the session still lacks the head's files: {json.dumps(stale)[:200]}", ids)
            a = self.take(t1, frames_of(red)[min(frames_of(red))][0], "texture/before.png")
            b = self.take(t1, frames_of(blue)[min(frames_of(blue))][0], "texture/after.png")
            ma, mb = mean_rgb(a, True), mean_rgb(b, True)
            numbers = {"mean_rgb_before": ma, "mean_rgb_after": mb}
            if not (ma[0] > ma[2] and mb[2] > mb[0]):
                raise self.fail(f"the plane's mean colour went {ma} -> {mb}: the new texture did not reach the live scene", ids, numbers)
            return f"the plane went red {ma} -> blue {mb} after another agent changed tex.png", ids, numbers

        def delete() -> tuple[str, dict, dict]:
            pack = getattr(self, "_pack", None)
            if not pack:
                raise NotTestable("the packing row opened no sessions")
            self.need_verbs("world_delete")
            sid, rec = pack[2]
            w = (rec.get("world") or {}).get("id")
            s1, d1 = t1.delete(w)
            t1.session_close(sid)
            time.sleep(3)
            s2, d2 = t1.delete(w)
            other = self.exec_call(t1, pack[1][0], "x = 1", "after-delete")
            ids = {"world": w, "session": sid}
            if code_of(d1) != "WORLD_HELD" or s2 >= 300 or other.get("state") != "succeeded":
                raise self.fail(f"held {s1} {code_of(d1)}, then {s2} {code_of(d2)}; the neighbour {other.get('state')}", ids)
            return "WORLD_HELD, then deleted; the other worlds' sessions kept working", ids, {}

        self.row("7.packing", "7", "several worlds, one host", packing)
        self.row("7.oom", "7", "one over its memory", oom)
        self.row("7.delete", "7", "delete", delete)
        self.close_all()
        self.row("7.tenants", "7", "two tenants", tenants)
        self.row("7.agents", "7", "several agents, one world", agents)
        self.row("7.texture", "7", "change reaches the live scene", texture)
        self.close_all()

    # store and interface checks ---------------------------------------------------------------------------------------
    def source_rows(self) -> None:
        def store() -> tuple[str, dict, dict]:
            path = RENDER_DIR / "world.py"
            if not path.exists():
                raise NotTestable("world.py is not beside this script's folder")
            imports = [l.strip() for l in path.read_text().splitlines() if re.match(r"\s*(from|import)\s", l)]
            cloud = [l for l in imports if re.search(r"azure|boto|google\.cloud|staging", l)]
            if cloud:
                raise Fail(f"world.py imports {cloud}")
            return f"world.py's {len(imports)} imports are provider-independent", {}, {"imports": len(imports)}

        def table() -> tuple[str, dict, dict]:
            names = [t["name"] for t in self.t1.mcp("tools/list")["tools"]]
            verbs = list(self.verbs)
            numbers = {"mcp": len(names), "http": len(verbs)}
            if names != verbs:
                raise self.fail(f"MCP tools ({len(names)}) and GET /render/verbs ({len(verbs)}) differ: {sorted(set(names) ^ set(verbs))}", numbers=numbers)
            note = "the CLI was not given (--cli)"
            if self.a.cli:
                done = subprocess.run(shlex.split(self.a.cli) + ["--help"], capture_output=True, text=True, timeout=120)
                text = done.stdout + done.stderr
                missing = [v for v in verbs if v.replace("_", " ", 1) not in text]   # world_group_open is "world group_open"
                if missing:
                    raise self.fail(f"render --help does not list {missing}", numbers=numbers)
                note = "render --help lists every verb"
            return f"HTTP and MCP list the same {len(verbs)} names in order. {note}.", {}, numbers

        def doors() -> tuple[str, dict, dict]:
            self.need_verbs("world_create", "world_change")
            status, v0 = self.t1.create(files=[{"path": "seed.txt", "content_base64": b64(b"seed\n")}])
            w = v0["world"]
            got: dict[str, Any] = {"http": self.t1.change(w, write=[{"path": "http.txt", "content_base64": b64(b"h\n")}])[1]}
            got["mcp"] = self.t1.tool("world_change", {"world_id": w, "write": [{"path": "mcp.txt", "content_base64": b64(b"m\n")}]})[1]
            refusals = {"http": self.t1.post(f"/render/worlds/{w}/files", {"nope": 1})[1],
                        "mcp": self.t1.tool("world_change", {"world_id": w, "nope": 1})[1]}
            if self.a.cli:
                got["cli"] = cli_json(self.a.cli, ["world", "change", "--json", json.dumps(self.t1._b({"world_id": w, "write": [{"path": "cli.txt", "content_base64": b64(b"c\n")}]}))])
                refusals["cli"] = cli_json(self.a.cli, ["world", "change", "--json", json.dumps(self.t1._b({"world_id": w, "nope": 1}))])
            _, hist = self.t1.history(w)
            self.answer("step6-doors", {"changes": got, "refusals": refusals, "history": hist})
            texts = {k: ((v.get("error") or {}).get("code"), (v.get("error") or {}).get("message")) for k, v in refusals.items()}
            versions = len(hist.get("versions", [])) - 1
            ids = {"world": w}
            if versions != len(got):
                raise self.fail(f"{versions} versions for {len(got)} doors", ids, {"versions": versions})
            if len(set(texts.values())) != 1 or None in {t[0] for t in texts.values()}:
                raise self.fail(f"the refusals differ by door: {texts}", ids)
            return f"{versions} versions through {', '.join(got)}; the same refusal on every door: {list(texts.values())[0]}", ids, {"versions": versions}

        def doors_delete() -> tuple[str, dict, dict]:
            self.need_verbs("world_delete")
            made = [self.t1.create(files=[{"path": "x.txt", "content_base64": b64(f"{k}\n".encode())}])[1]["world"] for k in range(3)]
            shapes: dict[str, list[Any]] = {}
            for door, w in zip(("http", "mcp", "cli"), made):
                for _ in range(2):
                    if door == "http":
                        doc = self.t1.delete(w)[1]
                    elif door == "mcp":
                        doc = self.t1.tool("world_delete", {"world_id": w})[1]
                    elif self.a.cli:
                        doc = cli_json(self.a.cli, ["world", "delete", "--json", json.dumps(self.t1._b({"world_id": w}))])
                    else:
                        continue
                    shapes.setdefault(door, []).append(doc)
            self.answer("step6-delete", shapes)
            keys = {d: [sorted(x) if isinstance(x, dict) else x for x in docs] for d, docs in shapes.items()}
            repeats = {d: docs[1].get("already") for d, docs in shapes.items() if len(docs) == 2 and isinstance(docs[1], dict)}
            ids = {"worlds": made}
            if len({json.dumps(v[0]) for v in keys.values()}) != 1 or set(repeats.values()) != {True}:
                raise self.fail(f"shapes {keys}, repeats {repeats}", ids)
            return f"the same answer shape on {', '.join(shapes)}, and already: true on each repeat", ids, {}

        self.row("3.store", "3", "provider-independent world store", store)
        self.row("6.table", "6", "one verb table for HTTP, MCP and CLI", table)
        self.row("6.doors", "6", "one call through three doors", doors)
        self.row("6.delete", "6", "delete through each door", doors_delete)

    # step 8 ------------------------------------------------------------------------------------------------------------
    def step8_door(self) -> None:
        def docker() -> tuple[str, dict, dict]:
            iso = self.host.get("isolation")
            if self.a.expect_isolation and iso != self.a.expect_isolation:
                raise Fail(f"the host block says isolation {iso}, not {self.a.expect_isolation}")
            health = next((r for r in self.rows if r["id"] == "S.health"), {})
            return f"answered, isolation {iso}; unavailable ops each carry a reason (S.ops)", {}, {"health_s": health.get("numbers", {}).get("health_s")}

        self.row("8.docker", "8", "Docker door: first answers", docker)
        for rid, case, why in (("8.package", "package door", "the doors workflow's package jobs walk it"),
                               ("8.first_render", "first render", "first_render.py in each doors job"),
                               ("8.ci", "CI", "see the install workflow run summary")):
            self.row(rid, "8", case, lambda why=why: (_ for _ in ()).throw(NotTestable(why)))

    def step8_restart(self) -> None:
        t1 = self.t1

        def killed_engine() -> tuple[str, dict, dict]:
            if not self.a.restart:
                raise NotTestable("needs --restart (a command that kills the engine and starts it on the same data folder)")
            w = self.scene.get("world") or self.skip_without("scene")
            self.close_all()
            known = {}
            for name, wid in self.worlds.items():
                if isinstance(wid, str):
                    s, h = t1.history(wid)
                    if s == 200:
                        known[wid] = (h.get("head"), len(h.get("versions", [])))
            frames = self.a.frames
            s, rec = t1.start(self.call_body("blender.render", self.scene_params(1, frames), "engine-kill",
                                             world={"id": w, "version": self.scene["version"]}, items=self.long_items(frames)))
            if s >= 300:
                raise Fail(f"the long call was refused ({s}): {json.dumps(rec)[:200]}")
            first = self.until_outputs(t1, rec["call_id"], 900)
            started = time.time()
            done = subprocess.run(self.a.restart, shell=True, capture_output=True, text=True, timeout=900)
            self.restarted_at = time.time()
            numbers: dict[str, Any] = {"outputs_before_kill": first, "restart_rc": done.returncode}
            deadline = time.time() + 300
            while time.time() < deadline:
                try:
                    if t1.e.json("GET", "/health", key="")[0] == 200:
                        break
                except OSError:
                    pass
                time.sleep(2)
            numbers["back_s"] = round(time.time() - started, 1)
            # The restarted engine resumes the call (its lost items run again), so the rest of a long range takes as
            # long as it takes; what must not happen is a call that stops moving and never settles.
            end, progress, moved = t1.call_get(rec["call_id"]), -1, time.time()
            while end.get("state") in ("queued", "running") and time.time() - moved < STALL_S:
                done_now = settled_items(end)
                if done_now != progress:
                    progress, moved = done_now, time.time()
                end = t1.wait(end, 60)
            if end.get("state") in ("queued", "running"):
                t1.cancel(rec["call_id"])
            numbers.update(state_after=end.get("state"), items_settled=settled_items(end),
                           items=len(end.get("items") or []), settle_s=round(time.time() - started, 1))
            lost = {wid: (head, n, t1.history(wid)[1]) for wid, (head, n) in known.items()}
            gone = [wid for wid, (head, n, h) in lost.items() if (h.get("head"), len(h.get("versions", []))) != (head, n)]
            ids = {"call": rec["call_id"], "worlds_checked": len(known)}
            if end.get("state") == "succeeded" and len(frames_of(end)) != frames:
                raise self.fail("the killed call says succeeded without every frame", ids, numbers)
            if end.get("state") in ("queued", "running"):
                raise self.fail(f"the call was still {end.get('state')} with no item settled for {STALL_S} s after the restart "
                                f"({numbers['items_settled']} of {numbers['items']} settled; cancelled now)", ids, numbers)
            if end.get("state") != "succeeded" and not code_of(end):
                raise self.fail(f"the call ended {end.get('state')} with no error code", ids, numbers)
            if gone:
                raise self.fail(f"worlds changed or lost over the restart: {gone}", ids, numbers)
            return f"the call ended {end.get('state')} {code_of(end) or ''}; all {len(known)} worlds kept their versions", ids, numbers

        self.row("8.killed_engine", "8", "killed engine", killed_engine)

    def step8_sweep(self) -> None:
        def sweep() -> tuple[str, dict, dict]:
            self.need_host()
            gone = self.worlds.get("deleted")
            if not gone:
                raise NotTestable("row 1.delete deleted nothing")
            if self.restarted_at is None:
                raise NotTestable("the engine was not restarted (--restart), and the first full sweep runs an hour after a start")
            wait = self.restarted_at + self.a.sweep_wait_s - time.time()
            numbers: dict[str, Any] = {"waited_s": max(0, round(wait))}
            if wait > 0:
                print(f"INFO waiting {round(wait)} s for the sweep after the restart", flush=True)
                time.sleep(wait)
            self.t1.history(self.worlds.get("small") or "w_" + "0" * 20)   # a store call starts the due sweep
            time.sleep(90)
            data = self.a.data.rstrip("/")
            _, listing = self.sh(f"ls {data}/worlds/worlds/*/*/{gone['world']}/ 2>&1")
            _, only = self.sh(f"ls {data}/worlds/blobs/*/*/{gone['only_sha256']} 2>&1")
            _, shared = self.sh(f"ls {data}/worlds/blobs/*/*/{gone['shared_sha256']} 2>&1")
            numbers.update({"blobs_k": self.du_k("worlds/blobs")})
            left = listing.split()
            ids = {"world": gone["world"]}
            problems = []
            if left != ["deleted.json"]:
                problems.append(f"the deleted world's folder holds {left}")
            if "No such file" not in only and "cannot access" not in only:
                problems.append("the file only the deleted world listed is still there")
            if "No such file" in shared or "cannot access" in shared:
                problems.append("bytes the source still lists were removed")
            if problems:
                raise self.fail("; ".join(problems), ids, numbers)
            return "only deleted.json remains; the fork-only bytes are gone and the shared bytes stayed; the engine's own tick swept", ids, numbers

        self.row("8.sweep", "8", "delete, and the sweep after a restart", sweep)
        self.row("8.tenants", "8", "two tenants on one self-hosted engine",
                 lambda: next(((r["detail"], r["ids"], {}) for r in self.rows if r["id"] == "1.tenants" and r["result"] == "pass"),
                              None) or (_ for _ in ()).throw(NotTestable("row 1.tenants did not pass here")))

    # the report ------------------------------------------------------------------------------------------------------
    def write_report(self) -> None:
        self.out.mkdir(parents=True, exist_ok=True)
        counts = {k: sum(1 for r in self.rows if r["result"] == k) for k in ("pass", "fail", "not testable")}
        doc = {"kind": "render.passlist.v1", "walk": RUN, "engine": self.t1.e.url, "scopes": [self.t1.scope, self.t2.scope if self.t2 else None],
               "two_tenants": self.t2 is not None, "frames": self.a.frames, "fixture": self.scene, "host": self.host,
               "counts": counts, "rows": self.rows}
        write_json_receipt(self.out / "report.json", doc)
        write_json_receipt(self.out / "worlds.json", self.worlds)
        (self.out / "files").mkdir(exist_ok=True)
        write_lf(self.out / "files" / "SHA256SUMS", "".join(f"{h}  {n}\n" for n, h in sorted(self.files.items())))
        lines = ["## Pass list walk", "", f"Engine {self.t1.e.url}, run {RUN}, frames {self.a.frames}, fixture {self.scene.get('mode')} "
                 f"{self.scene.get('fixture_sha256', '')[:16]}", "",
                 f"**{counts['pass']} pass, {counts['fail']} fail, {counts['not testable']} not testable**", "",
                 "| Row | Step | Case | Result | Detail |", "| --- | --- | --- | --- | --- |"]
        for r in self.rows:
            lines.append(f"| {r['id']} | {r['step']} | {r['case']} | {r['result']} | {str(r['detail']).replace('|', '/').replace(chr(10), ' ')[:400]} |")
        write_lf(self.out / "summary.md", "\n".join(lines) + "\n")

    def walk(self) -> int:
        self.setup()
        try:
            self.step1()
            self.source_rows()
            self.step2()
            self.step4()
            self.step7()
            self.step8_door()
            self.step8_restart()
            self.long_range()
            self.step8_sweep()
        finally:
            self.close_all()
            self.write_report()
        failed = sum(1 for r in self.rows if r["result"] == "fail")
        passed = sum(1 for r in self.rows if r["result"] == "pass")
        skipped = [f"{r['id']} ({r['detail'][:120]})" for r in self.rows if r["result"] == "not testable"]
        print(f"RESULT {'PASS' if not failed else 'FAIL'}: {len(self.rows)} rows: {passed} passed, {failed} failed, "
              f"{len(skipped)} not testable here{': ' + '; '.join(skipped) if skipped else ''}", flush=True)
        return 0 if not failed else 1


def import_scene_for(walk: Walk, client: Client) -> str:
    """The fixture world for another key: its own upload of the same files (bytes are per tenant)."""
    files: list[dict[str, Any]] = [{"path": "tex.png", "content_base64": b64(write_png(8, 8, (220, 30, 30)))}]
    blend = Path(walk.a.fixture).read_bytes()
    slot = client.upload("scene.blend", blend)
    files.append({"path": "scene.blend", "url": slot["url"], "sha256": slot["sha256"], "bytes": slot["bytes"]})
    status, made = client.create(files=files)
    if status >= 300:
        raise Fail(f"{client.label}: the fixture world answered {status}: {json.dumps(made)[:200]}")
    return made["world"]


def cli_json(cli: str, args: list[str]) -> Any:
    done = subprocess.run(shlex.split(cli) + args, capture_output=True, text=True, timeout=300)
    for text in (done.stdout, done.stderr):
        try:
            return json.loads(text)
        except ValueError:
            continue
    return {"unreadable": (done.stdout + done.stderr)[:300], "exit": done.returncode}


# -- bundles ------------------------------------------------------------------------------------------------------------

def read_bundle(raw: bytes) -> tuple[dict[str, Any], str]:
    """The bundle's manifest and id (the sha256 of manifest.json), read here; every blob checked against its name."""
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tar:
        members = tar.getmembers()
        if not members or members[0].name != "manifest.json":
            raise Fail("the bundle's first member is not manifest.json")
        manifest_bytes = tar.extractfile(members[0]).read()  # type: ignore[union-attr]
        manifest = json.loads(manifest_bytes)
        for member in members[1:]:
            data = tar.extractfile(member).read()  # type: ignore[union-attr]
            if not member.name.startswith("blobs/") or sha256(data) != member.name.split("/", 1)[1]:
                raise Fail(f"bundle member {member.name} does not hold the bytes its name says")
    return manifest, sha256(manifest_bytes)


def import_bytes(client: Client, raw: bytes, name: str) -> tuple[int, Any]:
    slot = client.upload(name, raw)
    return client.import_bundle(slot["url"], len(raw))


def compare_import(client: Client, imp: dict[str, Any], manifest: dict[str, Any], bundle_id: str,
                   export: dict[str, Any] | None = None) -> dict[str, Any]:
    """The imported world against the bundle's manifest: content, the version count, every version's paths, hashes
    and sizes, its parent's version in the new world, each record's origin, and a new id."""
    problems: list[str] = []
    new = imp.get("world")
    source = (manifest.get("source") or {}).get("world")
    _, hist = client.history(new)
    want = {v["version"]: v for v in manifest.get("versions", [])}
    got_versions = [v.get("version") for v in hist.get("versions", [])]
    if sorted(want) != got_versions:
        problems.append(f"the versions are {got_versions}, the bundle carries {sorted(want)}")
    for v in hist.get("versions", []):
        n = v.get("version")
        _, whole = client.version(new, n)
        w = want.get(n) or {}
        if file_rows(whole) != file_rows(w):
            problems.append(f"version {n}'s files differ from the bundle's")
        # an imported world is a new world: a version's parent names the new world's id and the bundle's version
        # number; where it came from is the origin's to say (checked below), never the parent's
        parent, bundled = v.get("parent", whole.get("parent")), w.get("parent")
        def parent_version(p: Any) -> Any:
            return p.get("version") if isinstance(p, dict) else p
        if parent_version(parent) != parent_version(bundled) or (
                isinstance(parent, dict) and parent.get("world") not in (None, new)):
            problems.append(f"version {n}'s parent is {parent}, the bundle's {bundled} (in world {new})")
        origin = v.get("origin") or whole.get("origin") or {}
        if origin.get("bundle") != bundle_id or origin.get("world") != source or origin.get("version") != n:
            problems.append(f"version {n}'s origin is {json.dumps(origin)[:160]}")
    if new == source:
        problems.append("the new world has the source's id")
    _, again = client.export(new) if new else (0, {})
    if again.get("content") != manifest.get("content"):
        problems.append(f"the new world's content {again.get('content')} differs from the bundle's {manifest.get('content')}")
    if export is not None and export.get("content") != manifest.get("content"):
        problems.append("the export answer's content differs from its own manifest's")
    return {"problems": problems, "history": hist, "content": again.get("content"), "new_world": new, "source_world": source}


def export_mode(args: argparse.Namespace, client: Client) -> int:
    status, ex = client.export(args.world)
    if status >= 300:
        print(f"FAIL export answered {status}: {json.dumps(ex)[:300]}")
        return 1
    raw = client.download(ex["url"])
    manifest, bundle_id = read_bundle(raw)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    problems = []
    if len(raw) != ex.get("bytes"):
        problems.append(f"{len(raw)} bytes, the answer says {ex.get('bytes')}")
    if bundle_id != ex.get("bundle"):
        problems.append(f"the manifest's sha256 {bundle_id} is not the answer's bundle {ex.get('bundle')}")
    if manifest.get("content") != ex.get("content"):
        problems.append("the manifest's content differs from the answer's")
    report = {"kind": "render.passlist_export.v1", "engine": client.e.url, "world": args.world, "bundle": ex.get("bundle"),
              "content": ex.get("content"), "versions": ex.get("versions"), "files": ex.get("files"), "bytes": len(raw),
              "file_sha256": sha256(raw), "problems": problems}
    write_json_receipt(out.with_suffix(out.suffix + ".json"), report)
    said = json.dumps({k: report[k] for k in ("world", "bundle", "content", "bytes", "file_sha256", "problems")})
    if args.print_link:
        # the export's own read link (an hour) alone on stdout, for a shell variable; never written to a file
        print(said, file=sys.stderr)
        print(ex["url"])
    else:
        print(said)
    return 1 if problems else 0


def import_mode(args: argparse.Namespace, client: Client) -> int:
    raw = Path(args.bundle).read_bytes()
    manifest, bundle_id = read_bundle(raw)
    before = after = None
    walk = None
    if args.exec and args.data:
        walk = Walk(args, client, None)
        before = walk.du_k("worlds/blobs")
    status, imp = import_bytes(client, raw, Path(args.bundle).name)
    if status >= 300:
        print(f"FAIL import answered {status}: {json.dumps(imp)[:300]}")
        return 1
    checked = compare_import(client, imp, manifest, bundle_id)
    if walk is not None:
        after = walk.du_k("worlds/blobs")
    load = []
    if args.load_each:
        walk = walk or Walk(args, client, None)
        status, ops = client.get("/render/ops")
        walk.ops = {r["name"]: r for r in ops.get("ops", [])}
        for v in checked["history"].get("versions", []):
            rec = walk.ffmpeg_tiny({"id": imp["world"], "version": v["version"]}, f"import{v['version']}")
            load.append({"version": v["version"], "call": rec.get("call_id"), "state": rec.get("state"), "error": code_of(rec)})
        if any(x["state"] != "succeeded" for x in load):
            checked["problems"].append(f"loading each version: {[x for x in load if x['state'] != 'succeeded']}")
    report = {"kind": "render.passlist_import.v1", "engine": client.e.url, "bundle": bundle_id, "file_sha256": sha256(raw),
              "source_world": checked["source_world"], "new_world": imp.get("world"), "already": (imp.get("imported") or {}).get("already"),
              "content": checked["content"], "bundle_content": manifest.get("content"), "versions": len(manifest.get("versions", [])),
              "du_blobs_k_before": before, "du_blobs_k_after": after, "load_each": load, "problems": checked["problems"],
              "history": checked["history"]}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    write_json_receipt(out / "import.json", report)
    print(json.dumps({k: report[k] for k in ("source_world", "new_world", "already", "content", "bundle_content", "du_blobs_k_before",
                                             "du_blobs_k_after", "problems")}))
    return 1 if checked["problems"] else 0


# -- two engines side by side -------------------------------------------------------------------------------------------

def shape(doc: Any) -> Any:
    """An answer with its ids, times and links left out: keys and value kinds only, error codes kept."""
    if isinstance(doc, dict):
        return {k: (v if k == "code" else shape(v)) for k, v in sorted(doc.items())
                if k not in ("at", "url", "expires_at", "world", "call_id", "session_id", "upload_url", "message")}
    if isinstance(doc, list):
        return [shape(x) for x in doc[:1]]
    return type(doc).__name__


def compare_mode(args: argparse.Namespace) -> int:
    a, b, out = Path(args.a), Path(args.b), Path(args.out)
    rows: list[dict[str, Any]] = []

    def row(rid: str, case: str, fn: Callable[[], str]) -> None:
        try:
            rows.append({"id": rid, "case": case, "result": "pass", "detail": fn()})
        except NotTestable as why:
            rows.append({"id": rid, "case": case, "result": "not testable", "detail": str(why)})
        except (Fail, ValueError, KeyError, OSError) as failure:
            rows.append({"id": rid, "case": case, "result": "fail", "detail": f"{type(failure).__name__}: {failure}"})
        print(f"{rows[-1]['result'].upper():13} {rid}: {rows[-1]['detail'][:300]}", flush=True)

    def load(side: Path, name: str) -> Any:
        path = side / "answers" / f"{name}.json"
        if not path.exists():
            raise NotTestable(f"{path} was not written")
        return json.loads(path.read_text())

    def verbs() -> str:
        va, vb = load(a, "verbs"), load(b, "verbs")
        ta = [(v["name"], v.get("path"), v.get("grant")) for v in va["verbs"]]
        tb = [(v["name"], v.get("path"), v.get("grant")) for v in vb["verbs"]]
        if ta != tb or va.get("contract") != 2 or vb.get("contract") != 2:
            raise Fail(f"verbs differ: {sorted(set(ta) ^ set(tb))[:8]}; contracts {va.get('contract')}, {vb.get('contract')}")
        return f"the same {len(ta)} verbs, routes and grants; contract 2 on both"

    def answers() -> str:
        diffs = []
        for name in ("step1-small", "step1-fork", "step1-writers", "step1-tenants", "step1-delete"):
            try:
                if shape(load(a, name)) != shape(load(b, name)):
                    diffs.append(name)
            except NotTestable:
                diffs.append(f"{name} (missing)")
        if diffs:
            raise Fail(f"the answers' shape, codes or field names differ in {diffs}")
        return "step 1's answers have the same shape, codes and field names on both (ids, times, links and texts left out)"

    def same_render() -> str:
        fa, fb = a / "files" / "same", b / "files" / "same"
        if not (fa / "ffmpeg-scaled.png").exists() or not (fb / "ffmpeg-scaled.png").exists():
            raise NotTestable("a side has no ffmpeg output")
        if (fa / "ffmpeg-scaled.png").read_bytes() != (fb / "ffmpeg-scaled.png").read_bytes():
            raise Fail("the ffmpeg -bitexact outputs differ")
        frames = sorted(p.name for p in (fa / "blender").glob("frame_*.png"))
        other = sorted(p.name for p in (fb / "blender").glob("frame_*.png"))
        if frames != other or not frames:
            raise Fail(f"the frame lists differ: {len(frames)} and {len(other)}")
        values = {n: psnr((fa / "blender" / n).read_bytes(), (fb / "blender" / n).read_bytes()) for n in frames}
        low = {n: round(v, 2) for n, v in values.items() if v < PSNR_MIN}
        if low:
            raise Fail(f"frames under {PSNR_MIN} dB: {low}")
        return f"ffmpeg byte-equal; {len(frames)} Blender frames, lowest PSNR {round(min(values.values()), 2)} dB"

    def long_psnr() -> str:
        fa, fb = a / "files" / "long", b / "files" / "long"
        names = sorted({p.name for p in fa.glob("frame_*.png")} & {p.name for p in fb.glob("frame_*.png")})
        if not names:
            raise NotTestable("no spot frame on both sides (did both walks use the same --frames?)")
        values = {n: round(psnr((fa / n).read_bytes(), (fb / n).read_bytes()), 2) for n in names}
        if min(values.values()) < PSNR_MIN:
            raise Fail(f"spot frames under {PSNR_MIN} dB: {values}")
        return f"spot frames {values} dB"

    row("C.verbs", "the same verb table on both", verbs)
    row("C.answers", "step 3: the same answers on both", answers)
    row("C.same_render", "step 2: same render", same_render)
    row("C.long", "step 2: long frame range, PSNR of the spot frames", long_psnr)
    out.mkdir(parents=True, exist_ok=True)
    write_json_receipt(out / "compare.json", {"kind": "render.passlist_compare.v1", "a": str(a), "b": str(b), "rows": rows})
    failed = sum(1 for r in rows if r["result"] == "fail")
    return 1 if failed else 0


# -- entry --------------------------------------------------------------------------------------------------------------

def clients(need_two: bool = True) -> tuple[Client, Client | None]:
    url, key = os.environ.get("RENDER_URL"), os.environ.get("RENDER_KEY")
    if not url or not key:
        raise SystemExit("set RENDER_URL and RENDER_KEY in the environment (RENDER_KEY_2 for the second tenant)")
    t1 = Client(url, key, os.environ.get("RENDER_SCOPE"), "T1")
    key2 = os.environ.get("RENDER_KEY_2")
    return t1, (Client(url, key2, os.environ.get("RENDER_SCOPE_2"), "T2") if key2 and need_two else None)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    w = sub.add_parser("walk", help="every row the engine can answer")
    w.add_argument("--out", default="out")
    w.add_argument("--frames", type=int, default=2400, help="the long range, frames 1 to N (default 2400)")
    w.add_argument("--fixture", help="the fixture .blend (passlist_scene.py --save); without it the scene is that script")
    w.add_argument("--exec", help="a command prefix that runs a shell command beside the engine, e.g. 'docker exec eng'")
    w.add_argument("--data", help="the engine's data folder as --exec sees it, e.g. /data")
    w.add_argument("--restart", help="a shell command that kills the engine hard and starts it on the same data folder")
    w.add_argument("--cli", help="the command line door, e.g. 'docker exec -e RENDER_URL=http://127.0.0.1:8080 -e RENDER_KEY eng python3 -m render.cli'")
    w.add_argument("--setup-json", help="render setup --json's output on that host")
    w.add_argument("--expect-isolation", help="what the host block must say (user under plain Docker)")
    w.add_argument("--sweep-wait-s", type=int, default=3780, help="seconds after the restart before the sweep is judged (grace 1 h)")
    w.add_argument("--no-neighbours", dest="neighbours", action="store_false", help="no sessions beside the long call")
    w.add_argument("--wait", type=int, default=180, help="seconds /health may take")
    e = sub.add_parser("export", help="write a world's bundle")
    e.add_argument("--world", required=True)
    e.add_argument("--out", default="bundle.rwb")
    e.add_argument("--print-link", action="store_true", help="print only the export's read link (an hour) on stdout")
    i = sub.add_parser("import", help="import a bundle and compare it")
    i.add_argument("--bundle", required=True)
    i.add_argument("--out", default="out/import")
    i.add_argument("--load-each", action="store_true", help="one cheap call per version (every byte hash-checked on load)")
    i.add_argument("--exec")
    i.add_argument("--data")
    c = sub.add_parser("compare", help="two walks side by side")
    c.add_argument("--a", required=True)
    c.add_argument("--b", required=True)
    c.add_argument("--out", default="out/compare")
    args = ap.parse_args()
    if args.mode == "compare":
        return compare_mode(args)
    if args.mode == "walk":
        t1, t2 = clients()
        return Walk(args, t1, t2).walk()
    t1, _ = clients(need_two=False)
    if args.mode == "export":
        return export_mode(args, t1)
    if not hasattr(args, "frames"):
        args.frames = 0
    return import_mode(args, t1)


if __name__ == "__main__":
    sys.exit(main())
