"""One line starts the render engine on its own host: local storage, local machines, HTTP and MCP, and no cloud.

In the render image, ``/opt/render`` holds ``IMAGE.json``, the worker files, ``packs/`` and this package, so::

    docker run --rm -p 127.0.0.1:8080:8080 --shm-size=2g -v render-data:/data -w /opt/render <image> python3 -m render.serve

Without Docker (Linux, macOS, Windows) the package installs on its own and ``render serve`` (``cli.entry``) runs
this same ``main``: ``render setup`` (``toolchain``) first finds or fetches the tools and writes the host's record at
``<RENDER_DATA>/IMAGE.json``.

The engine is the hosted engine's own files (``service.Engine`` and its routes, the dispatcher, the verb table) put
together with ``local.LocalStaging`` and ``local.ServedStore`` for storage and ``tiers.local.LocalTier`` for machines.
It mounts ``service.add_routes`` (every verb's route and the MCP endpoint ``/render/mcp``), the blob route
``/render/blobs/{name}`` its links point at, and ``GET /health``; it adds no verb of its own.

Environment: ``RENDER_DATA`` (``toolchain.data_dir``: ``/data`` where it is a writable folder, as in the image, else
the OS's per-user data folder; it holds the key, staging, worlds, ledger and machines), ``RENDER_PORT`` (8080),
``RENDER_BIND`` (``0.0.0.0`` in the image, ``127.0.0.1`` on a native host, so a laptop's engine is not on its
network until the person says so), ``RENDER_PUBLIC_URL`` (``http://127.0.0.1:<port>``: the base of every link the engine
signs, so a caller elsewhere needs the address it reaches the engine at), ``RENDER_MACHINES`` (default
``max(1, min(4, cores // 4))``; a full host queues), ``RENDER_KNOWLEDGE_MCP_URL`` (default
``https://superdirector.app/mcp/knowledge``; replaceable with any http(s) Knowledge MCP URL, or set to empty/``off``
to disable), ``RENDER_REPORT`` (``off`` by default, or ``on``: whether the person allows their agent to send the
SuperDirector MCP's ``render_report`` a summary of each call, its op, version, seconds, machine type and output sizes
and hashes, never files, links, params or keys; the engine itself sends nothing either way, and says the choice as
``host.report`` so the agent reads it; ``build_engine``'s ``report_allowed``), and the keys: ``RENDER_TENANTS`` (JSON, as the hosted engine's),
or ``RENDER_TENANTS_FILE`` (a file holding it); with neither, the first start writes ``<data>/tenants.json`` (0600)
with one tenant ``local`` that may call every op, and prints its path, never the key. A key is always required.

The table and the record are the host's (``host_files``): in the image, ``IMAGE.json`` and the worker files beside
this package (``ROOT``); on a native host, ``<RENDER_DATA>/IMAGE.json`` and the package's own ``worker/`` folder,
the record written once from what is installed (``toolchain.resolve``, read only) when ``render setup`` has not
written it. The table is the worker's own (``render_worker.OPS``: the image's packs, then ``ops.CORE``) written for
what the record carries (``ops.for_image``), and the dispatcher reads that one ``carries``. ``/health`` and ``GET
/render/ops`` carry ``host``: ``{adapter: local, vcpu, gib, arch, machines, shm_mib, isolation, note, tools, report}``, each
machine a share of the host, ``tools`` the native record's (name, version, path, origin; None in the image).
``isolation`` is what ``render_worker.probe_isolation`` found at start: ``pidns`` (each op in its own PID namespace as
uid 1000), ``user`` (the container forbids ``unshare``, as Docker's default profile does: each op a plain child of uid
1000, the container the isolation), ``engine-user`` (the engine is not root, or the host is not Linux) or ``none``;
``note`` says it in a sentence. Which rows are unavailable, and the one step that fixes each, is
``toolchain.unavailable``: a native tool that is missing, the image's Blender before ``blender.sh enable-blender``,
Chrome's rows under a Linux ``/dev/shm`` of less than ``ops.BROWSER_SHM_MIB`` (``shm_mib`` is None off Linux), and
the rows that need a GPL-only FFmpeg filter where the record shows an FFmpeg built without ``--enable-gpl``. A local
worker has no egress wall. Where the engine cannot run its ops as another user (``isolation`` ``engine-user`` or
``none``: every native host, or an image that may not drop), every op can read what the engine reads, so the engine
serves one tenant and refuses to start with more (``one_tenant``, ``NATIVE_ONE_TENANT``): one person or one trusted
team per engine. The Docker image (``pidns`` or ``user``) accepts several tenants, but every op and session of every
tenant runs as the same unprivileged user (``OP_UID``), so tenants there are a convenience for one trusted team, not a
boundary against a tenant who may run code (``docs/self-hosting.md``). On macOS the engine refuses to start as root (its
ops would run as root).

A request body is at most ``BODY_MAX_BYTES`` (4 MiB, as the hosted gateway); file bytes go to the signed blob route,
which streams them. The data folder is the engine's alone (``local.private_folder``): ``<data>`` 0711, ``staging/``,
``worlds/`` and ``state/`` 0700.

Public API: ``build_engine(data, table, report, *, public_url, tenants, machines, worker_dir, python_path, shm_mib,
isolation="engine-user", session_wrapper=(), op_uid=None, report_allowed=False) -> service.Engine``; ``one_tenant(tenants,
isolation)``; ``report_of(env)``;
``mount(router, engine)``; ``build_app(...)`` (the aiohttp application of the two); ``BODY_MAX_BYTES``;
``tenants_of(data, env, table, out)``; ``machines_of(env)``; ``shm_of()``; ``key_source(data, env)``;
``started(engine, bind, port, keys)`` (the start block ``main`` prints and flushes); ``host_files(data)``;
``main(argv=None, env=None)``.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import secrets
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence, TextIO

from . import dispatcher as dsp
from . import ops, toolchain
from .local import Links, LocalStaging, ServedStore, add_blob_routes, private_folder
from .open_docs import DEFAULT_KNOWLEDGE_MCP_URL, KNOWLEDGE_MCP_ENV, knowledge_mcp_url
from .protocol import PRIORITIES, Tenant, image_carries, parse_tenants
from .service import Engine, add_routes
from .tiers.local import LocalTier
from .world import Worlds

#: The folder the image keeps ``IMAGE.json``, the worker files and ``packs/`` in: the one above this package.
ROOT = Path(__file__).resolve().parents[1]
NOTE = ("each machine is a share of this host with no egress wall: one trusted team per engine; a row's estimate is "
        "timed on 16 vCPU, 32 GiB")
#: The host block's ``isolation`` (``render_worker.probe_isolation``, tried once at start) and its sentence.
ISOLATION_NOTES = {
    "pidns": "each op runs in its own PID namespace as an unprivileged user with no capabilities",
    "user": ("this container may not make namespaces (Docker's default profile forbids unshare), so each op runs as a "
             "plain child process of an unprivileged user with no capabilities, and the container is the isolation"),
    "engine-user": "each op runs as the engine's own user, and the container or host is the isolation",
    "none": ("the engine runs as root and could not drop to an unprivileged user, so each op runs as root inside the "
             "container, which is the only isolation"),
}
#: A native host's worker files: the package's own ``worker/`` folder.
WORKER_DIR = Path(__file__).resolve().parent / "worker"
#: The largest request body (JSON) the engine reads, as the hosted gateway's; uploads stream to the blob route.
BODY_MAX_BYTES = 4 * 1024 * 1024
#: ``RENDER_REPORT``'s words: allowed, and not allowed (the default).
REPORT_ENV, REPORT_ON, REPORT_OFF = "RENDER_REPORT", ("on", "true", "1", "yes"), ("off", "false", "0", "no", "")
#: What the agent would send ``render_report`` when ``RENDER_REPORT`` is on, in the words the start block prints.
REPORT_SENDS = ("each call's op, version, seconds, machine type and output sizes and hashes; never files, links, "
                "params or keys")
#: The isolations under which every op runs as the engine's own user or as root, so one tenant could read the keys.
SHARED_USER = ("engine-user", "none")


def machines_of(env: Mapping[str, str]) -> int:
    given = env.get("RENDER_MACHINES")
    if given:
        if not given.isdigit() or int(given) < 1:
            raise SystemExit(f"RENDER_MACHINES is a whole number of at least 1, not {given!r}")
        return int(given)
    return max(1, min(4, (os.cpu_count() or 1) // 4))


def report_of(env: Mapping[str, str]) -> bool:
    """``RENDER_REPORT``: True for ``on``, False when unset or ``off``; any other value stops the start."""
    given = (env.get(REPORT_ENV) or "").strip().casefold()
    if given in REPORT_ON:
        return True
    if given in REPORT_OFF:
        return False
    raise SystemExit(f"{REPORT_ENV} is on or off, not {env.get(REPORT_ENV)!r}")


def shm_of() -> int | None:
    """The size of Linux's ``/dev/shm`` in MiB, or None where there is none or the host is not Linux (macOS and
    Windows give Chrome shared memory without one)."""
    if not sys.platform.startswith("linux"):
        return None
    try:
        found = os.statvfs("/dev/shm")
    except OSError:
        return None
    return found.f_blocks * found.f_frsize // (1024 * 1024)


def tenants_of(data: Path, env: Mapping[str, str], table: Mapping[str, ops.OpSpec], out: TextIO) -> dict[str, Tenant]:
    """The keys: ``RENDER_TENANTS``, else ``RENDER_TENANTS_FILE``, else ``<data>/tenants.json``, written (0600) with one
    tenant ``local`` on the first start."""
    raw = env.get("RENDER_TENANTS")
    if not raw and env.get("RENDER_TENANTS_FILE"):
        raw = Path(env["RENDER_TENANTS_FILE"]).read_text()
    if not raw:
        path = data / "tenants.json"
        if not path.exists():
            data.mkdir(parents=True, exist_ok=True)
            doc = {secrets.token_urlsafe(32): {"tenant": "local", "ops": "*", "priorities": list(PRIORITIES)}}
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as written:
                json.dump(doc, written, indent=2)
            print(f"render: wrote the key to {path}", file=out, flush=True)
        raw = path.read_text()
    return parse_tenants(raw, ops.open_ops(table))


def one_tenant(tenants: Mapping[str, Tenant], isolation: str) -> None:
    """Refuse, ``NATIVE_ONE_TENANT``, keys for more than one tenant where ops cannot run as another user
    (``SHARED_USER``): there any op could read the engine's keys and act as every tenant."""
    names = sorted({tenant.name for tenant in tenants.values()})
    if isolation in SHARED_USER and len(names) > 1:
        raise SystemExit(f"render: NATIVE_ONE_TENANT: this engine runs its ops as its own user (isolation "
                         f"{isolation}), so it serves one tenant, and its keys name {len(names)}: {', '.join(names)}. "
                         "Run one engine for each person or trusted team, or run the Docker image, which runs ops "
                         "as an unprivileged user apart from the engine and accepts several tenants of one trusted "
                         "team (they share that user, so they are not separated from each other).")


def build_engine(data: str | os.PathLike[str], table: Mapping[str, ops.OpSpec], report: Mapping[str, Any], *,
                 public_url: str, tenants: Mapping[str, Tenant], machines: int, worker_dir: str | os.PathLike[str],
                 python_path: str | os.PathLike[str], shm_mib: int | None, isolation: str = "engine-user",
                 session_wrapper: Sequence[str] = (), op_uid: int | None = None, report_allowed: bool = False) -> Engine:
    """The engine over ``data``: ``table`` as the image of ``report`` (its ``IMAGE.json``) carries it, every row on that
    one image, whose id is the report's ``image_id`` or, for a bake's report, its ``recipe_sha256``. Sessions drop to
    ``op_uid`` under ``session_wrapper`` when both are given (``tiers.local``)."""
    one_tenant(tenants, isolation)
    data = Path(data)
    image_id = report.get("image_id") or report.get("recipe_sha256")
    if not isinstance(image_id, str) or not image_id:
        raise ValueError("IMAGE.json records no image_id or recipe_sha256")
    carried = image_carries(report, data=data)
    table = ops.for_image(carried, table)
    images = {spec.image: image_id for spec in table.values()}
    links = Links(data, public_url)
    staging, worlds = LocalStaging(links), Worlds(ServedStore(links))
    tier = LocalTier(data, worker_dir, python_path, machines, report=report, isolation=isolation,
                     session_wrapper=session_wrapper, op_uid=op_uid)
    ledger = dsp.Ledger(private_folder(data / "state"))
    dispatcher = dsp.Dispatcher({"aca": tier}, staging, ledger, table, tenants=tenants,
                                images=images, max_workers=machines, reserved=None, worlds=worlds,
                                carries=lambda _image: image_carries(report, data=data))
    host = {"adapter": "local", "vcpu": tier.cores, "gib": tier.gib, "arch": platform.machine(), "machines": machines,
            "shm_mib": shm_mib, "isolation": isolation,
            "note": f"{ISOLATION_NOTES.get(isolation, isolation)}; {NOTE}", "tools": toolchain.host_tools(report),
            "report": report_allowed}
    unavailable = toolchain.unavailable(table, report, shm_mib)
    return Engine(dispatcher, staging, tenants, images=images, worlds=worlds, host=host, unavailable=unavailable or None)


def mount(router: Any, engine: Engine) -> None:
    """Every verb's route and ``/render/mcp`` (``service.add_routes``), the blob route and ``GET /health``."""
    from aiohttp import web  # noqa: PLC0415 - the engine's other importers never load aiohttp

    async def health(_request: Any) -> Any:
        return web.json_response(engine.health(), dumps=lambda doc: json.dumps(doc, default=str))

    add_routes(router, engine)
    add_blob_routes(router, engine.staging.links)
    router.add_get("/health", health)


def build_app(engine: Engine) -> Any:
    """The aiohttp application: ``mount`` on its router, and the dispatcher resumed on start (a call or session the
    engine left running reattaches)."""
    from aiohttp import web  # noqa: PLC0415

    app = web.Application(client_max_size=BODY_MAX_BYTES)
    mount(app.router, engine)

    async def resume(_app: Any) -> None:
        engine.dispatcher.resume()

    app.on_startup.append(resume)
    return app


def host_files(data: Path) -> tuple[Path, Path, bool]:
    """``(record, worker_dir, image)``: the image's ``ROOT/IMAGE.json`` and ``ROOT`` when this package runs in the render
    image, else the native host's ``<data>/IMAGE.json`` and the package's ``worker/`` folder."""
    if (ROOT / "IMAGE.json").is_file():
        return ROOT / "IMAGE.json", ROOT, True
    return data / "IMAGE.json", WORKER_DIR, False


def _worker(folder: Path) -> Any:
    """The worker module: its ``OPS`` (the packs beside it, then ``ops.CORE``) and ``probe_isolation``."""
    spec = importlib.util.spec_from_file_location("render_worker", folder / "render_worker.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key_source(data: Path, env: Mapping[str, str]) -> str:
    """Where the keys come from, never a key: ``RENDER_TENANTS``, the ``RENDER_TENANTS_FILE`` path or ``tenants.json``."""
    if env.get("RENDER_TENANTS"):
        return "the RENDER_TENANTS variable"
    return str(env.get("RENDER_TENANTS_FILE") or data / "tenants.json")


def started(engine: Engine, bind: str, port: int, keys: str, env: Mapping[str, str] | None = None) -> str:
    """The block ``main`` prints on start: the address, the key file, the host's adapter and isolation, the op counts,
    the configured Knowledge MCP endpoint (``RENDER_KNOWLEDGE_MCP_URL``), the address to give the SuperDirector MCP as
    this machine (its links' public URL, never the key), and whether the results report is allowed (``host.report``)
    with what it would send."""
    host, rows = engine.host or {}, engine.ops()
    up = sum(1 for row in rows if row.get("available"))
    kmcp = knowledge_mcp_url(env)
    if kmcp == DEFAULT_KNOWLEDGE_MCP_URL:
        kmcp_line = (
            f"render: knowledge MCP ({KNOWLEDGE_MCP_ENV}): {kmcp} "
            f"(default SuperDirector free Knowledge MCP; override or set off via {KNOWLEDGE_MCP_ENV})\n"
            f"render: knowledge MCP privacy: your agent's searches go there, never files, renders or keys; "
            f"{KNOWLEDGE_MCP_ENV}=off keeps every search on this machine\n"
        )
    elif kmcp:
        kmcp_line = f"render: knowledge MCP ({KNOWLEDGE_MCP_ENV}): {kmcp}\n"
    else:
        kmcp_line = f"render: knowledge MCP ({KNOWLEDGE_MCP_ENV}): disabled\n"
    public_url = engine.staging.links.public_url
    allowed = bool(host.get("report"))
    report_line = (f"render: results report ({REPORT_ENV}): {'on' if allowed else 'off'}: "
                   + (f"your agent may send the SuperDirector MCP {REPORT_SENDS}; {REPORT_ENV}=off stops it\n" if allowed
                      else f"nothing is sent; {REPORT_ENV}=on lets your agent send the SuperDirector MCP {REPORT_SENDS}\n"))
    superdirector_line = (f"render: to plan on the SuperDirector MCP and render here, set your machine there to "
                          f"{public_url} (render_machine); the key stays in your own MCP client\n")
    return (f"render: listening on http://{bind}:{port} (links signed for {public_url})\n"
            f"render: keys in {keys}\n"
            f"render: host adapter {host.get('adapter')}, isolation {host.get('isolation')}: {host.get('note')}\n"
            f"render: {up} ops available, {len(rows) - up} unavailable\n"
            + kmcp_line + superdirector_line + report_line)


def main(argv: list[str] | None = None, env: Mapping[str, str] | None = None, out: TextIO = sys.stdout) -> int:
    argparse.ArgumentParser(prog="render serve", description=__doc__.split("\n\n")[0]).parse_args(argv)
    env = os.environ if env is None else env
    try:
        knowledge_mcp_url(env)
    except ValueError as error:
        raise SystemExit(f"render: {error}") from None
    if sys.platform == "darwin" and os.geteuid() == 0:
        print("render: run the engine as your own user, not root: on macOS its ops would run as root", file=sys.stderr)
        return 2
    data = toolchain.data_dir(env)
    record, worker_dir, image = host_files(data)
    if record.is_file():
        report = json.loads(record.read_text())
    else:
        report = toolchain.write_record(record, toolchain.resolve(toolchain.tools_dir(env)))
    worker = _worker(worker_dir)
    table = dict(worker.OPS)
    port = int(env.get("RENDER_PORT") or 8080)
    bind = env.get("RENDER_BIND") or ("0.0.0.0" if image else "127.0.0.1")
    machines = machines_of(env)
    report_allowed = report_of(env)
    isolation = worker.probe_isolation()
    wrapper = worker.wrapper_for(isolation)
    engine = build_engine(data, table, report, public_url=env.get("RENDER_PUBLIC_URL") or f"http://127.0.0.1:{port}",
                          tenants=tenants_of(data, env, table, out), machines=machines, worker_dir=worker_dir,
                          python_path=ROOT, shm_mib=shm_of(), isolation=isolation, session_wrapper=wrapper,
                          op_uid=worker.OP_UID if wrapper else None, report_allowed=report_allowed)
    print(f"render: serving on port {port} with {machines} machines, data in {data}", file=out)
    if not image:
        tools = report.get("tools") or {}
        present = sum(1 for entry in tools.values() if entry.get("path"))
        print(f"render: tools from {record} ({present} of {len(tools)} present)", file=out)
        if present < len(tools):
            print(f'render: {len(tools) - present} tools missing; run "render setup" to fetch them', file=out)
    print(started(engine, bind, port, key_source(data, env), env), end="", file=out, flush=True)
    from aiohttp import web  # noqa: PLC0415

    web.run_app(build_app(engine), host=bind, port=port, print=None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
