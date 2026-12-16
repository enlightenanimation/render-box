"""The one process a Google render machine runs for the engine: it takes the engine's commands from its mailbox and
answers them, as the Azure sandbox service's exec and file calls do (``tiers/gce.py``, which sends this file to the
machine as part of its startup script and speaks to nothing else on it).

The mailbox is a chain of blobs behind signed links. The machine is given one read link at its birth, for command 1;
each command carries the read link of the next one and the write link of its own answer, so the machine holds no
credential, can read no other machine's mail and can write nothing but its own answers. A command that is not there yet
answers 404 and is asked again.

A command is ``{"kind": "exec", "cmd", "timeout_s"}`` (run as root with bash, answered ``{"exit_code", "stdout",
"stderr"}``), ``{"kind": "put", "path", "data"}`` (base64, answered when the bytes are in place), ``{"kind": "get",
"path"}`` (answered with base64) or ``{"kind": "idle", "idle_s"}``. Every command runs in its own thread, because a
poll waits 25 s in one while others run. With no command for ``idle_s`` the machine turns itself off: the engine is
gone or has forgotten it, and nothing must bill for that. Standard library only; it runs as root.
"""
import base64
import http.client
import json
import os
import subprocess
import sys
import threading
import time
import urllib.parse

ROOT_ENV = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root", "LANG": "C.UTF-8"}
#: A command that just came is usually followed by another: the mailbox is asked this often for a while, then slower.
QUICK_S, QUICK_FOR_S, SLOW_S = 0.15, 60.0, 0.5
TEXT_MAX = 900_000
#: The storage did not answer for this long: the machine can no longer be told anything, so it ends.
DEAF_S = 1800.0
DEFAULT_IDLE_S = 900.0


class Wire:
    """One kept HTTPS connection, opened again when it drops."""

    def __init__(self):
        self.kept = {}

    def call(self, method, url, body=None, headers=None, timeout=60):
        parts = urllib.parse.urlsplit(url)
        target = parts.path + ("?" + parts.query if parts.query else "")
        for attempt in (0, 1):
            connection = self.kept.get(parts.netloc)
            if connection is None:
                connection = self.kept[parts.netloc] = http.client.HTTPSConnection(parts.netloc, timeout=timeout)
            try:
                connection.request(method, target, body=body, headers=headers or {})
                answer = connection.getresponse()
                return answer.status, answer.read()
            except (http.client.HTTPException, OSError):
                connection.close()
                self.kept.pop(parts.netloc, None)
                if attempt:
                    raise


def run(command):
    """One command's answer."""
    kind = command.get("kind")
    if kind == "exec":
        timeout = float(command.get("timeout_s") or 300)
        proc = subprocess.Popen(["/bin/bash", "-c", command["cmd"]], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=ROOT_ENV, cwd="/", start_new_session=True)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, 9)
            out, err = proc.communicate()
            return {"exit_code": 124, "stdout": text(out), "stderr": text(err) + f"\nstopped after {timeout:g} s"}
        return {"exit_code": proc.returncode, "stdout": text(out), "stderr": text(err)}
    if kind == "put":
        path = command["path"]
        os.makedirs(os.path.dirname(path) or "/", exist_ok=True)
        part = f"{path}.{threading.get_ident()}.part"
        with open(part, "wb") as f:
            f.write(base64.b64decode(command["data"]))
        os.replace(part, path)
        return {"exit_code": 0}
    if kind == "get":
        with open(command["path"], "rb") as f:
            return {"exit_code": 0, "data": base64.b64encode(f.read()).decode()}
    if kind == "idle":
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


STATE = {"idle_s": DEFAULT_IDLE_S, "last": time.monotonic(), "running": 0}
LOCK = threading.Lock()


def serve(command):
    try:
        body = json.dumps(answer(command), separators=(",", ":")).encode()
        wire = Wire()
        for wait in (0, 0.5, 1, 2, 4, 8, 15, 30):
            time.sleep(wait)
            try:
                status, _ = wire.call("PUT", command["out"], body, {"x-ms-blob-type": "BlockBlob",
                                                                    "Content-Type": "application/json"})
            except (http.client.HTTPException, OSError):
                continue
            if status in (200, 201, 403, 409):   # 201 from Azure, 200 from Google: either kept the answer
                return
    finally:
        with LOCK:
            STATE["running"] -= 1
            STATE["last"] = time.monotonic()


def off(why):
    print(f"render agent: {why}; turning off", flush=True)
    subprocess.run(["shutdown", "-h", "now"], check=False)
    time.sleep(60)
    sys.exit(0)


def main(link):
    wire, heard = Wire(), time.monotonic()
    print("render agent: listening", flush=True)
    while True:
        now = time.monotonic()
        with LOCK:
            quiet = 0.0 if STATE["running"] else now - STATE["last"]
        if quiet > STATE["idle_s"]:
            off(f"no command for {quiet:.0f} s")
        try:
            status, raw = wire.call("GET", link)
        except (http.client.HTTPException, OSError):
            status, raw = 0, b""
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
        time.sleep(QUICK_S if now - STATE["last"] < QUICK_FOR_S else SLOW_S)


if __name__ == "__main__":
    main(sys.stdin.readline().strip())
