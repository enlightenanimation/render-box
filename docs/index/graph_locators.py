"""Check that each method's and verifier's locator is the source file that defines it, and record what was read.

    python3 docs/index/graph_locators.py verify [--only ID ...]   # read each source at its pin; write the record
    python3 docs/index/graph_locators.py propose                   # better files for the weak ones, as JSON lines

A method or verifier node points at one file at a fixed commit. ``verify`` reads that file (raw GitHub content at the
pin, so no API quota) and scores how much of the node's own words (its name and summary) the file contains. A file
that holds at least ``FLOOR`` of them defines the node; a lower score means the locator points at the wrong file,
often a sibling of the right one. ``propose`` reads the weak ones' sibling files and the files their provenance names
and prints the best, for the records to adopt. The record, ``graph-locators.json``, holds per node the locator read,
its sha256 and its score; ``build_graph.py`` fails when a GitHub locator of a method or verifier is not in the record
with that same locator, or scores below the floor, so a locator cannot change without being read again. A locator
that is no GitHub file (a post, a web page) is listed with the reason it is not read.

Word overlap is a screen, not a judge. Where no file scores, a reader (a person or an agent) opens the repository at
the pin and records a verdict beside the score: ``"reader": {"locator", "verdict", "note"}``, ``defines`` for the file
that holds the method's procedure in other words, or ``whole_repository`` when no one file does and the locator is the
repository at its commit. ``verify`` keeps a verdict only while the locator it read stands.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "graph-records.jsonl"
RECORD = HERE / "graph-locators.json"
TYPES = ("method", "verifier")
FLOOR = 0.5
BLOB = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)$")
TREE = re.compile(r"^https://github\.com/([^/]+)/([^/]+)(?:/tree/([^/]+)(?:/(.*?))?)?/?$")
SHA = re.compile(r"^[0-9a-f]{40}$")
STOP = frozenset("about after again against also because before being between both build check could does each every "
                 "first from have into just make more most must only other over same should some such than that their "
                 "them then there these they this those through under until using very what when where which while "
                 "with without would your".split())


def words(text: str) -> set[str]:
    """Content words, lower-cased, crudely stemmed: the same reading for a node and a file."""
    out = set()
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if len(w) < 5 or w in STOP:
            continue
        for end in ("ings", "ing", "ies", "es", "ed", "s"):
            if w.endswith(end) and len(w) - len(end) >= 4:
                w = w[: -len(end)]
                break
        out.add(w)
    return out


def node_words(node: dict) -> set[str]:
    return words(f"{node.get('name') or ''} {node.get('summary') or ''}")


def score(node: dict, text: str) -> float:
    want = node_words(node)
    return round(len(want & words(text)) / len(want), 3) if want else 0.0


def raw(owner: str, name: str, sha: str, path: str) -> bytes | None:
    url = f"https://raw.githubusercontent.com/{owner}/{name}/{sha}/{path}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "graph-locators"}),
                                    timeout=30) as r:
            return r.read()
    except Exception:  # noqa: BLE001 - an unreadable source is recorded as unread, never a pass
        return None


def gh(path: str) -> object | None:
    done = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    return json.loads(done.stdout) if done.returncode == 0 else None


_PINS: dict[tuple[str, str, str], str | None] = {}


def pin(owner: str, name: str, ref: str) -> str | None:
    """The full commit of ``ref``: itself when it is one, else asked of GitHub once per repository and ref."""
    if SHA.match(ref):
        return ref
    key = (owner.lower(), name.lower(), ref)
    if key not in _PINS:
        got = gh(f"repos/{owner}/{name}/commits/{ref}")
        _PINS[key] = got.get("sha") if isinstance(got, dict) else None
    return _PINS[key]


def read(node: dict) -> dict:
    loc = node.get("locator") or ""
    m = BLOB.match(loc)
    if not m:
        return {"locator": loc, "read": False, "reason": "not a GitHub file (a post or a web page)" if loc else "no locator"}
    owner, name, ref, path = m.groups()
    sha = pin(owner, name, ref)
    if not sha:
        return {"locator": loc, "read": False, "reason": f"ref {ref} not found"}
    body = raw(owner, name, sha, path)
    if body is None:
        return {"locator": loc, "read": False, "reason": "file not found at its pin", "pinned": sha}
    text = body.decode("utf-8", "replace")
    return {"locator": loc, "read": True, "pinned": sha, "sha256": hashlib.sha256(body).hexdigest(),
            "score": score(node, text)}


def nodes() -> list[dict]:
    return [r for r in (json.loads(l) for l in RECORDS.read_text(encoding="utf-8").splitlines() if l.strip())
            if r.get("type") in TYPES]


def verify(only: set[str] | None) -> None:
    old = json.loads(RECORD.read_text(encoding="utf-8"))["nodes"] if RECORD.is_file() else {}
    todo = [n for n in nodes() if not only or n["id"] in only]
    with concurrent.futures.ThreadPoolExecutor(16) as pool:
        got = dict(zip((n["id"] for n in todo), pool.map(read, todo)))
    keep = {i for i in (n["id"] for n in nodes())}
    for i, v in got.items():  # a reader's verdict stays only while the locator it read stands
        reader = (old.get(i) or {}).get("reader")
        if reader and reader.get("locator") == v["locator"]:
            v["reader"] = reader
    out = {i: v for i, v in {**old, **got}.items() if i in keep}
    doc = {"about": "Written by graph_locators.py verify: each method's and verifier's locator as read at its pin, with "
                    f"the share of the node's own words the file holds (a file defines the node at {FLOOR} or more). "
                    "build_graph.py holds every GitHub locator to this record; never edit it.",
           "floor": FLOOR, "nodes": dict(sorted(out.items()))}
    RECORD.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    weak = [i for i, v in out.items() if v.get("read") and v["score"] < FLOOR]
    unread = [i for i, v in out.items() if not v.get("read")]
    print(f"graph_locators: {len(out)} nodes, {len(weak)} below {FLOOR}, {len(unread)} not read", file=sys.stderr)


def candidates(node: dict, owner: str, name: str, sha: str, path: str) -> list[str]:
    """Sibling files of the locator and the files of the same repository its provenance names."""
    folder = path.rsplit("/", 1)[0] if "/" in path else ""
    listing = gh(f"repos/{owner}/{name}/contents/{folder}?ref={sha}") or []
    found = [e["path"] for e in listing if isinstance(e, dict) and e.get("type") == "file"
             and re.search(r"\.(md|mdx|txt|py|js|ts|json|ya?ml)$", e["path"])]
    for part in re.split(r"[;,]", node.get("provenance") or ""):
        part = part.strip()
        m = BLOB.match(part)
        if m and m.group(1).lower() == owner.lower() and m.group(2).lower() == name.lower():
            found.append(m.group(4))
        elif part.lower().startswith(f"{owner}/{name}".lower()):
            found += [p for p in part.split()[1:] if "/" in p or "." in p]
    found = sorted(dict.fromkeys(found), key=lambda p: (p.rsplit("/", 1)[-1] not in ("SKILL.md", "README.md"),
                                                         not p.endswith(".md")))
    return [p for p in found if p != path][:25]


def propose(only: set[str] | None = None) -> None:
    """For each node whose locator is weak, a folder, or missing at its pin, and no reader has judged: the best file
    among the locator's folder and the files its provenance names, read at the pin, as one JSON line."""
    rec = json.loads(RECORD.read_text(encoding="utf-8"))["nodes"]
    todo = [n for n in nodes() if (only is None or n["id"] in only) and
            ((rec.get(n["id"]) or {}).get("reader") or {}).get("locator") != n.get("locator")]
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        for line in pool.map(lambda n: better(n, rec.get(n["id"]) or {}), todo):
            if line:
                print(line, flush=True)


def better(node: dict, v: dict) -> str | None:
    """The best file for one node, as a JSON line, or None when its locator already defines it or is no GitHub one."""
    loc = node.get("locator") or ""
    if v.get("read") and v["score"] >= FLOOR:
        return None
    m, t = BLOB.match(loc), TREE.match(loc)
    if m:
        owner, name, ref, path = m.groups()
    elif t:
        owner, name, ref, folder = t.groups()
        ref, path = ref or "HEAD", f"{folder.rstrip('/')}/" if folder else ""
    else:
        return None
    sha = v.get("pinned") or pin(owner, name, ref)
    if not sha:
        return None
    best = (v.get("score") or 0.0, path if m else "")
    listing = candidates(node, owner, name, sha, path if m else f"{path}x")
    for cand in listing:
        body = raw(owner, name, sha, cand)
        if body is not None:
            best = max(best, (score(node, body.decode("utf-8", "replace")), cand))
    return json.dumps({"id": node["id"], "from": v.get("score"), "to": best[0], "locator":
                       f"https://github.com/{owner}/{name}/blob/{sha}/{best[1]}" if best[1] else None})


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=("verify", "propose"))
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args(argv)
    only = set(args.only) if args.only else None
    verify(only) if args.step == "verify" else propose(only)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
