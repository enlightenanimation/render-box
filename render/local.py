"""A local engine's storage: one folder, ``<data>``, served by the engine itself (design rule 6).

The hosted engine keeps per-call files in the ``render-staging`` container and worlds in ``render-worlds``
(``staging.py``); a local engine keeps both under one folder and serves them on its own address, so a worker reads
and writes them exactly as it reads and writes Blob links. The hosted engine never constructs anything here.

Everything here is the engine's alone: ``<data>`` is 0711 (an op may pass through it to its own machine folder and the
tools under ``.engine/``, never list it), ``staging/`` and ``worlds/`` are 0700 and every file the engine writes in
them is 0600, so an op, which runs as another user wherever the engine can drop to one, reaches its inputs only by its
call's links and writes only its own call folder (``private_folder``).

Layout under ``<data>``:

- ``secret``: 32 random bytes (mode 0600), made on first start, that sign every link.
- ``staging/``: ``in/<tenant>/<scope>/<sha256>`` (uploads, ``protocol.upload_blob``), ``copy/<tenant>/<call>/<sha256>``
  (inputs copied in for one call), ``out/<tenant>/<scope>/<call_id>/a<n>/<k>`` (output slots,
  ``protocol.output_blob``) and ``calls/<call_id>/a<n>/result.json`` (result slots), as in the hosted staging. A
  staging file older than a day is deleted when the engine starts and at most hourly after (the hosted container's
  lifecycle rule).
- ``worlds/``: the world store's objects (``blobs/...`` and ``worlds/...``, ``world.Worlds``).

A link is ``<public_url>/render/blobs/<name>?exp=<unix>&p=<r|w|a>&sig=<hex>``, ``name`` the file's path under
``<data>`` (``staging/...`` or ``worlds/...``, nothing else is served), ``p`` what it allows (read, one whole PUT,
appends) and ``sig`` the HMAC-SHA256 of ``name``, ``exp`` and ``p`` under the secret. The route (``BlobRoute``,
which ``add_blob_routes`` mounts) answers GET with ranges, one whole PUT (``x-ms-blob-type: BlockBlob``) and
``PUT ...&comp=appendblock`` with the ``x-ms-blob-condition-appendpos`` and ``-maxsize`` conditions, as the worker's
transport speaks to Blob.

``ServedStore`` reads two kinds of link only: an https link to a public name, and a link on its own route to the
caller's own staging (``ServedStore.source``, the hosted store's rule), which it resolves to the local file and copies
directly. It never reads ``file:``. Every copy from outside the engine
(an input copied into staging, a world file or bundle by link) goes through ``public_open``: https only, no proxy, a
redirect only to another https link to a public name, and the connection made only to an address that is public,
checked on the very addresses it connects to (so a name that answers a private address on a second lookup still
cannot reach one): never loopback, private, link-local, shared, multicast, reserved or a cloud metadata address.
A refused address is ``PrivateAddress``.

Public API: ``Links(data, public_url, *, clock=time.time)`` (``url``, ``sign``, ``name_of``, ``check``, ``verify``,
``path``); ``LocalStaging(links, *, clock=time.time, pool=None, copy_pool=None, opener=public_open)``,
the hosted ``staging.Staging``'s methods (``host``, ``url``, ``blob_of``, ``upload_slots``, ``stage_inputs``,
``output_slots``, ``result_slot``, ``read``, ``drop``, ``read_links``, ``compose``, ``foreign``) plus ``issued(url)``
and ``sweep()``;
``ServedStore(links, *, opener=public_open)``, a ``world.WorldStore``; ``public_open(url, timeout)``,
``public_address(ip)``, ``PrivateAddress``, ``refused_address(error)``; ``private_folder(path, mode)``;
``BlobRoute(links)`` (``read``, ``upload``, ``append``, refusing with ``Refused(status, code)``) and
``add_blob_routes(router, links)``; ``ROUTE``, ``STAGING_KEEP_S``, ``SWEEP_EVERY_S``.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import http.client
import ipaddress
import os
import secrets
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import Executor
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from .protocol import (COPY_MAX_BYTES, INPUT_MAX_BYTES, OUTPUT_MAX_BYTES, RESULT_MAX_BYTES, UPLOAD_TTL_S, Input,
                       RenderRefusal, checked_uploads, https_host, iso, output_blob, own_staging, tls_roots,
                       upload_blob, upload_scope, valid_path)
from .world import FolderStore, StoreError, copy_bytes, open_range, unreadable

ROUTE = "/render/blobs/"
#: The folders under ``<data>`` the route serves.
SERVED = ("staging/", "worlds/")
STAGING_KEEP_S = 24 * 3600
SWEEP_EVERY_S = 3600
COPY_TIMEOUT_S = 900
CHUNK_BYTES = 1024 * 1024
#: The largest block one append may carry (Blob's own bound; the worker appends 4 MiB at a time).
APPEND_BLOCK_MAX_BYTES = 4 * 1024 * 1024
#: A file the engine writes under ``staging/`` (``_create``), and the folders it keeps private.
FILE_MODE, FOLDER_MODE = 0o600, 0o700
#: ``<data>`` itself: passable, never listable, so an op reaches its own machine folder and ``.engine/`` by name.
DATA_MODE = 0o711
#: Addresses no copy connects to although the address itself is global: the cloud hosts' metadata and wire servers.
METADATA_ADDRESSES = frozenset({"168.63.129.16", "169.254.169.254", "169.254.170.2", "100.100.100.200",
                                "fd00:ec2::254"})
#: Maximum number of HTTPS redirects followed for a caller-named URL input.
MAX_REDIRECT_HOPS = 3
REDIRECT_STATUSES = frozenset({301, 302, 303, 307, 308})


def private_folder(path: Path, mode: int = FOLDER_MODE) -> Path:
    """``path`` made when missing and set to ``mode`` (0700, or ``DATA_MODE`` for ``<data>``) whatever the umask."""
    path.mkdir(parents=True, exist_ok=True, mode=mode)
    os.chmod(path, mode)
    return path


def _create(path: Path) -> Any:
    """A new file at ``path`` (a fresh part name), 0600 whatever the umask, open for binary writing."""
    return os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, FILE_MODE), "wb")


class PrivateAddress(OSError):
    """A copy refused before it connected: its link, or a redirect, leads somewhere the engine does not read."""


def public_address(address: str) -> bool:
    """Whether ``address`` (an IP as ``getaddrinfo`` answers it) is one a copy may connect to: global, not multicast,
    not a cloud metadata address; an IPv4 address written as IPv6 is judged as itself."""
    try:
        ip = ipaddress.ip_address(address.split("%", 1)[0])
    except ValueError:
        return False
    if isinstance(ip, ipaddress.IPv6Address):
        if ip in SITE_LOCAL:
            return False
        # An IPv4 address inside IPv6 is judged as itself: mapped (::ffff:a.b.c.d), compatible (::a.b.c.d), NAT64
        # (64:ff9b::a.b.c.d) and 6to4 (2002:a.b.c.d::), each of which Python's is_global may call global.
        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        elif ip.sixtofour is not None:
            ip = ip.sixtofour
        elif any(ip in net for net in EMBEDS_IPV4):
            ip = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
    return ip.is_global and not ip.is_multicast and str(ip) not in METADATA_ADDRESSES


#: IPv6 ranges whose low 32 bits are an IPv4 address (``public_address``), and the deprecated site-local range.
EMBEDS_IPV4 = (ipaddress.ip_network("::/96"), ipaddress.ip_network("64:ff9b::/96"))
SITE_LOCAL = ipaddress.ip_network("fec0::/10")


def _public_connection(address: tuple[str, int], timeout: Any = socket._GLOBAL_DEFAULT_TIMEOUT,
                       source_address: Any = None, *_args: Any, **_kwargs: Any) -> socket.socket:
    """``socket.create_connection`` for a copy: every address the name resolves to must be public, and the socket
    connects only to those very addresses, so no second lookup can turn the name private (DNS rebinding)."""
    host, port = address
    found = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    refused = [row[4][0] for row in found if not public_address(row[4][0])]
    if not found or refused:
        raise PrivateAddress(f"{host} leads to {refused[0] if refused else 'no address'}, which this engine does not "
                             "read: name a link on a public https host")
    error: OSError | None = None
    for family, kind, proto, _name, sockaddr in found:
        sock = socket.socket(family, kind, proto)
        try:
            if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
                sock.settimeout(timeout)
            if source_address:
                sock.bind(source_address)
            sock.connect(sockaddr)
            return sock
        except OSError as failed:
            error = failed
            sock.close()
    raise error or OSError(f"{host}: no address answered")


class _PublicHTTPSConnection(http.client.HTTPSConnection):
    """An HTTPS connection to a public address only, verified against the public roots (``protocol.tls_roots``),
    never the machine's own store: the gateway's image trusts only Microsoft's roots, so a caller's link on Hugging
    Face failed every copy with ``SSLCertVerificationError`` (10 Dec 2026). The roots replace any context a caller
    hands it: from Python 3.13 ``urllib``'s HTTPS handler always hands one, the machine's own store (the farm's first
    round, 14 Dec 2026)."""

    def __init__(self, *args: Any, hop: int = 0, **kwargs: Any) -> None:
        kwargs["context"] = tls_roots()
        super().__init__(*args, **kwargs)
        self._hop = hop
        self._create_connection = self._connect_public

    def _connect_public(self, address: tuple[str, int], timeout: Any = socket._GLOBAL_DEFAULT_TIMEOUT,
                        source_address: Any = None) -> socket.socket:
        try:
            return _public_connection(address, timeout, source_address)
        except PrivateAddress as error:
            if self._hop > 0:
                raise PrivateAddress(f"redirect hop {self._hop}: {error}") from None
            raise


class _PublicHTTPSHandler(urllib.request.HTTPSHandler):
    def https_open(self, req: Any) -> Any:
        hop = int(getattr(req, "_redirect_hop", 0))
        return self.do_open(lambda *a, **kw: _PublicHTTPSConnection(*a, hop=hop, **kw), req, context=tls_roots())


class _HttpsRedirects(urllib.request.HTTPRedirectHandler):
    """A redirect followed only to another https link to a public name (and then only to a public address),
    at most ``max_hops`` times, naming the hop on every refusal."""

    def __init__(self, *, max_hops: int = MAX_REDIRECT_HOPS,
                 hop_check: Callable[[str, int], bool] | None = None) -> None:
        self.max_hops = max_hops
        self.max_redirections = max_hops
        self.hop_check = hop_check

    def _validate_target(self, req: Any, newurl: str) -> tuple[int, str]:
        hop = int(getattr(req, "_redirect_hop", 0)) + 1
        if hop > self.max_hops:
            raise PrivateAddress(f"redirect hop {hop}: exceeded maximum {self.max_hops} redirects")
        if not newurl or not newurl.strip():
            raise PrivateAddress(f"redirect hop {hop}: redirect missing Location header")
        target = urllib.parse.urljoin(req.full_url, newurl.strip())
        if https_host(target) is None:
            raise PrivateAddress(f"redirect hop {hop}: destination is not an https link to a public name, "
                                 "which this engine does not read")
        try:
            _ = urllib.parse.urlsplit(target).port
        except ValueError:
            raise PrivateAddress(f"redirect hop {hop}: destination has an invalid port") from None
        if self.hop_check is not None and not self.hop_check(target, hop):
            raise PrivateAddress(f"redirect hop {hop}: destination is not allowed for this caller")
        return hop, target

    def http_error_302(self, req: Any, fp: Any, code: int, msg: str, headers: Any) -> Any:
        location = ""
        if headers is not None:
            for k, v in headers.items():
                if k.lower() in ("location", "uri"):
                    location = v
                    break
        self._validate_target(req, location)
        return super().http_error_302(req, fp, code, msg, headers)

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
        hop, target = self._validate_target(req, newurl)
        next_req = super().redirect_request(req, fp, code, msg, headers, target)
        if next_req is not None:
            next_req._redirect_hop = hop  # type: ignore[attr-defined]
        return next_req


def refused_address(error: BaseException) -> PrivateAddress | None:
    """The ``PrivateAddress`` behind a failed copy: raised itself (a redirect), or as the reason urllib gives (a
    connection), else None."""
    if isinstance(error, PrivateAddress):
        return error
    reason = getattr(error, "reason", None)
    return reason if isinstance(reason, PrivateAddress) else None


def public_open(url: Any, timeout: float = COPY_TIMEOUT_S, *, max_hops: int = MAX_REDIRECT_HOPS,
                hop_check: Callable[[str, int], bool] | None = None) -> Any:
    """``urllib.request.urlopen`` for a copy from outside the engine (module docstring): https alone (no ``http:``,
    ``file:``, ``ftp:`` or ``data:`` handler), no proxy from the environment, redirects by ``_HttpsRedirects`` (at most
    ``max_hops``), every connection by ``_public_connection``."""
    if isinstance(url, str) and https_host(url) is not None and hop_check is not None and not hop_check(url, 0):
        raise PrivateAddress("its link is not allowed for this caller")
    opener = urllib.request.OpenerDirector()
    for handler in (_PublicHTTPSHandler(), _HttpsRedirects(max_hops=max_hops, hop_check=hop_check),
                    urllib.request.HTTPDefaultErrorHandler(), urllib.request.HTTPErrorProcessor(),
                    urllib.request.UnknownHandler()):
        opener.add_handler(handler)
    return opener.open(url, timeout=timeout)


def _head_probe(url: str, timeout: float, hop: int) -> tuple[int, Mapping[str, str]]:
    parts = urllib.parse.urlsplit(url)
    host = parts.hostname or ""
    try:
        port = parts.port or 443
    except ValueError:
        prefix = f"redirect hop {hop}: " if hop > 0 else ""
        raise PrivateAddress(f"{prefix}destination has an invalid port") from None
    target = parts.path or "/"
    if parts.query:
        target = f"{target}?{parts.query}"
    for method, extra_headers in (("HEAD", {}), ("GET", {"Range": "bytes=0-0"})):
        conn = _PublicHTTPSConnection(host, port, timeout=timeout, hop=hop)
        try:
            conn.request(method, target, headers={"User-Agent": "render-box/1", **extra_headers})
            resp = conn.getresponse()
            resp.read(1024)
            hdrs = {k.lower(): v for k, v in resp.getheaders()}
            if method == "HEAD" and resp.status in (405, 501):
                continue
            return resp.status, hdrs
        finally:
            conn.close()
    return 405, {}


def resolve_public_url(url: str, *, timeout: float = COPY_TIMEOUT_S, max_hops: int = MAX_REDIRECT_HOPS,
                       hop_check: Callable[[str, int], bool] | None = None,
                       probe: Callable[[str, float, int], tuple[int, Mapping[str, str]]] | None = None) -> str:
    """Follow up to ``max_hops`` HTTPS redirects on ``url``, validating every hop against the same https + public-host
    + public-IP + ``hop_check`` rules as the first address. Refusals raise ``PrivateAddress`` naming the hop."""
    if not isinstance(url, str) or https_host(url) is None:
        raise PrivateAddress("its link is not an https link to a public name, which this engine does not read")
    try:
        _ = urllib.parse.urlsplit(url).port
    except ValueError:
        raise PrivateAddress("its link has an invalid port") from None
    if hop_check is not None and not hop_check(url, 0):
        raise PrivateAddress("its link is not allowed for this caller")
    do_probe = probe or _head_probe
    deadline = time.monotonic() + max(0.5, float(timeout))
    current = url
    for hop in range(0, max_hops + 1):
        remaining = max(0.5, deadline - time.monotonic())
        status, headers = do_probe(current, remaining, hop)
        if status not in REDIRECT_STATUSES:
            return current
        next_hop = hop + 1
        if next_hop > max_hops:
            raise PrivateAddress(f"redirect hop {next_hop}: exceeded maximum {max_hops} redirects")
        location = {k.lower(): v for k, v in headers.items()}.get("location", "").strip()
        if not location:
            raise PrivateAddress(f"redirect hop {next_hop}: redirect missing Location header")
        target = urllib.parse.urljoin(current, location)
        if https_host(target) is None:
            raise PrivateAddress(f"redirect hop {next_hop}: destination is not an https link to a public name, "
                                 "which this engine does not read")
        try:
            _ = urllib.parse.urlsplit(target).port
        except ValueError:
            raise PrivateAddress(f"redirect hop {next_hop}: destination has an invalid port") from None
        if hop_check is not None and not hop_check(target, next_hop):
            raise PrivateAddress(f"redirect hop {next_hop}: destination is not allowed for this caller")
        current = target
    raise PrivateAddress(f"redirect hop {max_hops + 1}: exceeded maximum {max_hops} redirects")


def _secret(path: Path) -> bytes:
    """The signing secret at ``path``, made (mode 0600) when there is none."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return path.read_bytes()
    with os.fdopen(fd, "wb") as out:
        out.write(secrets.token_bytes(32))
    return path.read_bytes()


class Links:
    """Signed links to the files under ``data``, served at ``public_url`` + ``ROUTE``."""

    def __init__(self, data: str | os.PathLike[str], public_url: str, *, clock: Callable[[], float] = time.time) -> None:
        self.data, self.public_url, self.clock = Path(data), public_url.rstrip("/"), clock
        private_folder(self.data, DATA_MODE)
        self._secret = _secret(self.data / "secret")

    def _mac(self, name: str, exp: str, permission: str) -> str:
        return hmac.new(self._secret, f"{name}\n{exp}\n{permission}".encode(), hashlib.sha256).hexdigest()

    def url(self, name: str) -> str:
        return f"{self.public_url}{ROUTE}{urllib.parse.quote(name, safe='/')}"

    def sign(self, name: str, permission: str, ttl_s: int) -> tuple[str, float]:
        """A link to ``name`` allowing ``permission`` (``r``, ``w`` or ``a``) for ``ttl_s``, and its expiry."""
        expiry = int(self.clock()) + int(ttl_s)
        query = urllib.parse.urlencode({"exp": expiry, "p": permission, "sig": self._mac(name, str(expiry), permission)})
        return f"{self.url(name)}?{query}", float(expiry)

    def name_of(self, url: Any) -> str | None:
        """The served name a link on this engine's route names, signed or not, or None for any other link."""
        if not isinstance(url, str) or len(url) > 8192:
            return None
        base = f"{self.public_url}{ROUTE}"
        head = url.split("?", 1)[0]
        if not head.startswith(base):
            return None
        name = urllib.parse.unquote(head[len(base):])
        return name if valid_path(name) and name.startswith(SERVED) else None

    def check(self, name: str, query: Mapping[str, str], permission: str) -> bool:
        """Whether ``query`` signs ``name`` for ``permission`` and has not expired."""
        exp, sig = str(query.get("exp") or ""), str(query.get("sig") or "")
        if not exp.isdigit() or query.get("p") != permission or int(exp) <= self.clock():
            return False
        return valid_path(name) and name.startswith(SERVED) and hmac.compare_digest(sig, self._mac(name, exp, permission))

    def verify(self, url: Any, permission: str) -> str | None:
        """The served name of a link this engine signed for ``permission`` that has not expired, else None."""
        name = self.name_of(url)
        if name is None:
            return None
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        return name if self.check(name, query, permission) else None

    def path(self, name: str) -> Path:
        return self.data / name


def _size(path: Path) -> int | None:
    return path.stat().st_size if path.is_file() else None


class LocalStaging:
    """The engine's staging area as one folder, ``<data>/staging``: what the dispatcher and the service ask of the
    hosted ``staging.Staging``, with the same names and answers. Blocking work runs in ``pool``, copies in
    ``copy_pool``."""

    def __init__(self, links: Links, *, clock: Callable[[], float] = time.time, pool: Executor | None = None,
                 copy_pool: Executor | None = None,
                 opener: Callable[..., Any] = public_open) -> None:
        self.links, self.clock, self.pool, self.opener = links, clock, pool, opener
        self.copy_pool = copy_pool if copy_pool is not None else pool
        self.root = private_folder(links.data / "staging")
        self._swept: float | None = None
        self.sweep()

    @property
    def host(self) -> str:
        return (urllib.parse.urlsplit(self.links.public_url).hostname or "").lower()

    def url(self, blob: str) -> str:
        return self.links.url(f"staging/{blob}")

    def _path(self, blob: str) -> Path:
        return self.root / blob

    def _sign(self, blob: str, permission: str, ttl_s: int) -> tuple[str, float]:
        return self.links.sign(f"staging/{blob}", permission, ttl_s)

    async def _off(self, fn: Callable[[], Any], pool: Executor | None = None) -> Any:
        return await asyncio.get_running_loop().run_in_executor(pool or self.pool, fn)

    # -- retention ------------------------------------------------------------------------------------------------

    def sweep(self) -> int:
        """Delete every staging file older than ``STAGING_KEEP_S``; the count deleted."""
        self._swept, cutoff, gone = self.clock(), self.clock() - STAGING_KEEP_S, 0
        for path in self.root.rglob("*"):
            try:
                if path.is_file() and path.stat().st_mtime < cutoff:
                    path.unlink()
                    gone += 1
            except FileNotFoundError:
                continue
        return gone

    def _sweep_due(self) -> None:
        if self._swept is None or self.clock() - self._swept >= SWEEP_EVERY_S:
            self.sweep()

    # -- what the engine asks -------------------------------------------------------------------------------------

    def issued(self, url: Any) -> bool:
        """Whether a link is on this engine's own blob route: what the input and slot checks take besides https."""
        return self.links.name_of(url) is not None

    def blob_of(self, url: str, tenant: str, scope: Any) -> str | None:
        """The staging blob a link names when it is this tenant's own upload or output in ``scope``, else None
        (``protocol.own_staging``)."""
        name = self.links.name_of(url)
        if name is None or not name.startswith("staging/"):
            return None
        blob = name[len("staging/"):]
        return blob if own_staging(blob, tenant, scope) else None

    def foreign(self, url: str, tenant: str, scope: Any) -> bool:
        """Whether a caller-named link is on this engine's own blob route (staging or worlds, signed or not) without
        being the caller's own upload or output in ``scope``: the hosted ``staging.Container.foreign``, refused when
        the call or session starts (``service.Engine._own_links``)."""
        return self.issued(url) and self.blob_of(url, tenant, scope) is None

    async def upload_slots(self, tenant: str, files: Sequence[Mapping[str, Any]], *,
                           scope: Any) -> list[dict[str, Any]]:
        """``[{name, sha256, bytes, url, upload_url, expires_at, present}]``: a signed PUT for each file not already
        held at its hash in this tenant's ``scope``; ``url`` is what the caller names as the input."""
        files = checked_uploads(files)
        upload_scope(scope)

        def sign() -> list[dict[str, Any]]:
            self._sweep_due()
            answer = []
            for f in files:
                blob = upload_blob(tenant, scope, f["sha256"])
                row = {"name": f["name"], "sha256": f["sha256"], "bytes": f["bytes"], "url": self.url(blob),
                       "present": _size(self._path(blob)) == f["bytes"]}
                if not row["present"]:
                    link, expiry = self._sign(blob, "w", UPLOAD_TTL_S)
                    row.update(upload_url=link, expires_at=iso(expiry))
                answer.append(row)
            return answer
        return await self._off(sign)

    async def stage_inputs(self, tenant: str, inputs: Iterable[Input], direct_hosts: set[str], ttl_s: int, *,
                           scope: str, deadline_s: float, caller_scope: Any) -> list[dict[str, Any]]:
        """Each caller-named input as the worker reads it, as the hosted staging answers: this tenant's own uploads
        in ``caller_scope`` and its outputs signed again for ``ttl_s``; any other link on this engine's route
        (``foreign``) refused, ``INPUT_UNREADABLE``, as at the call's start (the world links the engine signs itself
        are never staged); links on a host the tenant registered passed through; any other link copied into ``copy/<tenant>/<scope>/<sha256>`` first, every copy of the call
        in parallel, at most ``COPY_MAX_BYTES`` in all and within ``deadline_s``."""
        rows: list[Any] = []
        copies: dict[str, Input] = {}
        for item in inputs:
            if self.foreign(item.url, tenant, caller_scope):
                raise unreadable(item.name)
            blob = self.blob_of(item.url, tenant, caller_scope)
            if blob is None and https_host(item.url) in direct_hosts:
                rows.append(item.to_json())
                continue
            if blob is None:
                blob = f"copy/{tenant}/{scope}/{item.sha256}"
                copies.setdefault(blob, item)
            rows.append((item, blob))
        total = sum(item.bytes for item in copies.values())
        if total > COPY_MAX_BYTES:
            raise RenderRefusal("INPUT_COPY_FAILED", f"the inputs to copy into staging are {total} bytes, over the "
                                f"{COPY_MAX_BYTES} a call may copy; name them on a registered host instead", 400)
        timeout = max(1.0, min(float(COPY_TIMEOUT_S), float(deadline_s)))
        try:
            if copies:
                await asyncio.wait_for(asyncio.gather(*(
                    self._off(lambda item=item, blob=blob: self._copy_in(
                        item, blob, timeout, tenant=tenant, caller_scope=caller_scope), self.copy_pool)
                    for blob, item in copies.items())), timeout)
        except asyncio.TimeoutError:
            raise RenderRefusal("INPUT_COPY_FAILED", f"copying {len(copies)} input(s) into staging took longer than "
                                f"the call's {int(deadline_s)} s wall", 502) from None
        return [row if isinstance(row, dict) else {**row[0].to_json(), "url": self._sign(row[1], "r", ttl_s)[0]}
                for row in rows]

    def _copy_in(self, item: Input, blob: str, timeout: float, *, tenant: str | None = None,
                 caller_scope: Any = None) -> None:
        path = self._path(blob)
        if _size(path) == item.bytes:   # this call's own earlier attempt copied it
            return
        try:
            if self.opener is public_open and tenant is not None:
                source = public_open(item.url, timeout=timeout,
                                     hop_check=lambda target, _hop: not self.foreign(target, tenant, caller_scope))
            else:
                source = self.opener(item.url, timeout=timeout)
        except (PrivateAddress, urllib.error.URLError) as error:
            refused = refused_address(error)
            if refused is not None:
                raise RenderRefusal("INPUT_UNREADABLE", f"{item.name}: {refused}", 400) from None
            if not isinstance(error, urllib.error.HTTPError):
                raise RenderRefusal("INPUT_COPY_FAILED", f"{item.name}: the copy into staging failed "
                                    f"({type(error).__name__})", 502) from None
            if 400 <= error.code < 500:
                raise RenderRefusal("INPUT_UNREADABLE", f"{item.name}: its link could not be read (HTTP "
                                    f"{error.code})", 400) from None
            raise RenderRefusal("INPUT_COPY_FAILED", f"{item.name}: the copy into staging failed (HTTP {error.code})",
                                502) from None
        except (OSError, ValueError) as error:
            raise RenderRefusal("INPUT_COPY_FAILED", f"{item.name}: the copy into staging failed "
                                f"({type(error).__name__})", 502) from None
        part = path.with_name(f"{path.name}.{secrets.token_hex(4)}.part")
        held = 0
        try:
            path.parent.mkdir(parents=True, exist_ok=True, mode=FOLDER_MODE)
            with source, _create(part) as out:
                while held <= item.bytes:   # read one byte past the declared size at most
                    chunk = source.read(min(CHUNK_BYTES, item.bytes + 1 - held))
                    if not chunk:
                        break
                    out.write(chunk)
                    held += len(chunk)
            if held == item.bytes:
                os.replace(part, path)
        except OSError as error:
            raise RenderRefusal("INPUT_COPY_FAILED", f"{item.name}: the copy into staging failed "
                                f"({type(error).__name__})", 502) from None
        finally:
            part.unlink(missing_ok=True)
        if held != item.bytes:
            raise unreadable(item.name)

    async def output_slots(self, tenant: str, call_id: str, attempt: int, count: int, ttl_s: int, *,
                           scope: Any) -> list[dict[str, Any]]:
        """``count`` PUT slots ``{blob, url, kind: put, max_bytes}`` under ``out/<tenant>/<scope>/<call_id>/a<n>/``."""
        def sign() -> list[dict[str, Any]]:
            self._sweep_due()
            return [{"blob": blob, "url": self._sign(blob, "w", ttl_s)[0], "kind": "put", "max_bytes": OUTPUT_MAX_BYTES}
                    for blob in (output_blob(tenant, scope, f"{call_id}/a{attempt}/{k}") for k in range(count))]
        return await self._off(sign)

    async def result_slot(self, call_id: str, attempt: int, ttl_s: int) -> dict[str, Any]:
        """``calls/<call_id>/a<n>/result.json``, created empty only when absent (a result the worker appended is
        never emptied, K7), and its append link."""
        blob = f"calls/{call_id}/a{attempt}/result.json"

        def make() -> dict[str, Any]:
            path = self._path(blob)
            path.parent.mkdir(parents=True, exist_ok=True, mode=FOLDER_MODE)
            os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, FILE_MODE))
            return {"blob": blob, "url": self._sign(blob, "a", ttl_s)[0], "kind": "azure_append"}
        return await self._off(make)

    async def read(self, blob: str) -> bytes | None:
        def get() -> bytes | None:
            path = self._path(blob)
            return path.read_bytes() if path.is_file() else None
        return await self._off(get)

    async def drop(self, blob: str) -> None:
        await self._off(lambda: self._path(blob).unlink(missing_ok=True))

    async def read_links(self, blobs: Mapping[str, int]) -> dict[str, tuple[str, str]]:
        """``{blob: ttl_s}`` -> ``{blob: (a read link, its expiry as ISO)}``."""
        out = {}
        for blob, ttl_s in blobs.items():
            link, expiry = self._sign(blob, "r", ttl_s)
            out[blob] = (link, iso(expiry))
        return out

    async def compose(self, blob: str, parts: Sequence[bytes | tuple[str, int]]) -> None:
        """Write ``blob`` from ``parts`` in order, as the hosted staging lays out a block blob: ``bytes`` as given, or
        ``(link, length)`` copied from the file one of this engine's own read links names. A blob that already holds
        the whole size is left as it is (the same parts make the same bytes)."""
        total = sum(len(p) if isinstance(p, bytes) else p[1] for p in parts)

        def write() -> None:
            path = self._path(blob)
            if _size(path) == total:
                return
            path.parent.mkdir(parents=True, exist_ok=True, mode=FOLDER_MODE)
            part = path.with_name(f"{path.name}.{secrets.token_hex(4)}.part")
            try:
                with _create(part) as out:
                    for piece in parts:
                        if isinstance(piece, bytes):
                            out.write(piece)
                            continue
                        name = self.links.verify(piece[0], "r")
                        if name is None:
                            raise RenderRefusal("STAGING_UNAVAILABLE", "a part of the file is not on this engine", 503)
                        with open(self.links.path(name), "rb") as source:
                            copy_bytes(source, out, piece[1])
                if part.stat().st_size != total:
                    raise RenderRefusal("STAGING_UNAVAILABLE", f"the file came to {part.stat().st_size} bytes, not "
                                        f"{total}", 503)
                os.replace(part, path)
            finally:
                part.unlink(missing_ok=True)
        await self._off(write, self.copy_pool)


class ServedStore(FolderStore):
    """The world store under ``<data>/worlds``, its links served by the engine. It copies from an https link to a
    public name, or from a link on its own route to the caller's own staging (``source``), by copying the local
    file; nothing else, ``file:`` never."""

    def __init__(self, links: Links, *, opener: Callable[..., Any] = public_open) -> None:
        super().__init__(private_folder(links.data / "worlds"))
        self.links, self.opener = links, opener

    def reads(self, url: str) -> bool:
        return https_host(url) is not None or self.links.name_of(url) is not None

    def source(self, url: str, tenant: str, scope: str) -> str | None:
        """``world.WorldStore.source``, as the hosted ``staging.Container.copy_source``: a link on this engine's
        route, signed or not, only when it names the caller's own staging (``protocol.own_staging``: its upload or
        output in ``scope``), signed again for the copy; never another tenant's or scope's, nor a world's file; any
        other link only as an https link to a public name."""
        name = self.links.name_of(url)
        if name is None:
            return url if https_host(url) is not None else None
        blob = name[len("staging/"):] if name.startswith("staging/") else None
        if blob is None or not own_staging(blob, tenant, scope):
            return None
        return self.links.sign(name, "r", COPY_TIMEOUT_S)[0]

    def _open(self, url: str, offset: int | None = None, length: int | None = None) -> Any:
        own = self.links.verify(url, "r")
        try:
            if own is not None:
                source = open(self.links.path(own), "rb")
                source.seek(offset or 0)
                return source
            if https_host(url) is None:
                raise ValueError("not a link this store reads")
            return open_range(self.opener, url, offset, length)
        except (OSError, ValueError) as error:
            raise StoreError("UNREADABLE", f"{type(error).__name__}: {str(error)[:200]}") from None

    def link(self, name: str, ttl_s: int) -> str:
        return self.links.sign(f"worlds/{name}", "r", ttl_s)[0]


class Refused(Exception):
    """A blob request the route answers with ``status`` and Blob's ``x-ms-error-code`` ``code``."""

    def __init__(self, status: int, code: str) -> None:
        super().__init__(f"{status} {code}")
        self.status, self.code = status, code


class Upload:
    """One whole PUT being written: chunks into a part file, renamed onto the name only when it is whole."""

    def __init__(self, path: Path, limit: int) -> None:
        self.path, self.limit, self.size = path, limit, 0
        path.parent.mkdir(parents=True, exist_ok=True, mode=FOLDER_MODE)
        self.part = path.with_name(f"{path.name}.{secrets.token_hex(4)}.part")
        self.out = _create(self.part)

    def write(self, chunk: bytes) -> None:
        self.size += len(chunk)
        if self.size > self.limit:
            self.abort()
            raise Refused(413, "RequestBodyTooLarge")
        self.out.write(chunk)

    def commit(self) -> None:
        self.out.close()
        os.replace(self.part, self.path)

    def abort(self) -> None:
        self.out.close()
        self.part.unlink(missing_ok=True)


class BlobRoute:
    """What ``/render/blobs/{name}`` answers, apart from any web framework: every check and file operation of a GET
    (one range or the whole file), a whole PUT (``upload``) and an append, each allowed only by a link signed for it.
    A server adapter only moves bytes (``add_blob_routes`` for aiohttp)."""

    def __init__(self, links: Links) -> None:
        self.links = links
        self._appending = threading.Lock()

    def _allowed(self, name: str, query: Mapping[str, str], permission: str) -> Path:
        if not self.links.check(name, query, permission):
            raise Refused(403, "AuthenticationFailed")
        return self.links.path(name)

    def read(self, name: str, query: Mapping[str, str],
             ranged: str | None) -> tuple[int, dict[str, str], Path, int, int]:
        """``(status, headers, path, start, length)``: 200 with the whole file, or 206 with the one range asked
        (``bytes=a-b``, ``bytes=a-``, ``bytes=-n``); 416 for a range past the end."""
        path = self._allowed(name, query, "r")
        size = _size(path)
        if size is None:
            raise Refused(404, "BlobNotFound")
        headers = {"Content-Type": "application/octet-stream", "Accept-Ranges": "bytes"}
        whole = (200, {**headers, "Content-Length": str(size)}, path, 0, size)
        spec = (ranged or "").strip()
        if not spec.startswith("bytes=") or "," in spec:
            return whole
        first, _, last = spec[len("bytes="):].partition("-")
        try:
            start, end = (int(first), int(last) if last else size - 1) if first else (max(0, size - int(last)), size - 1)
        except ValueError:
            return whole
        end = min(end, size - 1)
        if start >= size or start > end:
            raise Refused(416, "InvalidRange")
        length = end - start + 1
        return (206, {**headers, "Content-Length": str(length), "Content-Range": f"bytes {start}-{end}/{size}"},
                path, start, length)

    def upload(self, name: str, query: Mapping[str, str]) -> Upload:
        path = self._allowed(name, query, "w")
        return Upload(path, INPUT_MAX_BYTES if name.startswith("staging/in/") else OUTPUT_MAX_BYTES)

    def append(self, name: str, query: Mapping[str, str], headers: Mapping[str, str], block: bytes) -> None:
        """One block appended at the position the request names, within its size bound, and never past
        ``RESULT_MAX_BYTES`` whatever the request's headers say (appends carry only a call's ``result.json``)."""
        path = self._allowed(name, query, "a")
        if len(block) > APPEND_BLOCK_MAX_BYTES:
            raise Refused(413, "RequestBodyTooLarge")
        lower = {k.lower(): v for k, v in headers.items()}
        with self._appending:
            held = _size(path)
            if held is None:
                raise Refused(404, "BlobNotFound")
            position = lower.get("x-ms-blob-condition-appendpos")
            if position is not None and position != str(held):
                raise Refused(412, "AppendPositionConditionNotMet")
            cap = lower.get("x-ms-blob-condition-maxsize")
            if cap is not None and (not cap.isdigit() or held + len(block) > int(cap)):
                raise Refused(412, "MaxBlobSizeConditionNotMet")
            if held + len(block) > RESULT_MAX_BYTES:
                raise Refused(413, "RequestBodyTooLarge")
            with open(path, "ab") as out:
                out.write(block)


def add_blob_routes(router: Any, links: Links) -> None:
    """``BlobRoute`` on ``/render/blobs/{name}`` (GET and PUT) of an aiohttp router; file work runs off the loop."""
    from aiohttp import web  # noqa: PLC0415 - only a local engine's server loads the route

    route = BlobRoute(links)

    def refused(error: Refused) -> web.Response:
        return web.Response(status=error.status, headers={"x-ms-error-code": error.code})

    async def get(request: web.Request) -> web.StreamResponse:
        try:
            status, headers, path, start, length = route.read(request.match_info["name"], request.query,
                                                              request.headers.get("Range"))
        except Refused as error:
            return refused(error)
        response = web.StreamResponse(status=status, headers=headers)
        await response.prepare(request)
        with open(path, "rb") as source:
            source.seek(start)
            while length > 0:
                chunk = await asyncio.to_thread(source.read, min(CHUNK_BYTES, length))
                if not chunk:
                    break
                length -= len(chunk)
                await response.write(chunk)
        await response.write_eof()
        return response

    async def put(request: web.Request) -> web.StreamResponse:
        name = request.match_info["name"]
        try:
            if request.query.get("comp") == "appendblock":
                block = bytearray()
                async for chunk in request.content.iter_chunked(CHUNK_BYTES):
                    block += chunk
                    if len(block) > APPEND_BLOCK_MAX_BYTES:
                        raise Refused(413, "RequestBodyTooLarge")
                await asyncio.to_thread(route.append, name, request.query, request.headers, bytes(block))
                return web.Response(status=201)
            upload = route.upload(name, request.query)
            try:
                async for chunk in request.content.iter_chunked(CHUNK_BYTES):
                    await asyncio.to_thread(upload.write, chunk)
                upload.commit()
            except BaseException:
                upload.abort()
                raise
        except Refused as error:
            return refused(error)
        return web.Response(status=201)

    router.add_get(ROUTE + "{name:.+}", get)
    router.add_put(ROUTE + "{name:.+}", put)
