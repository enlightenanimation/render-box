"""Self-hosted home GPU pool (Ubuntu RTX 3060, Windows RTX 3080, etc.) over Tailscale/HTTPS, beside Azure and
Cloudflare. Switched off by default until both ``RENDER_HOME_GPU_URLS`` and ``RENDER_HOME_GPU_SECRET`` are set.

How a call executes without cloud credentials or inbound router ports. Each home PC runs ``live/home_gpu/node.py``
bound locally behind ``tailscale serve`` (HTTPS on ``*.ts.net`` or Tailscale CGNAT ``100.64.0.0/10``). The gateway
holds one shared bearer secret (``RENDER_HOME_GPU_SECRET``, >= 32 characters) solely to reach the node's control
API (``/health``, ``/jobs/<id>``). Each job receives only a one-blob mailbox read link (``gce.Mailbox``), the
``worker/gce_agent.py`` source, its plain egress host list, and lifetime limits — never the shared secret and never
any cloud or storage credential.

Sleeping home PCs and clean fallback. ``HomeGpuGroup.has_room()`` inspects only cached heartbeat timestamps, active
and in-flight counts, VRAM declarations, and per-node exponential backoff windows; it makes ZERO network calls. When
a home PC sleeps, misses heartbeats past ``RENDER_HOME_GPU_HEARTBEAT_TTL_S``, refuses a start, or becomes unreachable,
``has_room()`` turns False and ``_create`` raises ``HomeGpuUnavailable`` (``status_code=429, no_answer=True``) so the
dispatcher falls back cleanly to Azure/Cloudflare without ending idle Azure machines.
"""

from __future__ import annotations

import base64
import http.client
import ipaddress
import json
import re
import secrets
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any

from ..protocol import iso, unix_of
from ..sandbox import NAME_LABEL, OWNER_LABEL, azure_full, gateway_owner
from .gce import AGENT, EXEC_WAIT_S, FILM_OPS, STEADY_NAMES, GceBox, GceGone, Mailbox, MailStore

PREFIX = "render-hg-"
ID_RE = re.compile(r"^render-hg-[0-9a-f]{12}$")
#: Worker label routing one eligible call to this pool (``HomeGpuLane.label``).
PLACE_LABEL, PLACE = "place", "home_gpu"
#: Mailbox storage prefix recording active and ended home-GPU jobs.
RECORDS = "home_gpu"
#: Minimum shared secret length and supported heartbeat TTL bounds (seconds).
MIN_SECRET_LEN = 32
DEFAULT_HEARTBEAT_TTL_S = 60.0
MIN_HEARTBEAT_TTL_S = 10.0
MAX_HEARTBEAT_TTL_S = 600.0
#: Exponential backoff for sleeping, offline, or refusing nodes (seconds).
BACKOFF_BASE_S = 30.0
BACKOFF_MAX_S = 900.0
#: Pool-wide rest after all nodes refuse or fail to answer (seconds).
REST_S = 60.0
#: Agent startup handshake wait and maximum job lifetime (seconds).
START_WAIT_S = 90.0
LIFE_S = 7200
IDLE_S = 900
HTTP_TIMEOUT_S = 15.0
START_TRIES = 2

_URL_RE = re.compile(r"^https://([a-z0-9](?:[a-z0-9.-]*[a-z0-9])?)(?::([1-9][0-9]{0,4}))?$")
_HOST_RE = re.compile(r"^[a-z0-9.-]+$")
_SCOPE_RE = re.compile(r"^ws-[A-Za-z0-9_-]+$")
_MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ /-]{0,63}$")
_OS_FAMILIES = frozenset({"linux", "windows"})
_TAILSCALE_IPV4 = ipaddress.IPv4Network("100.64.0.0/10")
_TAILSCALE_IPV6 = ipaddress.IPv6Network("fd7a:115c:a1e0::/48")


class HomeGpuUnavailable(Exception):
    """No healthy home GPU node has room now (sleeping, offline, busy, or refused): the dispatcher reads status 429
    as no room (``sandbox.azure_full``), and ``no_answer`` prevents ACA from ending an idle Azure machine for it."""

    status_code = 429
    no_answer = True


class UnknownStart(Exception):
    """A job start whose outcome could not be confirmed after an ambiguous failure and unconfirmed delete."""


def is_tailscale_host(url_or_host: str) -> bool:
    """Whether a node URL or hostname belongs to Tailscale MagicDNS (``*.ts.net``) or Tailscale IP space."""
    raw = str(url_or_host or "").strip().lower()
    if "://" in raw:
        host = urllib.parse.urlsplit(raw).hostname or ""
    else:
        host = raw.split("/", 1)[0].strip("[]")
    if not host:
        return False
    if host.endswith(".ts.net"):
        return True
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        return False
    return (addr in _TAILSCALE_IPV4) if isinstance(addr, ipaddress.IPv4Address) else (addr in _TAILSCALE_IPV6)


def _node_id_of(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "node").lower()
    port = f"-{parsed.port}" if parsed.port else ""
    slug = re.sub(r"[^a-z0-9._-]+", "-", host).strip(".-")[:48] or "node"
    return f"{slug}{port}"


@dataclass(frozen=True)
class HomeGpuCard:
    """One home GPU node's declared address and card profile."""

    url: str
    node_id: str
    gpu_model: str
    vram_gb: int
    os_family: str = "linux"
    max_slots: int = 1

    @property
    def tailscale(self) -> bool:
        return is_tailscale_host(self.url)

    @property
    def sku(self) -> str:
        model = re.sub(r"[^a-z0-9]+", "-", self.gpu_model.lower()).strip("-") or "gpu"
        return f"hg-{model}-{self.vram_gb}gb"


def _parse_cards(raw: str, urls: tuple[str, ...]) -> tuple[tuple[HomeGpuCard, ...], str]:
    text = (raw or "").strip()
    if not text:
        return (), ""
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if len(parts) != len(urls):
        return (), "RENDER_HOME_GPU_CARDS must list one <gpu_model>:<vram_gb>[:<os>] entry per URL"
    cards: list[HomeGpuCard] = []
    for url, entry in zip(urls, parts):
        fields = [f.strip() for f in entry.split(":")]
        if len(fields) not in (2, 3):
            return (), f"RENDER_HOME_GPU_CARDS entry {entry!r} must be <gpu_model>:<vram_gb>[:<os>]"
        model, vram_text = fields[0], fields[1]
        os_family = fields[2].lower() if len(fields) == 3 else "linux"
        if not vram_text.isdigit():
            return (), f"RENDER_HOME_GPU_CARDS VRAM for {model!r} must be a positive whole number of GB"
        cards.append(HomeGpuCard(
            url=url,
            node_id=_node_id_of(url),
            gpu_model=model,
            vram_gb=int(vram_text),
            os_family=os_family,
        ))
    return tuple(cards), ""


def _split_csv(raw: str | None) -> list[str]:
    return [part.strip() for part in (raw or "").split(",") if part.strip()]


@dataclass(frozen=True)
class HomeGpuSettings:
    """``RENDER_HOME_GPU_*``. Switched off by default unless URLs and secret are both set (and machines != 0)."""

    urls: tuple[str, ...] = ()
    secret: str = field(default="", repr=False)
    cards: tuple[HomeGpuCard, ...] = ()
    machines: int = 0
    proved: Mapping[str, str] = field(default_factory=dict)
    proved_ops: frozenset[str] = frozenset()
    scopes: frozenset[str] = frozenset()
    heartbeat_ttl_s: float = DEFAULT_HEARTBEAT_TTL_S
    owner: str = "local-fake"
    exec_wait_s: float = EXEC_WAIT_S
    parse_error: str = ""
    explicit_off: bool = False

    @property
    def enabled(self) -> bool:
        """True only when pool is active, secret passes minimum length, and URLs are declared."""
        return (not self.explicit_off and self.machines > 0 and bool(self.urls)
                and len(self.secret) >= MIN_SECRET_LEN and not self.parse_error)

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "HomeGpuSettings":
        raw_urls = _split_csv(env.get("RENDER_HOME_GPU_URLS"))
        urls = tuple(u.rstrip("/").lower() if u.lower().startswith("https://") else u.rstrip("/") for u in raw_urls)
        secret = env.get("RENDER_HOME_GPU_SECRET") or ""
        machines_raw = (env.get("RENDER_HOME_GPU_MACHINES") or "").strip()
        parse_error = ""
        explicit_off = False
        if machines_raw:
            if not machines_raw.isdigit():
                parse_error = "RENDER_HOME_GPU_MACHINES is a whole number"
                machines = 0
            else:
                machines = int(machines_raw)
                explicit_off = machines == 0
        else:
            machines = len(urls) if (urls or secret) else 0

        ttl_raw = (env.get("RENDER_HOME_GPU_HEARTBEAT_TTL_S") or "").strip()
        heartbeat_ttl_s = DEFAULT_HEARTBEAT_TTL_S
        if ttl_raw:
            try:
                heartbeat_ttl_s = float(ttl_raw)
            except ValueError:
                parse_error = parse_error or "RENDER_HOME_GPU_HEARTBEAT_TTL_S is a number of seconds"

        cards, cards_error = _parse_cards(env.get("RENDER_HOME_GPU_CARDS") or "", urls)
        parse_error = parse_error or cards_error

        labels: dict[str, str] = {}
        names: set[str] = set()
        for item in _split_csv(env.get("RENDER_HOME_GPU_PROVED")):
            key, eq, value = item.partition("=")
            if eq:
                labels[key] = value
            else:
                names.add(item)

        return cls(
            urls=urls,
            secret=secret,
            cards=cards,
            machines=machines,
            proved=labels,
            proved_ops=frozenset(names),
            scopes=frozenset(_split_csv(env.get("RENDER_HOME_GPU_SCOPES"))),
            heartbeat_ttl_s=heartbeat_ttl_s,
            owner=gateway_owner(env),
            parse_error=parse_error,
            explicit_off=explicit_off,
        )

    def refusal(self) -> str | None:
        """Why these settings cannot safely dispatch to home GPUs, or None. Off by default asks nothing."""
        if self.explicit_off or (not self.urls and not self.secret and not self.parse_error):
            return None
        if self.parse_error:
            return self.parse_error
        if not self.urls:
            return "RENDER_HOME_GPU_URLS names at least one https:// Tailscale or HTTPS node address"
        if len(set(self.urls)) != len(self.urls):
            return "RENDER_HOME_GPU_URLS lists the same node address more than once"
        for url in self.urls:
            match = _URL_RE.fullmatch(url)
            if match is None:
                return f"RENDER_HOME_GPU_URLS entry {url!r} must be an https:// host[:port] URL with no path"
            port = match.group(2)
            if port is not None and int(port) > 65535:
                return f"RENDER_HOME_GPU_URLS entry {url!r} has an invalid port"
        if len(self.secret) < MIN_SECRET_LEN:
            return f"RENDER_HOME_GPU_SECRET is the shared secret, at least {MIN_SECRET_LEN} characters"
        if len(self.cards) != len(self.urls):
            return "RENDER_HOME_GPU_CARDS must declare <gpu_model>:<vram_gb>[:<os>] for every node URL"
        for card in self.cards:
            if not _MODEL_RE.fullmatch(card.gpu_model):
                return f"RENDER_HOME_GPU_CARDS model {card.gpu_model!r} is invalid"
            if not 1 <= card.vram_gb <= 512:
                return f"RENDER_HOME_GPU_CARDS VRAM for {card.gpu_model!r} must be between 1 and 512 GB"
            if card.os_family not in _OS_FAMILIES:
                return f"RENDER_HOME_GPU_CARDS OS {card.os_family!r} must be linux or windows"
        if not self.proved_ops:
            return "RENDER_HOME_GPU_PROVED names no op the home GPU nodes proved"
        if not self.scopes or (self.scopes != {"*"} and not all(_SCOPE_RE.fullmatch(s) for s in self.scopes)):
            return ("RENDER_HOME_GPU_SCOPES names the callers whose calls may go "
                    "(render_scope of a workspace, ws-...), or is * for every caller")
        if not MIN_HEARTBEAT_TTL_S <= self.heartbeat_ttl_s <= MAX_HEARTBEAT_TTL_S:
            return (f"RENDER_HOME_GPU_HEARTBEAT_TTL_S must be between "
                    f"{MIN_HEARTBEAT_TTL_S:g} and {MAX_HEARTBEAT_TTL_S:g} seconds")
        if self.machines < 1:
            return "RENDER_HOME_GPU_MACHINES must be at least 1 when the pool is enabled"
        return None

    def card_by_url(self, url: str) -> HomeGpuCard | None:
        normalized = url.rstrip("/")
        for card in self.cards:
            if card.url == normalized:
                return card
        return None

    def fits(self, spec: Any, call: Any, hosts: Iterable[str], gib: int = 32, past: Any = None) -> bool:
        """Whether one call may be routed to the home GPU pool (never film steps, never when off)."""
        del gib, past
        if not self.enabled or not self.cards:
            return False
        if spec.name.startswith(FILM_OPS) or spec.name not in self.proved_ops:
            return False
        if self.scopes != {"*"} and getattr(call, "scope", None) not in self.scopes:
            return False
        if spec.image_label and self.proved.get(spec.image_label[0]) != spec.image_label[1]:
            return False
        params = getattr(call, "params", None) or {}
        need_vram = max(0, int(getattr(spec, "vram_gb", 0) or params.get("vram_gb", 0) or 0))
        if not any(card.vram_gb >= need_vram for card in self.cards):
            return False
        return all(_HOST_RE.fullmatch(host) for host in hosts)


class HomeGpuLane:
    """Dispatcher side-lane adapter for the home GPU pool."""

    def __init__(self, settings: HomeGpuSettings, group: "HomeGpuGroup | None" = None) -> None:
        self.settings, self.group = settings, group
        self.machines = settings.machines if settings.enabled else 0
        self.label = {PLACE_LABEL: PLACE}

    def fits(self, spec: Any, call: Any, hosts: Iterable[str], gib: int = 32, past: Any = None) -> bool:
        return self.settings.fits(spec, call, hosts, gib, past)

    def resting(self) -> bool:
        return self.group is None or not self.group.has_room()

    def rest(self) -> None:
        if self.group is not None:
            self.group.rest()


def _tls_context() -> ssl.SSLContext | None:
    try:
        import certifi
    except ImportError:
        return None
    return ssl.create_default_context(cafile=certifi.where())


def _is_connect_unreachable(error: BaseException) -> bool:
    """Whether a transport error guarantees the request was never accepted by the remote node."""
    reason = getattr(error, "reason", error)
    return isinstance(reason, (ConnectionRefusedError, FileNotFoundError)) or (
        isinstance(reason, OSError) and getattr(reason, "errno", None) in (101, 110, 111, 113)
    )


class NodeClient:
    """HTTPS client for self-hosted ``live/home_gpu/node.py`` endpoints."""

    def __init__(self, settings: HomeGpuSettings, *, timeout_s: float = HTTP_TIMEOUT_S) -> None:
        self.settings, self.timeout_s = settings, timeout_s
        self._tls = _tls_context()

    def call(self, method: str, node_url: str, path: str,
             body: Mapping[str, Any] | None = None) -> tuple[int, dict[str, Any]]:
        """Return ``(status, json_dict)``. Status 0 means no answer (with ``unreachable: True`` if not connected)."""
        base = node_url.rstrip("/")
        if base not in self.settings.urls:
            raise ValueError(f"{node_url!r} is not a configured home GPU node URL")
        if not path.startswith("/"):
            raise ValueError(f"{path!r} must start with '/'")
        request = urllib.request.Request(
            f"{base}{path}",
            method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={
                "Authorization": f"Bearer {self.settings.secret}",
                "Content-Type": "application/json",
                "User-Agent": "superdirector-render/1.0",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_s, context=self._tls) as response:
                raw = response.read()
                doc = json.loads(raw) if raw.strip() else {}
                return response.status, doc if isinstance(doc, dict) else {}
        except urllib.error.HTTPError as error:
            try:
                doc = json.loads(error.read() or b"{}")
            except ValueError:
                doc = {}
            return error.code, doc if isinstance(doc, dict) else {}
        except (OSError, http.client.HTTPException, ValueError) as error:
            return 0, {"error": str(error)[:200], "unreachable": _is_connect_unreachable(error)}


@dataclass
class _NodeHealth:
    last_heartbeat_at: float | None = None
    healthy: bool = False
    sleeping: bool = False
    free_vram_gb: float | None = None
    active_jobs: int = 0
    in_flight: int = 0
    max_slots: int = 1
    failures: int = 0
    backoff_until: float = 0.0
    last_error: str = ""
    card_verified: bool = False


class HomeGpuBox(GceBox):
    """One mailbox-backed execution on a home GPU node (zero credentials or inbound ports on the worker)."""

    def __init__(self, group: "HomeGpuGroup", box_id: str, *, fresh: bool = False,
                 hosts: Iterable[str] | None = None, card: HomeGpuCard | None = None) -> None:
        self.group, self.sandbox_id = group, box_id
        self.mail = Mailbox(group.store, box_id, fresh=fresh)
        self._hosts = None if hosts is None else set(hosts)
        self._card = card

    def _resolved_card(self) -> HomeGpuCard | None:
        if self._card is not None:
            return self._card
        rec = self.group.record(self.sandbox_id) or {}
        url = str(rec.get("node_url") or "")
        return self.group.settings.card_by_url(url)

    def sku(self) -> tuple[str, str] | None:
        card = self._resolved_card()
        if card is None:
            rec = self.group.record(self.sandbox_id) or {}
            model = str(rec.get("gpu_model") or "gpu")
            vram = int(rec.get("vram_gb") or 0)
            slug = re.sub(r"[^a-z0-9]+", "-", model.lower()).strip("-") or "gpu"
            return ("home_gpu", f"hg-{slug}-{vram}gb")
        return ("home_gpu", card.sku)

    def placed(self) -> dict[str, Any] | None:
        card = self._resolved_card()
        rec = self.group.record(self.sandbox_id) or {}
        return {
            "kind": "gpu",
            "type": card.gpu_model if card else rec.get("gpu_model"),
            "vram_gb": card.vram_gb if card else rec.get("vram_gb"),
            "node": card.node_id if card else rec.get("node_id"),
            "provisioning": "home_gpu",
        }

    def _alive(self) -> bool:
        return self.group.running(self.sandbox_id) is not False

    def reclaim_signal(self, model: str | None = None) -> str | None:
        del model
        if self.group.deleted(self.sandbox_id) or self.group.running(self.sandbox_id) is not False:
            return None
        return "home gpu node gone or sleeping"

    def launch_call(self, call_path: str, call_json: str, name: str, script: str, *,
                    marker: str, user: str = "root") -> bool:
        ends = self.group.ends(self.sandbox_id)
        if ends is not None and float(json.loads(call_json)["deadline_unix"]) > ends:
            raise RuntimeError(f"{self.sandbox_id} ends before this call's wall")
        return super().launch_call(call_path, call_json, name, script, marker=marker, user=user)

    def get_egress_policy(self) -> Any:
        if self._hosts is None:
            self._hosts = set((self.group.record(self.sandbox_id) or {}).get("hosts") or [])
        return SimpleNamespace(default_action="Deny", rules=[],
                               host_rules=[SimpleNamespace(pattern=host) for host in sorted(self._hosts)])

    def add_egress_host_rule(self, host: str) -> None:
        raise ValueError(f"{host}: a home GPU job's hosts are fixed when it starts")

    def add_egress_transform_rule(self, host: str, headers: Any, name: str) -> None:
        raise ValueError("a home GPU worker carries no token")


class HomeGpuGroup:
    """Self-hosted home GPU node pool with cached zero-network ``has_room()``, heartbeats, and backoff recovery."""

    def __init__(self, settings: HomeGpuSettings, client: Any, store: MailStore, *,
                 clock: Callable[[], float] = time.time,
                 sleep: Callable[[float], None] = time.sleep,
                 log: Callable[[str], None] = lambda line: print(line, flush=True),
                 agent: bytes | None = None) -> None:
        self.settings, self.client, self.store = settings, client, store
        self.clock, self.sleep, self.log = clock, sleep, log
        self._agent = agent
        self._lock = threading.Lock()
        self._ended: set[str] = set()
        self._active_boxes: dict[str, str] = {}
        self._node_urls: dict[str, str] = {}
        self._rest_until = 0.0
        self._health: dict[str, _NodeHealth] = {
            card.url: _NodeHealth(max_slots=card.max_slots) for card in settings.cards
        }

    # -- cached health & heartbeats -----------------------------------------------------------------------------------

    def record_heartbeat(self, node_url: str, doc: Mapping[str, Any] | None = None) -> None:
        """Record a fresh health snapshot from a node, resetting exponential backoff when healthy."""
        url = node_url.rstrip("/")
        payload = doc or {}
        with self._lock:
            state = self._health.get(url)
            if state is None:
                return
            now = self.clock()
            state.last_heartbeat_at = now
            state.healthy = bool(payload.get("ok", True))
            state.sleeping = bool(payload.get("sleeping", False))
            if "free_vram_gb" in payload and payload["free_vram_gb"] is not None:
                state.free_vram_gb = float(payload["free_vram_gb"])
            if "active_jobs" in payload and payload["active_jobs"] is not None:
                state.active_jobs = max(0, int(payload["active_jobs"]))
            if "max_slots" in payload and payload["max_slots"] is not None:
                state.max_slots = max(1, int(payload["max_slots"]))
            if "card_verified" in payload:
                state.card_verified = bool(payload["card_verified"])
            if state.healthy and not state.sleeping:
                state.failures = 0
                state.backoff_until = 0.0
                state.last_error = ""
                self._rest_until = 0.0

    def record_failure(self, node_url: str, why: str = "", *, sleeping: bool = False) -> float:
        """Mark a node unhealthy with exponential backoff; returns backoff seconds applied."""
        url = node_url.rstrip("/")
        with self._lock:
            state = self._health.get(url)
            if state is None:
                return 0.0
            now = self.clock()
            state.failures += 1
            delay = min(BACKOFF_MAX_S, BACKOFF_BASE_S * (2 ** (state.failures - 1)))
            state.backoff_until = now + delay
            state.healthy = False
            state.sleeping = sleeping or state.sleeping
            state.last_error = str(why)[:200]
            return delay

    def refresh_health(self) -> dict[str, bool]:
        """Explicitly probe ``GET /health`` on every configured node (never called from ``has_room()``)."""
        outcomes: dict[str, bool] = {}
        if not self.settings.enabled:
            return outcomes
        for card in self.settings.cards:
            status, doc = self.client.call("GET", card.url, "/health", None)
            if status == 200:
                self.record_heartbeat(card.url, doc)
                outcomes[card.url] = bool(doc.get("ok", True)) and not bool(doc.get("sleeping", False))
            else:
                sleeping = status == 0
                self.record_failure(card.url, f"health returned {status}", sleeping=sleeping)
                outcomes[card.url] = False
        return outcomes

    def health_snapshot(self) -> dict[str, dict[str, Any]]:
        """Read-only copy of cached node health states (zero network calls)."""
        with self._lock:
            now = self.clock()
            return {
                card.url: {
                    "node_id": card.node_id,
                    "gpu_model": card.gpu_model,
                    "vram_gb": card.vram_gb,
                    "tailscale": card.tailscale,
                    "healthy": st.healthy,
                    "sleeping": st.sleeping,
                    "fresh": (st.last_heartbeat_at is not None
                              and now - st.last_heartbeat_at <= self.settings.heartbeat_ttl_s),
                    "active_jobs": st.active_jobs,
                    "in_flight": st.in_flight,
                    "max_slots": st.max_slots,
                    "free_vram_gb": st.free_vram_gb,
                    "failures": st.failures,
                    "backoff_remaining_s": max(0.0, st.backoff_until - now),
                    "card_verified": st.card_verified,
                }
                for card in self.settings.cards
                for st in (self._health[card.url],)
            }

    def _eligible_cards_locked(self, now: float, need_vram: int) -> list[HomeGpuCard]:
        candidates: list[tuple[tuple[int, int, str], HomeGpuCard]] = []
        for card in self.settings.cards:
            st = self._health[card.url]
            if now < st.backoff_until or not st.healthy or st.sleeping:
                continue
            if st.last_heartbeat_at is None or now - st.last_heartbeat_at > self.settings.heartbeat_ttl_s:
                continue
            if st.active_jobs + st.in_flight >= st.max_slots:
                continue
            if card.vram_gb < need_vram:
                continue
            if st.free_vram_gb is not None and st.free_vram_gb < need_vram:
                continue
            candidates.append(((st.active_jobs + st.in_flight, card.vram_gb, card.node_id), card))
        candidates.sort(key=lambda item: item[0])
        return [card for _, card in candidates]

    def has_room(self, kw: Mapping[str, Any] | None = None, *, extra_up: Iterable[str] = ()) -> bool:
        """Whether cached state says a healthy home GPU node can take a job now. Makes ZERO network calls."""
        if not self.settings.enabled:
            return False
        need_vram = max(0, int((kw or {}).get("vram_gb") or 0))
        with self._lock:
            now = self.clock()
            if now < self._rest_until:
                return False
            active = (set(self._active_boxes) | set(extra_up)) - self._ended
            if len(active) >= self.settings.machines:
                return False
            return bool(self._eligible_cards_locked(now, need_vram))

    def resting(self) -> bool:
        return not self.has_room()

    def rest(self) -> None:
        with self._lock:
            self._rest_until = self.clock() + REST_S

    # -- records in mailbox storage -----------------------------------------------------------------------------------

    def record(self, box_id: str) -> dict[str, Any] | None:
        raw = self.store.read(f"{RECORDS}/{box_id}.json")
        return json.loads(raw) if raw else None

    def deleted(self, box_id: str) -> bool:
        with self._lock:
            if box_id in self._ended:
                return True
        return self.store.read(f"{RECORDS}/{box_id}.end") is not None

    def ends(self, box_id: str) -> float | None:
        return unix_of((self.record(box_id) or {}).get("ends"))

    def _node_url(self, box_id: str) -> str | None:
        with self._lock:
            cached = self._node_urls.get(box_id)
        if cached:
            return cached
        rec = self.record(box_id) or {}
        url = str(rec.get("node_url") or "")
        if url:
            with self._lock:
                self._node_urls[box_id] = url
        return url or None

    def running(self, box_id: str) -> bool | None:
        """True/False by the node's word; False if deleted; None when unreachable without proof of exit."""
        if self.deleted(box_id):
            return False
        node_url = self._node_url(box_id)
        if not node_url:
            return False
        status, doc = self.client.call("GET", node_url, f"/jobs/{box_id}", None)
        if status == 200:
            return bool(doc.get("running"))
        if status == 404:
            return False
        if status == 0:
            self.record_failure(node_url, str(doc.get("error") or "node unreachable"), sleeping=True)
            return False if doc.get("unreachable") else None
        return None

    # -- job creation and fallback ------------------------------------------------------------------------------------

    def begin_create_sandbox(self, **kw: Any) -> Any:
        return SimpleNamespace(result=lambda: self._create(**kw))

    def _reserve_node(self, need_vram: int, exclude: set[str]) -> HomeGpuCard | None:
        with self._lock:
            now = self.clock()
            if now < self._rest_until:
                return None
            for card in self._eligible_cards_locked(now, need_vram):
                if card.url not in exclude:
                    self._health[card.url].in_flight += 1
                    return card
        return None

    def _release_reservation(self, node_url: str) -> None:
        with self._lock:
            st = self._health.get(node_url)
            if st is not None:
                st.in_flight = max(0, st.in_flight - 1)

    def _refused(self, why: str) -> HomeGpuUnavailable:
        self.log(f"home_gpu: no node started: {why[:300]}")
        return HomeGpuUnavailable(f"QuotaExceeded: Home GPU pool unavailable: {why}"[:480])

    def _create(self, *, labels: Mapping[str, str], egress_policy: Any = None,
                vram_gb: int = 0, **_: Any) -> HomeGpuBox:
        if not self.settings.enabled:
            raise self._refused("pool is switched off")
        need_vram = max(0, int(vram_gb or 0))
        hosts = sorted(rule.pattern for rule in egress_policy.host_rules or []) if egress_policy is not None else []
        tried: set[str] = set()
        last_why = "no healthy node with a fresh heartbeat and free slot"

        while True:
            card = self._reserve_node(need_vram, tried)
            if card is None:
                if not tried:
                    raise self._refused(last_why)
                self.rest()
                raise self._refused(last_why)
            tried.add(card.url)
            box_id = f"{PREFIX}{secrets.token_hex(6)}"
            began = self.clock()
            doc = {
                "name": labels.get(NAME_LABEL),
                "labels": dict(labels),
                "hosts": hosts,
                "node_url": card.url,
                "node_id": card.node_id,
                "gpu_model": card.gpu_model,
                "vram_gb": card.vram_gb,
                OWNER_LABEL: self.settings.owner,
                "created_at": iso(began),
                "ends": iso(began + LIFE_S),
            }
            self.store.write_once(f"{RECORDS}/{box_id}.json", json.dumps(doc, separators=(",", ":")).encode())
            box = HomeGpuBox(self, box_id, fresh=True, hosts=hosts, card=card)
            agent_bytes = self._agent if self._agent is not None else AGENT.read_bytes()
            # Zero credentials on worker: send only single-blob mailbox read link + agent source + plain hosts.
            payload = {
                "box_id": box_id,
                "mailbox_link": box.mail.first_link(),
                "agent_b64": base64.b64encode(agent_bytes).decode(),
                "hosts": hosts,
                "life_s": LIFE_S,
                "idle_s": IDLE_S,
                "vram_need_gb": need_vram,
                "labels": {"op": str(labels.get("op") or "")[:64]},
            }
            status, answer = self.client.call("POST", card.url, f"/jobs/{box_id}", payload)
            if status == 0 and answer.get("unreachable"):
                self._release_reservation(card.url)
                self._end(box_id, card.url, confirmed=True)
                self.record_failure(card.url, str(answer.get("error") or "unreachable"), sleeping=True)
                last_why = f"{card.node_id} sleeping or unreachable"
                continue
            if 400 <= status < 500:
                self._release_reservation(card.url)
                self._end(box_id, card.url, confirmed=True)
                self.record_failure(card.url, f"POST answered {status}: {str(answer.get('error') or '')[:160]}")
                last_why = f"{card.node_id} refused ({status})"
                continue
            if status != 200:
                self._release_reservation(card.url)
                self.record_failure(card.url, f"POST answered {status}", sleeping=(status == 0))
                if self._end(box_id, card.url, confirmed=False):
                    last_why = f"{card.node_id} gave no clean start ({status}); destroyed"
                    continue
                raise UnknownStart(f"{box_id} on {card.node_id}: start status {status}, delete unconfirmed")

            with self._lock:
                self._active_boxes[box_id] = card.url
                self._node_urls[box_id] = card.url
                self._health[card.url].in_flight = max(0, self._health[card.url].in_flight - 1)
                self._health[card.url].active_jobs += 1
            try:
                self._ready(box, began + START_WAIT_S)
            except (GceGone, TimeoutError) as error:
                self.record_failure(card.url, str(error))
                if self._end(box_id, card.url, confirmed=False):
                    last_why = f"{card.node_id}: {error}; destroyed before any command"
                    continue
                raise UnknownStart(f"{box_id} on {card.node_id}: {error}, delete unconfirmed")
            if labels.get(NAME_LABEL):
                self.store.write_once(f"{RECORDS}/name/{labels[NAME_LABEL]}", box_id.encode())
            self.log(f"home_gpu: {box_id} ready on {card.node_id} ({card.gpu_model} {card.vram_gb}GB) "
                     f"in {self.clock() - began:.1f} s for {labels.get('op')} {labels.get(NAME_LABEL, '')}")
            return box

    def _ready(self, box: HomeGpuBox, deadline: float) -> None:
        def going() -> bool:
            return self.running(box.sandbox_id) is not False

        number = box.mail.send({"kind": "exec", "cmd": "true", "timeout_s": 60}, self.sleep)
        box.mail.answer(number, max(1.0, deadline - self.clock()), going, sleep=self.sleep)

    # -- remaining group interface ------------------------------------------------------------------------------------

    def get_sandbox_client(self, box_id: str) -> HomeGpuBox:
        if not ID_RE.fullmatch(box_id):
            raise ValueError(f"{box_id} is not a home GPU job's name")
        return HomeGpuBox(self, box_id)

    def _box_of(self, box_id: str, doc: Mapping[str, Any]) -> Any:
        return SimpleNamespace(
            id=box_id,
            created_at=doc.get("created_at"),
            state="deleting" if self.deleted(box_id) else "running",
            labels=dict(doc.get("labels") or {}),
            resources=None,
            sources_ref=None,
        )

    def get_sandbox(self, box_id: str) -> Any:
        doc = self.record(box_id)
        if doc is None or self.deleted(box_id):
            raise GceGone(f"{box_id} is gone")
        return self._box_of(box_id, doc)

    def list_sandboxes(self, labels: Mapping[str, str] | None = None) -> list[Any]:
        labels = dict(labels or {})
        if NAME_LABEL in labels:
            raw = self.store.read(f"{RECORDS}/name/{labels[NAME_LABEL]}")
            ids = [raw.decode()] if raw else []
        else:
            names = self.store.names(f"{RECORDS}/render-hg-")
            ended = {n[:-len(".end")] for n in names if n.endswith(".end")}
            ids = [n[len(RECORDS) + 1:-len(".json")] for n in names
                   if n.endswith(".json") and n[:-len(".json")] not in ended]
        found = []
        for box_id in ids:
            doc = self.record(box_id)
            if doc is None or doc.get(OWNER_LABEL) != self.settings.owner or self.deleted(box_id):
                continue
            box = self._box_of(box_id, doc)
            if all(box.labels.get(key) == value for key, value in labels.items()):
                found.append(box)
        return found

    def begin_delete_sandbox(self, box_id: str) -> Any:
        return SimpleNamespace(result=lambda: self.delete(box_id))

    def delete(self, box_id: str) -> None:
        node_url = self._node_url(box_id)
        if not self._end(box_id, node_url, confirmed=False):
            raise RuntimeError(f"{box_id}: the home GPU node did not confirm its stop")

    def _end(self, box_id: str, node_url: str | None, *, confirmed: bool) -> bool:
        if not confirmed and node_url:
            for _ in range(START_TRIES):
                status, _ = self.client.call("DELETE", node_url, f"/jobs/{box_id}", None)
                if status in (200, 404):
                    confirmed = True
                    break
        if confirmed:
            with self._lock:
                self._ended.add(box_id)
                owner_url = self._active_boxes.pop(box_id, None)
                if owner_url and owner_url in self._health:
                    st = self._health[owner_url]
                    if st.active_jobs > 0:
                        st.active_jobs -= 1
            self.store.write_once(f"{RECORDS}/{box_id}.end", iso(self.clock()).encode())
        return confirmed


class HomeGpuRouter:
    """Routes calls labelled ``place=home_gpu`` (excluding film ops and steady names) to ``HomeGpuGroup``,
    and sends everything else unchanged to ``others`` (Azure/Cloudflare/GCE)."""

    def __init__(self, pool: HomeGpuGroup, others: Callable[[], Any]) -> None:
        self.pool, self._factory = pool, others
        self._group: Any = None
        self._lock = threading.Lock()

    def others(self) -> Any:
        with self._lock:
            if self._group is None:
                self._group = self._factory()
            return self._group

    @staticmethod
    def wants(labels: Mapping[str, str]) -> bool:
        return (labels.get(PLACE_LABEL) == PLACE
                and not str(labels.get("op") or "").startswith(FILM_OPS)
                and not str(labels.get(NAME_LABEL) or "").startswith(STEADY_NAMES))

    def begin_create_sandbox(self, **kw: Any) -> Any:
        return (self.pool if self.wants(kw.get("labels") or {}) else self.others()).begin_create_sandbox(**kw)

    def _of(self, box_id: str) -> Any:
        return self.pool if str(box_id).startswith(PREFIX) else self.others()

    def get_sandbox_client(self, box_id: str) -> Any:
        return self._of(box_id).get_sandbox_client(box_id)

    def get_sandbox(self, box_id: str) -> Any:
        return self._of(box_id).get_sandbox(box_id)

    def begin_delete_sandbox(self, box_id: str) -> Any:
        return self._of(box_id).begin_delete_sandbox(box_id)

    def list_sandboxes(self, labels: Mapping[str, str] | None = None) -> list[Any]:
        others = self.others()
        return list(others.list_sandboxes(labels=labels) if labels else others.list_sandboxes()) \
            + self.pool.list_sandboxes(labels)

    def has_room(self, kw: Mapping[str, Any] | None = None) -> bool:
        labels = (kw or {}).get("labels") or {}
        if self.wants(labels):
            return self.pool.has_room(kw)
        ask = getattr(self.others(), "has_room", None)
        return bool(ask(kw)) if callable(ask) else False

    def prefers_vm_over_idle(self, **kw: Any) -> bool:
        ask = getattr(self.others(), "prefers_vm_over_idle", None)
        return bool(ask(**kw)) if callable(ask) else False


def refused(error: BaseException) -> bool:
    """Whether a create made nothing and should return cleanly to the dispatcher's line."""
    return isinstance(error, HomeGpuUnavailable) or azure_full(error)
