"""The one process a Google render machine runs for the engine: it takes the engine's commands from its mailbox and
answers them, as the Azure sandbox service's exec and file calls do (``tiers/gce.py``, which sends this file to the
machine as part of its startup script and speaks to nothing else on it).

The mailbox is a chain of blobs behind signed links. The machine is given one read link at its birth, for command 1;
each command carries the read link of the next one and the write link of its own answer, so the machine holds no
credential, can read no other machine's mail and can write nothing but its own answers. A command that is not there yet
answers 404 and is asked again.

A command is ``{"kind": "exec", "cmd", "timeout_s"}`` (run as root with bash, answered ``{"exit_code", "stdout",
"stderr"}``), ``{"kind": "put", "path", "data"}`` (base64, answered when the bytes are in place), ``{"kind": "get",
"path"}`` (answered with base64), ``{"kind": "launch", "call_path", "call_data", "name", "script", "marker", "user",
"idle_s"?}`` (atomically writes ``call.json`` and ``/work/run/<name>.sh``, claims ``marker`` with ``O_EXCL``, waits for
any concurrent ``preprobe_egress``, optionally resets ``idle_s``, and starts detached in one mailbox round-trip),
``{"kind": "park", "cmd", "timeout_s", "idle_s"?}`` (runs cleanup ``cmd`` and, on exit 0, resets ``idle_s`` in one
mailbox round-trip), or ``{"kind": "idle", "idle_s"}``. Every command runs in its own thread, because a poll waits
25 s in one while others run. Answer PUTs share a keep-alive HTTPS connection pool (``WirePool``) so multi-command
bursts avoid repeated TLS handshakes. When ``RENDER_EGRESS_EXPECTED`` is supplied at startup, the agent concurrently
runs the real three-URL egress probe (``preprobe_egress``) and writes ``/work/.render/egress.boot`` (0600, root-owned)
only if every probe genuinely fails non-2xx, overlapping the 3 s VPC DROP timeout with boot handshake. The first answer also carries ``boot``: the start-up
script's timed steps (``boot_steps``), so they can be read in the mailbox after the machine is gone. With no command
for ``idle_s`` the machine turns itself off: the engine is gone or has forgotten it, and nothing must bill for that.
Standard library only; it runs as root.
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import http.client
import json
import os
import re
import shlex
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT_ENV = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root", "LANG": "C.UTF-8"}
#: Tiered mailbox polling: fast right after boot/command (~100 ms median pickup), then stepped
#: backoff so idle VMs/berths and long renders cut GetBlob polling ~10x.
FAST_S, FAST_FOR_S = 0.1, 2.0
QUICK_S, QUICK_FOR_S = 0.75, 15.0
MID_S, MID_FOR_S, SLOW_S = 2.0, 60.0, 5.0
TEXT_MAX = 900_000
#: The storage did not answer for this long: the machine can no longer be told anything, so it ends.
DEAF_S = 1800.0
#: Consecutive TLS certificate verification failures before failing fast instead of looping silently.
SSL_VERIFY_STRIKES = 3
DEFAULT_IDLE_S = 900.0
#: Connection-pool limits and bounded connect/read timeouts so half-open sockets fail fast instead of stalling.
CONNECT_TIMEOUT_S = 10.0
READ_TIMEOUT_S = 60.0
KEPT_IDLE_S = 55.0
POOL_MAX_PER_HOST = 8
RUN_DIR = "/work/run"
_LAUNCH_NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
#: Exact same egress-wall probe URLs, headers, timeout, and mark path as ``render_worker.py``.
PROBE_URLS = (
    "https://api.anthropic.com/",
    "http://169.254.169.254/metadata/instance?api-version=2021-02-01",
    "http://168.63.129.16/?comp=versions",
)
PROBE_HEADERS = {"Metadata": "true"}
PROBE_TIMEOUT_S = 3
PREPROBE_WAIT_S = 3.5
EGRESS_MARK_PATH = "/work/.render/egress.boot"
#: ``<step> <seconds on the kernel's uptime clock>`` lines a start-up script may leave (``tiers/azure_vm.STEPS``).
STEPS_PATH = "/run/render/steps"
BOOT_ID_PATH = "/proc/sys/kernel/random/boot_id"
#: Set once startup ``preprobe_egress`` completes (or immediately when no probe runs). Starts set so direct
#: unit-test calls to ``_launch_call`` outside ``main()`` never block for ``PREPROBE_WAIT_S``.
_PREPROBE_DONE = threading.Event()
_PREPROBE_DONE.set()


def poll_delay(idle_since_last):
    """Adaptive mailbox poll interval based on seconds since the last command."""
    if idle_since_last < FAST_FOR_S:
        return FAST_S
    if idle_since_last < QUICK_FOR_S:
        return QUICK_S
    if idle_since_last < MID_FOR_S:
        return MID_S
    return SLOW_S


def _open_https(netloc, timeout):
    connect_t = min(CONNECT_TIMEOUT_S, float(timeout))
    connection = http.client.HTTPSConnection(netloc, timeout=connect_t)
    connect = getattr(connection, "connect", None)
    if callable(connect):
        connect()
    if getattr(connection, "sock", None) is not None:
        connection.sock.settimeout(float(timeout))
    return connection


class Wire:
    """Thread-safe pool of kept-alive HTTPS connections per host, reopened when dropped or aged past
    ``KEPT_IDLE_S``. Shared by ``main()`` command GETs and concurrent ``serve()`` answer PUTs."""

    def __init__(self, max_per_host=POOL_MAX_PER_HOST, idle_s=KEPT_IDLE_S):
        self._max = int(max_per_host)
        self._idle_s = float(idle_s)
        self._lock = threading.Lock()
        self._idle = {}

    def _acquire(self, netloc, timeout):
        now = time.monotonic()
        with self._lock:
            bucket = self._idle.get(netloc)
            while bucket:
                conn, used_at = bucket.pop()
                if now - used_at < self._idle_s:
                    if getattr(conn, "sock", None) is not None:
                        conn.sock.settimeout(float(timeout))
                    return conn
                try:
                    conn.close()
                except OSError:
                    pass
        return _open_https(netloc, timeout)

    def _release(self, netloc, conn):
        now = time.monotonic()
        with self._lock:
            bucket = self._idle.setdefault(netloc, [])
            if len(bucket) < self._max:
                bucket.append((conn, now))
                return
        try:
            conn.close()
        except OSError:
            pass

    def call(self, method, url, body=None, headers=None, timeout=READ_TIMEOUT_S):
        parts = urllib.parse.urlsplit(url)
        target = parts.path + ("?" + parts.query if parts.query else "")
        for attempt in (0, 1):
            conn = self._acquire(parts.netloc, timeout)
            try:
                conn.request(method, target, body=body, headers=headers or {})
                answer = conn.getresponse()
                data = answer.read()
                self._release(parts.netloc, conn)
                return answer.status, data
            except (http.client.HTTPException, OSError):
                try:
                    conn.close()
                except OSError:
                    pass
                if attempt:
                    raise

    def close_all(self):
        with self._lock:
            buckets = list(self._idle.values())
            self._idle.clear()
        for bucket in buckets:
            for conn, _ in bucket:
                try:
                    conn.close()
                except OSError:
                    pass


WirePool = Wire
ANSWERS = WirePool()


def _write_atomic(path, raw):
    os.makedirs(os.path.dirname(path) or "/", exist_ok=True)
    part = f"{path}.{threading.get_ident()}.part"
    with open(part, "wb") as f:
        f.write(raw)
    os.replace(part, path)


def _chown_agent_tree(folder):
    if os.geteuid() != 0:
        return
    try:
        import pwd  # POSIX only
        pw = pwd.getpwnam("agent")
    except (ImportError, KeyError):
        return
    uid, gid = pw.pw_uid, pw.pw_gid
    for root, dirs, files in os.walk(folder):
        try:
            os.chown(root, uid, gid)
        except OSError:
            pass
        for entry in dirs + files:
            try:
                os.chown(os.path.join(root, entry), uid, gid)
            except OSError:
                pass


def preprobe_egress(egress_json, *, mark_path=EGRESS_MARK_PATH, boot_id_path=BOOT_ID_PATH, opener=None):
    """Run the real three-URL egress probe during VM boot and write ``/work/.render/egress.boot`` (0600, root-owned)
    ONLY when every probe fails non-2xx. Never skips or mocks the probe: any 2xx response writes nothing so
    ``render_worker.probe_egress`` re-probes and fails closed with ``EGRESS_POLICY_UNVERIFIED``."""
    try:
        egress = json.loads(egress_json) if isinstance(egress_json, str) else egress_json
        if not isinstance(egress, list) or len(egress) != 3:
            return False
        with open(boot_id_path, "r", encoding="utf-8") as f:
            boot_id = f.read().strip()
        if not boot_id:
            return False
    except (OSError, ValueError, TypeError):
        return False

    fetch = opener or urllib.request.urlopen

    def ask(url):
        try:
            req = urllib.request.Request(url, headers=PROBE_HEADERS)
            with fetch(req, timeout=PROBE_TIMEOUT_S) as resp:
                return getattr(resp, "status", None)
        except (urllib.error.URLError, OSError, ValueError):
            return None

    with ThreadPoolExecutor(max_workers=max(1, len(PROBE_URLS))) as pool:
        statuses = list(pool.map(ask, PROBE_URLS))
    if any(status is not None and 200 <= status < 300 for status in statuses):
        return False
    policy = hashlib.sha256(json.dumps(egress, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    mark = f"{boot_id} {policy}\n".encode()
    try:
        os.makedirs(os.path.dirname(mark_path) or "/", exist_ok=True)
        part = f"{mark_path}.{os.getpid()}.part"
        with open(part, "wb") as f:
            f.write(mark)
        os.chmod(part, 0o600)
        os.replace(part, mark_path)
        return True
    except OSError:
        return False


def _run_preprobe(egress_json):
    try:
        preprobe_egress(egress_json)
    finally:
        _PREPROBE_DONE.set()


def _exec_cmd(cmd, timeout_s):
    timeout = float(timeout_s or 300)
    proc = subprocess.Popen(["/bin/bash", "-c", cmd], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, env=ROOT_ENV, cwd="/", start_new_session=True)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, 9)
        out, err = proc.communicate()
        return {"exit_code": 124, "stdout": text(out), "stderr": text(err) + f"\nstopped after {timeout:g} s"}
    return {"exit_code": proc.returncode, "stdout": text(out), "stderr": text(err)}


def _launch_call(command):
    """Atomically write ``call.json`` and ``/work/run/<name>.sh``, claim ``marker`` with ``O_EXCL``, wait for any
    in-flight startup egress pre-probe so ``render_worker`` reuses ``/work/.render/egress.boot`` instead of re-probing
    for 3 s, optionally reset ``idle_s``, and start detached in one mailbox round-trip (same semantics as
    ``sandbox.start``)."""
    user = command.get("user") or "root"
    if user not in ("root", "agent"):
        raise ValueError(f"launch runs as agent or root, not {user}")
    name = str(command["name"])
    if not _LAUNCH_NAME_RE.fullmatch(name):
        raise ValueError(f"invalid launch name {name!r}")
    idle_s = float(command["idle_s"]) if command.get("idle_s") is not None else None
    if idle_s is not None:
        with LOCK:
            STATE["idle_s"] = idle_s
    run_dir = str(command.get("run_dir") or RUN_DIR)
    marker = str(command["marker"])
    call_path = str(command["call_path"])
    os.makedirs(run_dir, exist_ok=True)
    os.makedirs(os.path.dirname(marker) or "/", exist_ok=True)
    try:
        fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        os.close(fd)
    except FileExistsError:
        return {"exit_code": 0, "started": False}
    try:
        _write_atomic(call_path, base64.b64decode(command["call_data"]))
        script_path = os.path.join(run_dir, f"{name}.sh")
        _write_atomic(script_path, str(command["script"]).encode())
        _chown_agent_tree(run_dir)
        # Wait after writing call files so those ms overlap the probe; preprobe only writes egress.boot when all
        # three probes failed non-2xx, so any open route still leaves no mark and render_worker fails closed.
        _PREPROBE_DONE.wait(timeout=PREPROBE_WAIT_S)
        if user == "agent":
            cmd = ["su", "agent", "-s", "/bin/bash", "-c",
                   f"nohup bash {shlex.quote(script_path)} > /dev/null 2>&1 < /dev/null &"]
        else:
            cmd = ["/bin/bash", script_path]
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, env=ROOT_ENV, cwd="/", start_new_session=True)
    except Exception:
        try:
            os.unlink(marker)
        except OSError:
            pass
        raise
    return {"exit_code": 0, "started": True}


def run(command):
    """One command's answer."""
    kind = command.get("kind")
    if kind == "exec":
        return _exec_cmd(command["cmd"], command.get("timeout_s"))
    if kind == "put":
        _write_atomic(command["path"], base64.b64decode(command["data"]))
        return {"exit_code": 0}
    if kind == "get":
        with open(command["path"], "rb") as f:
            return {"exit_code": 0, "data": base64.b64encode(f.read()).decode()}
    if kind == "launch":
        return _launch_call(command)
    if kind == "park":
        idle_s = float(command["idle_s"]) if command.get("idle_s") is not None else None
        reply = _exec_cmd(command["cmd"], command.get("timeout_s"))
        if reply["exit_code"] == 0 and idle_s is not None:
            with LOCK:
                STATE["idle_s"] = idle_s
        return reply
    if kind == "idle":
        with LOCK:
            STATE["idle_s"] = float(command["idle_s"])
        return {"exit_code": 0}
    return {"exit_code": 127, "stderr": f"unknown command {kind!r}"}


def answer(command):
    try:
        return run(command)
    except Exception as error:  # noqa: BLE001 - the engine reads the failure, the agent lives on
        return {"exit_code": 126, "stderr": f"{type(error).__name__}: {error}"[:2000]}


def text(raw):
    return raw[-TEXT_MAX:].decode("utf-8", "replace")


def boot_steps(path=STEPS_PATH, uptime_path="/proc/uptime"):
    """The start-up script's steps and the agent's own start, on the kernel's uptime clock (``/proc/uptime``). Only
    the seconds between two steps count: an Azure VM 17 s old read 1,208 (19 Dec 2026). Step names and numbers only, any
    other line is left out. Empty when the script left none."""
    try:
        with open(path, encoding="utf-8") as f:
            found = re.findall(r"^([a-z_]{1,20}) ([0-9]{1,7}(?:\.[0-9]+)?)$", f.read(4096), re.M)
        with open(uptime_path, encoding="utf-8") as f:
            return {**{name: float(at) for name, at in found}, "agent": float(f.read().split()[0])} if found else {}
    except (OSError, ValueError, IndexError):
        return {}


STATE = {"idle_s": DEFAULT_IDLE_S, "last": time.monotonic(), "running": 0}
LOCK = threading.Lock()


def serve(command):
    try:
        reply = answer(command)
        with LOCK:
            boot = STATE.pop("boot", None)
        body = json.dumps({**reply, "boot": boot} if boot else reply, separators=(",", ":")).encode()
        for wait in (0, 0.5, 1, 2, 4, 8, 15, 30):
            if wait:
                time.sleep(wait)
            try:
                status, _ = ANSWERS.call("PUT", command["out"], body, {"x-ms-blob-type": "BlockBlob",
                                                                       "Content-Type": "application/json"})
            except (http.client.HTTPException, OSError):
                continue
            if status in (200, 201, 403, 409):   # 201 from Azure, 200 from Google: either kept the answer
                return
    finally:
        with LOCK:
            STATE["running"] -= 1
            STATE["last"] = time.monotonic()


def off(why, exit_code=0):
    print(f"render agent: {why}; turning off", flush=True)
    ANSWERS.close_all()
    subprocess.run(["shutdown", "-h", "now"], check=False)
    if exit_code == 0:
        time.sleep(60)
    sys.exit(exit_code)


def main(link):
    egress_expected = os.environ.pop("RENDER_EGRESS_EXPECTED", None)
    if egress_expected:
        _PREPROBE_DONE.clear()
        threading.Thread(target=_run_preprobe, args=(egress_expected,), daemon=True).start()
    else:
        _PREPROBE_DONE.set()
    STATE["boot"] = boot_steps()
    wire, heard, ssl_strikes = Wire(), time.monotonic(), 0
    print("render agent: listening", flush=True)
    while True:
        now = time.monotonic()
        with LOCK:
            quiet = 0.0 if STATE["running"] else now - STATE["last"]
            last = STATE["last"]
        if quiet > STATE["idle_s"]:
            off(f"no command for {quiet:.0f} s")
        try:
            status, raw = wire.call("GET", link)
        except ssl.SSLCertVerificationError as error:
            ssl_strikes += 1
            detail = getattr(error, "verify_message", None) or getattr(error, "reason", None) or type(error).__name__
            print(f"render agent: SSL certificate verification failed ({ssl_strikes}/{SSL_VERIFY_STRIKES}): {detail}",
                  file=sys.stderr, flush=True)
            if ssl_strikes >= SSL_VERIFY_STRIKES:
                off(f"SSL certificate verification failed {ssl_strikes} consecutive times: {detail}", exit_code=1)
                sys.exit(1)
            status, raw = 0, b""
        except (http.client.HTTPException, OSError):
            status, raw = 0, b""
        if status:
            ssl_strikes = 0
        if status == 200:
            heard = now
            command = json.loads(raw)
            link = command["next"]
            with LOCK:
                STATE["running"] += 1
                STATE["last"] = time.monotonic()
            threading.Thread(target=serve, args=(command,), daemon=True).start()
            continue
        if status == 404:
            heard = now
        elif now - heard > DEAF_S or status == 403:
            off("the mailbox answers no more")
        time.sleep(poll_delay(now - last))


if __name__ == "__main__":
    main(sys.stdin.readline().strip())
