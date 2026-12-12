"""The merge queue of one target world: entries land in trains when the minimum checks pass, with no ballot,
sign-off or waiting stage (part 5 of the expansion map, number 14).

A branch that is ready is submitted to its target's queue. Whoever leads the swarm calls ``run``, and each call does
a bounded amount of work and says whether there is more: nothing here runs on its own, holds a timer, or schedules
anything. The queue is one series of records in the target world, ``queue/<rev as 8 digits>.json``
(``render.world_queue.v1``), each revision written create-only, so two writers never both become one revision and a
lost race reads again (``CHANGE_TRIES``), like a group.

**A train.** ``run`` takes up to ``batch_max`` (at most ``BATCH_MAX``, 8) queued entries in submission order, from
the target's head (the train's ``base``). It first checks each entry alone at tier 0 against the base's control
files (what is attributable to one entry needs no bisect): no ``conflicts/`` file, ``owners.json`` and
``world.types.json`` parse, every path it changed is its own (``worldmerge.owns``: else ``PATH_NOT_OWNED``), no
derived path changed by hand while none of its sources did (``DERIVED_EDITED``), and no frozen path
(``QUEUE_PATH_FROZEN``, escalated). The rest merge in order, in memory, by ``worldmerge.plan`` against each entry's
nearest common version with the base. A conflict that the queue has seen settled before, with the same path and the
same base, ours and theirs bytes, replays that settlement as a suggestion, and the checks below judge the result as
they judge everything else (decision 8). Any other conflict refuses that entry ``MERGE_CONFLICTED`` with its
conflict records, for a merge session (the render-box-merge skill); the others go on. The merged tree is then
checked against the base:

- ``tier0``: at most ``MAX_FILES`` files and no ``conflicts/`` path.
- ``tier1``, non-regression: each timeline in ``config.checks.timelines`` (``perf.check``) has no lane with more
  failures than the base's; the rubric in ``config.checks.env`` (a ``render.env.v1`` path and ``reports: {verifier
  id: path of its metrics.json}``) has no verifier scoring below the base's. Perf lanes are blockers; an env verifier
  is one when its rubric says so. A check that cannot run is ``not_measured`` and fails.
- ``rebuild``: no derived path the base held is left missing by the merge (its sources changed and nobody rebuilt it);
  a timeline's stale ``derived_from`` hash fails ``tier1``'s schema lane.

Green, the train lands on its own (decision 3): ``Worlds.compose`` writes the target's next version from the merged
tree, ``by: {queue: {train, entries}}``, only on the head the train started from, and the version is tagged
``queue-<n>`` with the three checks. A head that moved meanwhile puts the train's entries back in the queue.

**Bisect.** A red train bisects by prefixes: prefix 0 is the base, green; the whole train is red; each step checks
the middle prefix. The first entry whose prefix is red is the culprit, which is checked once more alone on the base
(``alone``: green says its red came from its interaction with the entries before it, named in ``after``). The checks
run in process over stored bytes, so a red reproduces; a store that fails mid-step ends the call
``STAGING_UNAVAILABLE`` and blames no one. The prefix before the culprit lands; the culprit is refused, or escalated
when it worsened a blocker lane (decision 7: such a merge never lands); the entries after it return to the queue.
Each prefix check is one step; a call takes ``max_steps`` (default ``STEPS_DEFAULT``, at most ``STEPS_MAX``) and
keeps the rest in ``work``, the train's continuation, which the next ``run`` picks up. A run holds the queue
``LEASE_S`` from its first write (``lease``): a second run meanwhile is ``QUEUE_BUSY``.

**Revert.** ``revert`` takes back a landed entry as the target's next version, ``by: {queue: {revert}}``: each path
it changed goes back to its bytes before the entry where the head still holds the entry's bytes; any path changed
since is ``QUEUE_REVERT_CONFLICT``, escalated, and nothing is written. With ``bisect: {good, bad, check?}``
instead of an entry it first finds the culprit: the landed trains between the two target versions are bisected by
the check (``tier1``, ``rebuild`` or ``all``) against version ``good``, then that train's entries by prefix, a step
each, its continuation in ``revert_work``. A path reverted ``THRASH_REVERTS`` times inside ``THRASH_WINDOW_S``
freezes (``QUEUE_THRASH``) and escalates to its owner.

**Freeze and spend.** ``config`` freezes globs, or the whole queue (``frozen``: ``QUEUE_FROZEN`` on submit), and sets
budgets. Each entry's spend is measured, not told: the calls and sessions its branch's versions name (``by``), plus
those the entry cites, each read once through ``spend_of`` (the engine's own record of that call's or session's
machine seconds: a call's ``running_s``, a session's ``held_s``; a session's calls count with their session). Only
when no cited or named id has a record does a ``spend.machine_s`` the submitter sent count, marked ``reported``;
credits have no engine record and are always ``reported``. The spend of a group's entries is held against the
group's budget (or ``config.budgets[group]``), a member's against the member's, and all against ``config.budget``.
An entry that takes any of them over trips the breaker: it is kept ``refused`` ``QUEUE_SPEND_BREAKER`` with the
breaker, and the submit is refused naming it, until a budget is raised.

An escalation names ``owner``: the lowest common owner of the entry's paths in ``owners.json`` (one owner, else the
longest shared dotted prefix of their names), or null for the target's director.

Public API: ``Queue(worlds, *, images, spend_of=None)`` with ``submit``, ``get``, ``run``, ``revert`` and
``config``, each ``async (tenant, scope, target, body)``; ``KIND``, ``ENTRY_KIND``, ``RUN_KIND``, ``REVERT_KIND``, ``BATCH_MAX``, ``STEPS_DEFAULT``, ``STEPS_MAX``,
``LEASE_S``, ``THRASH_REVERTS``, ``THRASH_WINDOW_S``, ``CHECKS``.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re
import secrets
from typing import Any, Callable, Mapping, Sequence

from . import perf, worldmerge
from .protocol import SHA256_RE, TAG_RE, RenderRefusal, iso, valid_path
from .world import CHANGE_TRIES, MAX_FILES, WORLD_ID_RE, actor_of, scope_of, version_number

KIND = "render.world_queue.v1"
ENTRY_KIND, RUN_KIND, REVERT_KIND = ("render.world_queue_entry.v1", "render.world_queue_run.v1",
                                     "render.world_queue_revert.v1")
QUEUE = "queue/"
BATCH_MAX = 8
STEPS_DEFAULT, STEPS_MAX = 4, 16
LEASE_S = 300
THRASH_REVERTS, THRASH_WINDOW_S = 3, 3600
CHECKS = ("tier0", "tier1", "rebuild")
ENTRIES_KEPT, TRAINS_KEPT, REVERTS_KEPT, RESOLUTIONS_MAX = 200, 50, 200, 256
CITED_MAX, RESOLUTIONS_SENT_MAX, TIMELINES_MAX, FREEZE_MAX = 64, 64, 32, 64
EPS = 1e-9
_REV = re.compile(r"\d{8}\.json")
_ID = re.compile(r"[A-Za-z0-9_.:-]{1,128}")

SpendOf = Callable[[str, str, str, str], "float | None"]


def _sha(files: Mapping[str, Mapping[str, Any]], path: str) -> str | None:
    f = files.get(path)
    if f is None:
        return None
    return f["sha256"] if "sha256" in f else hashlib.sha256(f["content"]).hexdigest()


def _tree_key(files: Mapping[str, Mapping[str, Any]]) -> str:
    return hashlib.sha256(json.dumps(sorted((p, _sha(files, p)) for p in files)).encode()).hexdigest()


def _budget(raw: Any, what: str) -> dict[str, float] | None:
    if raw is None:
        return None
    if (not isinstance(raw, dict) or not set(raw) <= {"machine_s", "credits"}
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 for v in raw.values())):
        raise RenderRefusal("BAD_REQUEST", f"{what} is {{machine_s?, credits?}}, each a number from 0")
    return {k: float(v) for k, v in raw.items()}


def _over(spent: Mapping[str, float], budget: Mapping[str, float] | None) -> str | None:
    """The measure ``spent`` takes past ``budget``, None when within it (or no budget)."""
    for key, limit in (budget or {}).items():
        if spent.get(key, 0.0) > limit + EPS:
            return key
    return None


def _owner(paths: Sequence[str], owners: Mapping[str, Any]) -> str | None:
    """The lowest common owner of ``paths``: one owner, else the longest dotted prefix their names share; None."""
    names = sorted({o for p in paths if (o := worldmerge.owner_of(p, owners)) is not None})
    if not names:
        return None
    parts = [n.split(".") for n in names]
    common = []
    for level in zip(*parts):
        if len(set(level)) != 1:
            break
        common.append(level[0])
    return ".".join(common) or None


def _refusal(code: str, message: str, **details: Any) -> dict[str, Any]:
    return {"code": code, "message": message[:500], **({"details": details} if details else {})}


class Queue:
    def __init__(self, worlds: Any, *, images: Mapping[str, str], spend_of: SpendOf | None = None) -> None:
        self.worlds, self.images, self.spend_of = worlds, dict(images), spend_of
        self.store, self.clock = worlds.store, worlds.clock

    # -- the record: revisions, create-only ----------------------------------------------------------------------

    def _prefix(self, tenant: str, scope: str, target: str) -> str:
        return f"worlds/{tenant}/{scope}/{target}/{QUEUE}"

    def _load(self, tenant: str, scope: str, target: str) -> dict[str, Any]:
        """The current revision; a fresh queue (``rev: -1``, never stored) when there is none."""
        prefix = self._prefix(tenant, scope, target)
        revs = sorted(n[len(prefix):] for n in self.store.names(prefix) if _REV.fullmatch(n[len(prefix):]))
        if revs:
            return json.loads(self.store.read(prefix + revs[-1]) or b"{}")
        return {"kind": KIND, "world": target, "rev": -1, "at": None, "actor": None,
                "config": {"checks": {"timelines": [], "env": None}, "batch_max": BATCH_MAX, "freeze": [],
                           "frozen": False, "budget": None, "budgets": {}},
                "seq": 0, "trains_seq": 0, "entries": [], "trains": [], "work": None, "revert_work": None,
                "lease": None, "reverts": [], "resolutions": [], "breakers": [], "green": None}

    def _next(self, tenant: str, scope: str, target: str, edit: Callable[[dict[str, Any]], Any], *,
              actor: str | None = None, if_rev: Any = None) -> tuple[dict[str, Any], Any]:
        """Write the next revision as ``edit`` makes it from the current one, ``(doc, edit's answer)``.
        ``QUEUE_MOVED`` when ``if_rev`` is not the current revision; a lost race reads again."""
        for _ in range(CHANGE_TRIES):
            doc = self._load(tenant, scope, target)
            if if_rev is not None and doc["rev"] != if_rev:
                raise RenderRefusal("QUEUE_MOVED", f"the queue of {target} is at revision {doc['rev']}, not {if_rev}",
                                    409, details={"rev": doc["rev"]})
            doc = copy.deepcopy(doc)
            doc["rev"] += 1
            answer = edit(doc)
            doc["at"], doc["actor"] = iso(self.clock()), actor
            self._prune(doc)
            body = json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()
            if self.store.write_once(f"{self._prefix(tenant, scope, target)}{doc['rev']:08d}.json", body):
                return doc, answer
        raise RenderRefusal("QUEUE_MOVED", f"the queue of {target} kept moving: read it and send again", 409)

    @staticmethod
    def _prune(doc: dict[str, Any]) -> None:
        done = [e for e in doc["entries"] if e["state"] not in ("queued", "testing")]
        drop = {e["id"] for e in done[:max(0, len(done) - ENTRIES_KEPT)]}
        doc["entries"] = [e for e in doc["entries"] if e["id"] not in drop]
        doc["trains"] = doc["trains"][-TRAINS_KEPT:]
        doc["reverts"] = doc["reverts"][-REVERTS_KEPT:]
        doc["resolutions"] = doc["resolutions"][-RESOLUTIONS_MAX:]

    @staticmethod
    def _entry(doc: Mapping[str, Any], entry_id: str) -> dict[str, Any]:
        found = next((e for e in doc["entries"] if e["id"] == entry_id), None)
        if found is None:
            raise RenderRefusal("QUEUE_ENTRY_NOT_FOUND", f"the queue holds no entry {str(entry_id)[:63]}", 404)
        return found

    def _view(self, doc: Mapping[str, Any]) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for e in doc["entries"]:
            counts[e["state"]] = counts.get(e["state"], 0) + 1
        return {**doc, "counts": counts}

    # -- reading worlds ------------------------------------------------------------------------------------------

    def _files(self, tenant: str, scope: str, world: str, version: int | None) -> tuple[dict[str, Any], int]:
        record = self.worlds.record(tenant, scope, world, version)
        return {f["path"]: f for f in record["files"]}, record["version"]

    def _read(self, tenant: str, scope: str, files: Mapping[str, Mapping[str, Any]], path: str) -> bytes | None:
        f = files.get(path)
        if f is None:
            return None
        return f["content"] if "content" in f else self.worlds.blob(tenant, scope, f["sha256"])

    def _control(self, tenant: str, scope: str, files: Mapping[str, Any]) -> tuple[dict[str, Any], list[Any]]:
        owners = worldmerge.owners_of(self._read(tenant, scope, files, worldmerge.OWNERS_FILE))
        rules = worldmerge.types_of(self._read(tenant, scope, files, worldmerge.TYPES_FILE))
        return owners, rules

    def _change_of(self, tenant: str, scope: str, base: tuple[str, int], entry: Mapping[str, Any],
                   memo: dict[str, Any]) -> dict[str, Any]:
        """An entry's change against ``base``: its nearest common version's files (``before``), its own (``after``)
        and the paths that differ (``paths``)."""
        key = f"{base}:{entry['world']}:{entry['version']}"
        if key not in memo:
            mb = self.worlds.merge_base(tenant, scope, base, (entry["world"], entry["version"]))
            after, _ = self._files(tenant, scope, entry["world"], entry["version"])
            before = {f["path"]: f for f in (mb["files"] if mb is not None else [])}
            paths = sorted(p for p in before.keys() | after.keys() if _sha(before, p) != _sha(after, p))
            memo[key] = {"before": before, "after": after, "paths": paths}
        return memo[key]

    # -- tier 0 for one entry ------------------------------------------------------------------------------------

    def _tier0_entry(self, tenant: str, scope: str, doc: Mapping[str, Any], base_files: Mapping[str, Any],
                     entry: Mapping[str, Any], change: Mapping[str, Any]) -> dict[str, Any] | None:
        """What refuses this entry alone (``{state, reason, owner?}``), None when it may ride a train."""
        frozen = [p for p in change["paths"] if any(worldmerge.glob_match(f["glob"], p)
                                                     for f in doc["config"]["freeze"])]
        try:
            owners, rules = self._control(tenant, scope, base_files)
            self._control(tenant, scope, change["after"])   # the branch's own control files parse
        except RenderRefusal as refusal:
            return {"state": "refused", "reason": _refusal("WORLD_CONTROL_INVALID", refusal.message)}
        if frozen:
            return {"state": "escalated", "owner": _owner(frozen, owners),
                    "reason": _refusal("QUEUE_PATH_FROZEN", f"{len(frozen)} path(s) are frozen: "
                                       f"{', '.join(frozen)[:300]}", paths=frozen[:50])}
        held = [p for p in change["after"] if p.startswith(worldmerge.CONFLICTS)]
        if held:
            return {"state": "refused", "reason": _refusal("MERGE_CONFLICTED", "the branch still holds conflicts/ "
                                                           "records", paths=held[:50])}
        name = entry.get("name")
        if name:
            alien = [p for p in change["paths"] if (o := worldmerge.owner_of(p, owners)) is not None
                     and not worldmerge.owns(name, o)]
            if alien:
                return {"state": "refused", "reason": _refusal(
                    "PATH_NOT_OWNED", f"branch {name} changed {len(alien)} path(s) another branch owns: "
                    f"{', '.join(alien)[:300]}", paths=alien[:50])}
        kinds = {p: worldmerge.kind_of(p, rules) for p in change["paths"]}
        sources = [p for p in change["paths"] if not kinds[p]["derived"]]
        by_hand = [p for p in change["paths"] if kinds[p]["derived"] and p in change["after"]
                   and not any(not kinds[p]["derived_from"] or any(worldmerge.glob_match(g, q)
                                                                   for g in kinds[p]["derived_from"])
                               for q in sources)]
        if by_hand:
            return {"state": "refused", "reason": _refusal(
                "DERIVED_EDITED", f"derived path(s) changed while none of their sources did: "
                f"{', '.join(by_hand)[:300]}: rebuild them from their sources", paths=by_hand[:50])}
        return None

    # -- the merged tree and its checks --------------------------------------------------------------------------

    @staticmethod
    def _resolution(doc: Mapping[str, Any], conflict: Mapping[str, Any]) -> dict[str, Any] | None:
        sha = lambda side: (conflict.get(side) or {}).get("sha256")  # noqa: E731
        pair = sorted([sha("ours") or "", sha("theirs") or ""])
        return next((r for r in reversed(doc["resolutions"]) if r["path"] == conflict["path"]
                     and r["base"] == sha("base") and sorted([r["ours"] or "", r["theirs"] or ""]) == pair), None)

    def _merge(self, tenant: str, scope: str, doc: Mapping[str, Any], base: tuple[str, int],
               base_files: Mapping[str, Any], entries: Sequence[Mapping[str, Any]],
               memo: dict[str, Any]) -> dict[str, Any]:
        """The entries merged in order onto the base: ``{files, replayed}`` or ``{conflict: entry id, records}``."""
        _, rules = self._control(tenant, scope, base_files)
        acc = dict(base_files)
        replayed = []
        for e in entries:
            change = self._change_of(tenant, scope, base, e, memo)
            done = worldmerge.plan(list(change["before"].values()), list(acc.values()),
                                   list(change["after"].values()), rules,
                                   lambda sha: self.worlds.blob(tenant, scope, sha))
            files = dict(done.files)
            missing = []
            for c in done.conflicts:
                found = self._resolution(doc, c)
                if found is None:
                    missing.append(c)
                    continue
                if found["result"] is None:
                    files.pop(c["path"], None)
                else:
                    files[c["path"]] = {"path": c["path"], **found["result"]}
                replayed.append({"entry": e["id"], "path": c["path"], "from": found.get("from")})
            if missing:
                return {"conflict": e["id"], "records": missing}
            acc = files
        return {"files": acc, "replayed": replayed}

    def _checks(self, tenant: str, scope: str, doc: Mapping[str, Any], files: Mapping[str, Any],
                parent: Mapping[str, Any], which: str = "all") -> dict[str, Any]:
        """``{checks: [{id, status}], failures, blockers}`` of a tree against its parent tree."""
        failures, blockers, statuses = [], [], {}
        read_c = lambda p: self._read(tenant, scope, files, p)  # noqa: E731
        read_p = lambda p: self._read(tenant, scope, parent, p)  # noqa: E731
        size = lambda tree: lambda p: tree[p]["bytes"] if p in tree and "bytes" in tree[p] else (  # noqa: E731
            len(tree[p]["content"]) if p in tree else None)
        if which in ("all", "tier0"):
            bad = [p for p in files if p.startswith(worldmerge.CONFLICTS)]
            if len(files) > MAX_FILES:
                failures.append({"check": "tier0", "code": "WORLD_TOO_MANY_FILES", "count": len(files)})
            if bad:
                failures.append({"check": "tier0", "code": "MERGE_CONFLICTED", "paths": bad[:50]})
            statuses["tier0"] = "fail" if any(f["check"] == "tier0" for f in failures) else "pass"
        if which in ("all", "tier1"):
            statuses["tier1"] = "pass"
            for tl in doc["config"]["checks"]["timelines"]:
                cand = perf.check(tl, read_c, lambda p: _sha(files, p), size(files)) if tl in files else None
                par = perf.check(tl, read_p, lambda p: _sha(parent, p), size(parent)) if tl in parent else None
                if cand is None:
                    failures.append({"check": "tier1", "code": "NOT_MEASURED", "timeline": tl})
                    blockers.append(f"perf:{tl}")
                    statuses["tier1"] = "fail"
                    continue
                for lane, row in cand["lanes"].items():
                    before = (par["lanes"].get(lane) or {}).get("failed", 0) if par is not None else 0
                    if row["failed"] > before:
                        failures.append({"check": "tier1", "code": "LANE_REGRESSED", "lane": f"perf:{tl}:{lane}",
                                         "failed": row["failed"], "parent_failed": before,
                                         "examples": [f for f in cand["failures"] if f.get("lane") == lane][:5]})
                        blockers.append(f"perf:{tl}:{lane}")
                        statuses["tier1"] = "fail"
            env = doc["config"]["checks"]["env"]
            if env is not None:
                self._env_checks(env, read_c, read_p, failures, blockers, statuses)
        if which in ("all", "rebuild"):
            _, rules = self._control(tenant, scope, parent)
            lost = sorted(p for p in parent if p not in files and worldmerge.kind_of(p, rules)["derived"])
            if lost:
                failures.append({"check": "rebuild", "code": "REBUILD_MISSING", "paths": lost[:50]})
            statuses["rebuild"] = "fail" if lost else "pass"
        return {"checks": [{"id": c, "status": statuses[c]} for c in CHECKS if c in statuses],
                "failures": failures[:50], "blockers": sorted(set(blockers)),
                "green": all(s == "pass" for s in statuses.values())}

    @staticmethod
    def _env_checks(env: Mapping[str, Any], read_c: Callable, read_p: Callable, failures: list, blockers: list,
                    statuses: dict) -> None:
        from . import measure_verbs  # noqa: PLC0415 - the op table loads only when a rubric is declared

        def doc_of(read: Callable, path: str) -> Any:
            raw = read(path)
            try:
                return json.loads(raw) if raw is not None else None
            except ValueError:
                return None
        rubric = doc_of(read_c, env["path"])
        verifiers = rubric.get("verifiers") if isinstance(rubric, dict) else None
        if not isinstance(verifiers, list) or measure_verbs.rubric_problems(verifiers):
            failures.append({"check": "tier1", "code": "NOT_MEASURED", "env": env["path"],
                             "detail": "no render.env.v1 rubric there"})
            statuses["tier1"] = "fail"
            return
        for v in verifiers:
            path = env["reports"].get(v["id"])
            cand, why = measure_verbs.lane_reading(v, doc_of(read_c, path)) if path else (None, "no report path")
            par, _ = measure_verbs.lane_reading(v, doc_of(read_p, path)) if path else (None, None)
            lane = f"env:{v['id']}"
            if cand is None:
                failures.append({"check": "tier1", "code": "NOT_MEASURED", "lane": lane, "detail": why})
            elif par is not None and cand < par - EPS:
                failures.append({"check": "tier1", "code": "LANE_REGRESSED", "lane": lane, "score": cand,
                                 "parent_score": par})
            else:
                continue
            statuses["tier1"] = "fail"
            if v.get("blocker"):
                blockers.append(lane)

    def _judge(self, tenant: str, scope: str, doc: Mapping[str, Any], work: Mapping[str, Any], ids: Sequence[str],
               memo: dict[str, Any]) -> dict[str, Any]:
        """A prefix (``ids``) merged on the train's base and checked: ``{verdict: green, red or conflict, ...}``."""
        base = (doc["world"], work["base"]["version"])
        base_files, _ = self._files(tenant, scope, doc["world"], work["base"]["version"])
        entries = [self._entry(doc, i) for i in ids]
        merged = self._merge(tenant, scope, doc, base, base_files, entries, memo)
        if "conflict" in merged:
            return {"verdict": "conflict", **merged}
        key = _tree_key(merged["files"])
        if key not in memo:
            memo[key] = self._checks(tenant, scope, doc, merged["files"], base_files)
        judged = memo[key]
        return {"verdict": "green" if judged["green"] else "red", "files": merged["files"],
                "replayed": merged["replayed"], **judged}

    # -- landing -------------------------------------------------------------------------------------------------

    async def _land(self, tenant: str, scope: str, doc: Mapping[str, Any], work: Mapping[str, Any],
                    ids: Sequence[str], judged: Mapping[str, Any], actor: str | None) -> dict[str, Any] | None:
        """Compose the train's version and tag it; None when the head moved (the entries go back in line)."""
        entries = [self._entry(doc, i) for i in ids]
        by = {"queue": {"train": work["train"], "entries": [{"world": e["world"], "version": e["version"]}
                                                              for e in entries]}}
        try:
            record = await self.worlds.blocking(lambda: self.worlds.compose(
                tenant, scope, doc["world"], list(judged["files"].values()), if_head=work["base"]["version"], by=by,
                images=self.images, actor=actor))
        except RenderRefusal as refusal:
            if refusal.code == "WORLD_MOVED":
                return None
            raise
        self.worlds.wake(tenant, scope, doc["world"])
        tag = f"queue-{work['train']}"
        await self.worlds.tag(tenant, scope, doc["world"], record["version"], tag, checks=judged["checks"],
                              actor=actor)
        return {"version": record["version"], "tag": tag, "record": record}

    @staticmethod
    def _settle(doc: dict[str, Any], ids: Sequence[str], state: str, **extra: Any) -> None:
        for e in doc["entries"]:
            if e["id"] in ids:
                e["state"] = state
                e.update(extra)

    def _record_landing(self, doc: dict[str, Any], ids: Sequence[str], landed: Mapping[str, Any],
                        changes: Mapping[str, Any]) -> None:
        """Mark entries landed and keep the resolutions they carried (decision 8)."""
        for e in doc["entries"]:
            if e["id"] not in ids:
                continue
            e.update(state="landed", landed={"version": landed["version"], "tag": landed["tag"]})
            after = changes.get(e["id"], {})
            for r in e.get("resolutions") or ():
                f = after.get(r["path"])
                doc["resolutions"].append({**r, "result": {"sha256": f["sha256"], "bytes": f["bytes"]}
                                           if f is not None else None, "from": e["id"]})
        doc["green"] = {"version": landed["version"], "tag": landed["tag"]}

    # -- the verbs -----------------------------------------------------------------------------------------------

    async def get(self, tenant: str, scope: Any, target: str, body: Any = None) -> dict[str, Any]:
        scope = scope_of(scope)

        def read() -> dict[str, Any]:
            self.worlds.record(tenant, scope, target, None)
            return self._view(self._load(tenant, scope, target))
        return await self.worlds.blocking(read)

    async def submit(self, tenant: str, scope: Any, target: str, body: Any) -> dict[str, Any]:
        if not isinstance(body, dict) or not set(body) <= {"scope", "branch", "version", "calls", "sessions", "spend",
                                                           "resolutions", "actor"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, branch, version?, calls?, sessions?, spend?, "
                                "resolutions?, actor?}")
        scope, actor = scope_of(scope), actor_of(body.get("actor"))
        branch, version = body.get("branch"), body.get("version")
        if not isinstance(branch, str) or not WORLD_ID_RE.fullmatch(branch) or branch == target:
            raise RenderRefusal("BAD_REQUEST", "branch is the world id of the branch to land, not the target")
        if version is not None and not version_number(version):
            raise RenderRefusal("BAD_REQUEST", "version is a version number from 0; absent is the branch head")
        cited = {}
        for kind in ("calls", "sessions"):
            raw = body.get(kind) or []
            if (not isinstance(raw, list) or len(raw) > CITED_MAX
                    or not all(isinstance(i, str) and _ID.fullmatch(i) for i in raw)):
                raise RenderRefusal("BAD_REQUEST", f"{kind} lists at most {CITED_MAX} ids")
            cited[kind] = list(dict.fromkeys(raw))
        reported = _budget(body.get("spend"), "spend")
        resolutions = self._checked_resolutions(body.get("resolutions"))
        history = await self.worlds.history(tenant, scope, branch)
        group = None
        trunk_branch = history.get("branch") or {}
        if trunk_branch.get("group"):
            try:
                group = await self.worlds.group_get(tenant, scope, trunk_branch["trunk"], trunk_branch["group"])
            except RenderRefusal:
                group = None

        def work() -> dict[str, Any]:
            doc0 = self._load(tenant, scope, target)
            if doc0["config"]["frozen"]:
                raise RenderRefusal("QUEUE_FROZEN", f"the queue of {target} is frozen", 409)
            head = self.worlds.record(tenant, scope, target, None)
            record = self.worlds.record(tenant, scope, branch, version)
            if self.worlds.merge_base(tenant, scope, (target, head["version"]),
                                      (branch, record["version"])) is None:
                raise RenderRefusal("QUEUE_UNRELATED", f"world {branch} shares no history with {target}", 409)
            spend = self._spend(tenant, scope, history, record["version"], cited, reported)
            member = None
            if group is not None:
                member = next((m for m in group["members"] if m.get("world") == branch), None)

            def edit(doc: dict[str, Any]) -> dict[str, Any]:
                same = next((e for e in doc["entries"] if e["world"] == branch and e["version"] == record["version"]
                             and e["state"] in ("queued", "testing")), None)
                if same is not None:
                    return {"entry": same, "already": True, "breaker": None}
                doc["seq"] += 1
                entry = {"id": f"e{doc['seq']}", "world": branch, "version": record["version"],
                         "name": (record.get("branch") or {}).get("name"),
                         "group": {"world": group["world"], "name": group["name"]} if group else None,
                         "member": member["name"] if member else None, "actor": actor, "at": iso(self.clock()),
                         "state": "queued", "spend": spend, "resolutions": resolutions, "cited": cited}
                breaker = self._breaker(doc, entry, group, member)
                if breaker is not None:
                    entry.update(state="refused", reason=_refusal(
                        "QUEUE_SPEND_BREAKER", f"{breaker['scope']} {breaker['name']} spent {breaker['spent']} "
                        f"{breaker['measure']}, over its budget of {breaker['budget']}", breaker=breaker))
                    doc["breakers"].append(breaker)
                doc["entries"].append(entry)
                return {"entry": entry, "already": False, "breaker": breaker}
            doc, answer = self._next(tenant, scope, target, edit, actor=actor)
            if answer["breaker"] is not None:
                raise RenderRefusal("QUEUE_SPEND_BREAKER", answer["entry"]["reason"]["message"], 409,
                                    details={"entry": answer["entry"], "breaker": answer["breaker"],
                                             "rev": doc["rev"]})
            queued = [e["id"] for e in doc["entries"] if e["state"] == "queued"]
            entry = answer["entry"]
            return {"kind": ENTRY_KIND, "queue": target, "rev": doc["rev"], "entry": entry, "already": answer["already"],
                    "position": queued.index(entry["id"]) + 1 if entry["id"] in queued else None}
        return await self.worlds.blocking(work)

    @staticmethod
    def _checked_resolutions(raw: Any) -> list[dict[str, Any]]:
        raw = [] if raw is None else raw
        ok_sha = lambda v: v is None or (isinstance(v, str) and SHA256_RE.fullmatch(v))  # noqa: E731
        if (not isinstance(raw, list) or len(raw) > RESOLUTIONS_SENT_MAX
                or not all(isinstance(r, dict) and set(r) <= {"path", "base", "ours", "theirs", "choice"}
                           and isinstance(r.get("path"), str) and valid_path(r["path"])
                           and all(ok_sha(r.get(k)) for k in ("base", "ours", "theirs"))
                           and r.get("choice") in worldmerge.CHOICES and r["choice"] != "escalate" for r in raw)):
            raise RenderRefusal("BAD_REQUEST", f"resolutions lists at most {RESOLUTIONS_SENT_MAX} {{path, base, ours, "
                                "theirs (sha256 or null), choice}: how this branch settled a conflict")
        return [{"path": r["path"], "base": r.get("base"), "ours": r.get("ours"), "theirs": r.get("theirs"),
                 "choice": r["choice"]} for r in raw]

    def _spend(self, tenant: str, scope: str, history: Mapping[str, Any], upto: int, cited: Mapping[str, list],
               reported: Mapping[str, float] | None) -> dict[str, Any]:
        """The entry's measured spend (module docstring, Freeze and spend)."""
        sessions, calls = list(cited["sessions"]), []
        for row in history.get("versions") or ():
            by = row.get("by") or {}
            if row["version"] <= upto and isinstance(by.get("session"), str):
                sessions.append(by["session"])
            elif row["version"] <= upto and isinstance(by.get("call"), str):
                calls.append(by["call"])
        calls.extend(cited["calls"])
        sessions, calls = list(dict.fromkeys(sessions)), [c for c in dict.fromkeys(calls)]
        seconds, receipted, unreceipted = 0.0, [], []
        for kind, ids in (("session", sessions), ("call", calls)):
            for ident in ids:
                found = self.spend_of(tenant, scope, kind, ident) if self.spend_of is not None else None
                if found is None:
                    unreceipted.append(f"{kind}:{ident}")
                else:
                    seconds += found
                    receipted.append(f"{kind}:{ident}")
        source = {"machine_s": "receipted" if receipted else "none", "credits": "none"}
        if not receipted and reported and "machine_s" in reported:
            seconds, source["machine_s"] = reported["machine_s"], "reported"
        credits = (reported or {}).get("credits", 0.0)
        if reported and "credits" in reported:
            source["credits"] = "reported"
        return {"machine_s": round(seconds, 3), "credits": credits, "source": source, "receipted": receipted,
                "unreceipted": unreceipted}

    @staticmethod
    def _breaker(doc: Mapping[str, Any], entry: Mapping[str, Any], group: Mapping[str, Any] | None,
                 member: Mapping[str, Any] | None) -> dict[str, Any] | None:
        """The first budget this entry takes over: member, group, then the target's."""
        def total(match: Callable[[Mapping[str, Any]], bool]) -> dict[str, float]:
            rows = [e for e in doc["entries"] if match(e)] + [entry]
            return {k: round(sum(float(e["spend"].get(k) or 0.0) for e in rows), 3) for k in ("machine_s", "credits")}
        scopes = []
        if member is not None:
            scopes.append(("member", f"{group['name']}.{member['name']}", member.get("budget") or None,
                           lambda e: e.get("group") == entry["group"] and e.get("member") == member["name"]))
        if group is not None:
            budget = doc["config"]["budgets"].get(group["name"], group.get("budget") or None)
            scopes.append(("group", group["name"], budget, lambda e: e.get("group") == entry["group"]))
        scopes.append(("target", doc["world"], doc["config"]["budget"], lambda e: True))
        for kind, name, budget, match in scopes:
            spent = total(match)
            measure = _over(spent, budget)
            if measure is not None:
                return {"scope": kind, "name": name, "measure": measure, "spent": spent[measure],
                        "budget": budget[measure], "entry": entry["id"]}
        return None

    async def config(self, tenant: str, scope: Any, target: str, body: Any) -> dict[str, Any]:
        keys = {"scope", "if_rev", "checks", "batch_max", "freeze", "unfreeze", "frozen", "budget", "budgets", "actor"}
        if not isinstance(body, dict) or not set(body) <= keys:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, if_rev?, checks?, batch_max?, freeze?, unfreeze?, "
                                "frozen?, budget?, budgets?, actor?}")
        scope, actor = scope_of(scope), actor_of(body.get("actor"))
        checks = body.get("checks")
        if checks is not None:
            env = checks.get("env") if isinstance(checks, dict) else None
            if (not isinstance(checks, dict) or not set(checks) <= {"timelines", "env"}
                    or not isinstance(checks.get("timelines", []), list) or len(checks.get("timelines", [])) > TIMELINES_MAX
                    or not all(isinstance(p, str) and valid_path(p) for p in checks.get("timelines", []))
                    or (env is not None and (not isinstance(env, dict) or set(env) != {"path", "reports"}
                                             or not isinstance(env["path"], str) or not valid_path(env["path"])
                                             or not isinstance(env["reports"], dict)
                                             or not all(isinstance(p, str) and valid_path(p)
                                                        for p in env["reports"].values())))):
                raise RenderRefusal("BAD_REQUEST", f"checks is {{timelines?: [at most {TIMELINES_MAX} paths of "
                                    "studio.timeline.v1], env?: {path of render.env.v1, reports: {verifier id: path}} "
                                    "or null}")
        batch = body.get("batch_max")
        if batch is not None and (not version_number(batch) or not 1 <= batch <= BATCH_MAX):
            raise RenderRefusal("BAD_REQUEST", f"batch_max is 1 to {BATCH_MAX}")
        freeze, unfreeze = body.get("freeze") or [], body.get("unfreeze") or []
        if (not isinstance(freeze, list) or len(freeze) > FREEZE_MAX
                or not all(isinstance(f, dict) and set(f) <= {"glob", "reason"} and isinstance(f.get("glob"), str)
                           and 0 < len(f["glob"]) <= 255 and isinstance(f.get("reason", ""), str) for f in freeze)
                or not isinstance(unfreeze, list) or not all(isinstance(g, str) for g in unfreeze)):
            raise RenderRefusal("BAD_REQUEST", "freeze lists {glob, reason?}; unfreeze lists globs")
        if "frozen" in body and not isinstance(body["frozen"], bool):
            raise RenderRefusal("BAD_REQUEST", "frozen is true or false")
        budget = _budget(body.get("budget"), "budget") if "budget" in body else None
        budgets = body.get("budgets") or {}
        if not isinstance(budgets, dict) or not all(isinstance(k, str) and TAG_RE.fullmatch(k) for k in budgets):
            raise RenderRefusal("BAD_REQUEST", "budgets is {group name: {machine_s?, credits?} or null}")
        budgets = {k: _budget(v, f"budgets.{k}") for k, v in budgets.items()}

        def edit(doc: dict[str, Any]) -> None:
            cfg = doc["config"]
            if checks is not None:
                cfg["checks"] = {"timelines": list(dict.fromkeys(checks.get("timelines", []))),
                                 "env": checks.get("env")}
            if batch is not None:
                cfg["batch_max"] = batch
            now = iso(self.clock())
            kept = [f for f in cfg["freeze"] if f["glob"] not in set(unfreeze)]
            known = {f["glob"] for f in kept}
            kept += [{"glob": f["glob"], "reason": f.get("reason") or "", "at": now, "by": actor}
                     for f in freeze if f["glob"] not in known]
            cfg["freeze"] = kept
            if "frozen" in body:
                cfg["frozen"] = body["frozen"]
            if "budget" in body:
                cfg["budget"] = budget
            for k, v in budgets.items():
                if v is None:
                    cfg["budgets"].pop(k, None)
                else:
                    cfg["budgets"][k] = v

        def work() -> dict[str, Any]:
            self.worlds.record(tenant, scope, target, None)
            doc, _ = self._next(tenant, scope, target, edit, actor=actor, if_rev=body.get("if_rev"))
            return self._view(doc)
        return await self.worlds.blocking(work)

    # -- run: trains, bisect and landing, a bounded number of steps a call -----------------------------------------

    def _lease(self, tenant: str, scope: str, target: str, holder: str, actor: str | None, *, take: bool) -> None:
        now = self.clock()

        def edit(doc: dict[str, Any]) -> None:
            held = doc.get("lease")
            if take:
                if held and held["holder"] != holder and held["until"] > now:
                    raise RenderRefusal("QUEUE_BUSY", f"another run holds the queue of {target}", 409,
                                        details={"retry_after_s": int(held["until"] - now) + 1})
                doc["lease"] = {"holder": holder, "until": now + LEASE_S}
            elif held and held["holder"] == holder:
                doc["lease"] = None
        self._next(tenant, scope, target, edit, actor=actor)

    def _pick(self, tenant: str, scope: str, actor: str | None, target: str, memo: dict) -> tuple[dict, list]:
        """Settle what tier 0 refuses alone and open a train of the rest, or nothing when none is queued."""
        head = self.worlds.record(tenant, scope, target, None)
        base = (target, head["version"])
        base_files = {f["path"]: f for f in head["files"]}
        doc0 = self._load(tenant, scope, target)
        verdicts, chosen = {}, []
        for e in doc0["entries"]:
            if e["state"] != "queued" or len(chosen) >= doc0["config"]["batch_max"]:
                continue
            change = self._change_of(tenant, scope, base, e, memo)
            verdict = self._tier0_entry(tenant, scope, doc0, base_files, e, change)
            if verdict is None:
                chosen.append(e["id"])
            else:
                verdicts[e["id"]] = verdict

        def edit(doc: dict[str, Any]) -> list:
            for e in doc["entries"]:
                if e["id"] in verdicts and e["state"] == "queued":
                    e.update(verdicts[e["id"]])
            live = [i for i in chosen if self._entry(doc, i)["state"] == "queued"]
            if live and doc["work"] is None:
                doc["trains_seq"] += 1
                n = doc["trains_seq"]
                doc["trains"].append({"n": n, "base": {"world": target, "version": head["version"]}, "entries": live,
                                      "state": "testing", "at": iso(self.clock())})
                self._settle(doc, live, "testing", train=n)
                doc["work"] = {"train": n, "base": {"world": target, "version": head["version"]}, "entries": live,
                               "phase": "full", "lo": 0, "hi": len(live), "red": None, "culprit": None}
            return [{"entry": i, **v} for i, v in verdicts.items()]
        doc, settled = self._next(tenant, scope, target, edit, actor=actor)
        return doc, settled

    def _train(self, doc: dict[str, Any], n: int) -> dict[str, Any]:
        return next(t for t in doc["trains"] if t["n"] == n)

    async def run(self, tenant: str, scope: Any, target: str, body: Any) -> dict[str, Any]:
        if body is None:
            body = {}
        if not isinstance(body, dict) or not set(body) <= {"scope", "max_steps", "actor"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, max_steps?, actor?}")
        scope, actor = scope_of(scope), actor_of(body.get("actor"))
        steps_max = body.get("max_steps", STEPS_DEFAULT)
        if not version_number(steps_max) or not 1 <= steps_max <= STEPS_MAX:
            raise RenderRefusal("BAD_REQUEST", f"max_steps is 1 to {STEPS_MAX}")
        holder = secrets.token_hex(8)
        await self.worlds.blocking(lambda: (self.worlds.record(tenant, scope, target, None),
                                            self._lease(tenant, scope, target, holder, actor, take=True)))
        events: list[dict[str, Any]] = []
        landed: list[dict[str, Any]] = []
        memo: dict[str, Any] = {}
        steps = 0
        try:
            while steps < steps_max:
                doc = await self.worlds.blocking(lambda: self._load(tenant, scope, target))
                if doc["work"] is None:
                    doc, settled = await self.worlds.blocking(lambda: self._pick(tenant, scope, actor, target, memo))
                    events += [{"event": e["state"], **e} for e in settled]
                    if doc["work"] is None:
                        break
                steps += 1
                await self._step(tenant, scope, target, doc, actor, memo, events, landed)
        finally:
            await self.worlds.blocking(lambda: self._lease(tenant, scope, target, holder, actor, take=False))
        doc = await self.worlds.blocking(lambda: self._load(tenant, scope, target))
        more = doc["work"] is not None or any(e["state"] == "queued" for e in doc["entries"])
        return {"kind": RUN_KIND, "queue": target, "rev": doc["rev"], "steps": steps, "more": more, "work": doc["work"],
                "events": events, "landed": [{k: v for k, v in x.items() if k != "record"} for x in landed],
                "head": landed[-1]["record"] if landed else None}

    async def _step(self, tenant: str, scope: str, target: str, doc: dict[str, Any], actor: str | None,
                    memo: dict, events: list, landed: list) -> None:
        """One judged prefix of the open train, and what follows from it."""
        work = doc["work"]
        ids = work["entries"]
        if work["phase"] == "full":
            judged = await self.worlds.blocking(lambda: self._judge(tenant, scope, doc, work, ids, memo))
            if judged["verdict"] == "conflict":
                await self._conclude(tenant, scope, target, actor, work, refuse={judged["conflict"]: {
                    "state": "refused", "reason": _refusal(
                        "MERGE_CONFLICTED", f"{len(judged['records'])} conflict(s) with the entries before it or the "
                        "target: settle them in a merge session (world_merge) and submit the merge branch",
                        conflicts=judged["records"][:20])}}, keep=[i for i in ids if i != judged["conflict"]],
                    events=events)
            elif judged["verdict"] == "green":
                await self._finish(tenant, scope, target, doc, actor, work, ids, judged, [], None, memo, events, landed)
            elif len(ids) == 1:
                await self._blame(tenant, scope, target, doc, actor, work, 1, judged, memo, events, landed)
            else:
                def edit(d: dict[str, Any]) -> None:
                    d["work"].update(phase="bisect", lo=0, hi=len(ids), red=self._red(judged))
                await self.worlds.blocking(lambda: self._next(tenant, scope, target, edit, actor=actor))
            return
        if work["phase"] == "bisect":
            mid = (work["lo"] + work["hi"]) // 2
            judged = await self.worlds.blocking(lambda: self._judge(tenant, scope, doc, work, ids[:mid], memo))
            lo, hi, red = (mid, work["hi"], work["red"]) if judged["verdict"] == "green" else (
                work["lo"], mid, self._red(judged))
            if hi - lo == 1:
                await self._blame(tenant, scope, target, doc, actor, {**work, "red": red}, hi, None, memo, events,
                                  landed)
                return

            def edit(d: dict[str, Any]) -> None:
                d["work"].update(lo=lo, hi=hi, red=red)
            await self.worlds.blocking(lambda: self._next(tenant, scope, target, edit, actor=actor))

    @staticmethod
    def _red(judged: Mapping[str, Any]) -> dict[str, Any]:
        return {"checks": judged["checks"], "failures": judged["failures"][:20], "blockers": judged["blockers"]}

    async def _blame(self, tenant: str, scope: str, target: str, doc: dict[str, Any], actor: str | None,
                     work: Mapping[str, Any], hi: int, judged: Mapping[str, Any] | None, memo: dict, events: list,
                     landed: list) -> None:
        """Entry ``hi`` (1-based) is the culprit: checked alone, settled, and the prefix before it landed."""
        ids = work["entries"]
        culprit = ids[hi - 1]
        red = self._red(judged) if judged is not None else work["red"]
        alone = await self.worlds.blocking(lambda: self._judge(tenant, scope, doc, work, [culprit], memo))
        before = ids[:hi - 1]
        e = self._entry(doc, culprit)
        base_files, _ = await self.worlds.blocking(lambda: self._files(tenant, scope, target, work["base"]["version"]))
        change = await self.worlds.blocking(lambda: self._change_of(tenant, scope, (target, work["base"]["version"]),
                                                                    e, memo))
        owners, _ = await self.worlds.blocking(lambda: self._control(tenant, scope, base_files))
        detail = {"red": red, "alone": alone["verdict"], **({"after": before} if alone["verdict"] == "green" else {})}
        if red["blockers"]:
            verdict = {"state": "escalated", "owner": _owner(change["paths"], owners), "reason": _refusal(
                "QUEUE_BLOCKER_REGRESSED", f"it worsens blocker lane(s) {', '.join(red['blockers'])[:300]}: it "
                "never lands; its owner decides", **detail)}
        else:
            code = "QUEUE_INTERACTION" if alone["verdict"] == "green" else "QUEUE_CHECK_FAILED"
            verdict = {"state": "refused", "reason": _refusal(
                code, "its checks fail" + (" after the entries before it" if code == "QUEUE_INTERACTION" else ""),
                **detail)}
        prefix = None
        if before:
            prefix = await self.worlds.blocking(lambda: self._judge(tenant, scope, doc, work, before, memo))
        if prefix is not None and prefix["verdict"] == "green":
            await self._finish(tenant, scope, target, doc, actor, work, before, prefix, ids[hi:],
                               {culprit: verdict}, memo, events, landed)
        else:
            await self._conclude(tenant, scope, target, actor, work, refuse={culprit: verdict},
                                 keep=[*before, *ids[hi:]], events=events)

    async def _finish(self, tenant: str, scope: str, target: str, doc: dict[str, Any], actor: str | None,
                      work: Mapping[str, Any], ids: Sequence[str], judged: Mapping[str, Any], requeue: Sequence[str],
                      refuse: Mapping[str, Any] | None, memo: dict, events: list, landed: list) -> None:
        got = await self._land(tenant, scope, doc, work, ids, judged, actor)
        if got is None:   # the head moved: every entry of the train goes back in line, the refused one stays so
            await self._conclude(tenant, scope, target, actor, work, refuse=refuse or {},
                                 keep=[i for i in work["entries"] if i not in (refuse or {})], events=events,
                                 moved=True)
            return
        base = (target, work["base"]["version"])
        changes = {}
        for i in ids:
            e = self._entry(doc, i)
            changes[i] = (await self.worlds.blocking(lambda: self._change_of(tenant, scope, base, e, memo)))["after"]

        def edit(d: dict[str, Any]) -> None:
            self._record_landing(d, ids, got, changes)
            for i, verdict in (refuse or {}).items():
                self._settle(d, [i], verdict["state"], **{k: v for k, v in verdict.items() if k != "state"})
            self._settle(d, requeue, "queued", train=None)
            train = self._train(d, work["train"])
            train.update(state="landed", version=got["version"], tag=got["tag"], landed=list(ids),
                         checks=judged["checks"], replayed=judged.get("replayed") or [])
            d["work"] = None
        await self.worlds.blocking(lambda: self._next(tenant, scope, target, edit, actor=actor))
        landed.append({"train": work["train"], **got, "entries": list(ids)})
        events.append({"event": "landed", "train": work["train"], "version": got["version"], "entries": list(ids)})
        events += [{"event": v["state"], "entry": i, "reason": v["reason"]} for i, v in (refuse or {}).items()]

    async def _conclude(self, tenant: str, scope: str, target: str, actor: str | None, work: Mapping[str, Any], *,
                        refuse: Mapping[str, Any], keep: Sequence[str], events: list, moved: bool = False) -> None:
        """Settle the refused entries and close the train with nothing landed: the kept entries queue again."""
        def edit(d: dict[str, Any]) -> None:
            for i, verdict in refuse.items():
                self._settle(d, [i], verdict["state"], **{k: v for k, v in verdict.items() if k != "state"})
            self._settle(d, keep, "queued", train=None)
            self._train(d, work["train"])["state"] = "moved" if moved else "red"
            d["work"] = None
        await self.worlds.blocking(lambda: self._next(tenant, scope, target, edit, actor=actor))
        events += [{"event": v["state"], "entry": i, "reason": v["reason"]} for i, v in refuse.items()]
        if moved:
            events.append({"event": "moved", "train": work["train"]})

    # -- revert --------------------------------------------------------------------------------------------------

    async def revert(self, tenant: str, scope: Any, target: str, body: Any) -> dict[str, Any]:
        if not isinstance(body, dict) or not set(body) <= {"scope", "entry", "bisect", "reason", "max_steps", "actor"}:
            raise RenderRefusal("BAD_REQUEST", "the body is {scope?, entry | bisect: {good, bad, check?}, reason?, "
                                "max_steps?, actor?}")
        scope, actor = scope_of(scope), actor_of(body.get("actor"))
        reason = body.get("reason") or ""
        if not isinstance(reason, str) or len(reason) > 500:
            raise RenderRefusal("BAD_REQUEST", "reason is text of at most 500 characters")
        steps_max = body.get("max_steps", STEPS_DEFAULT)
        if not version_number(steps_max) or not 1 <= steps_max <= STEPS_MAX:
            raise RenderRefusal("BAD_REQUEST", f"max_steps is 1 to {STEPS_MAX}")
        if ("entry" in body) == ("bisect" in body):
            if "entry" in body or (await self.get(tenant, scope, target))["revert_work"] is None:
                raise RenderRefusal("BAD_REQUEST", "name entry, or bisect: {good, bad, check?}")
        return {"kind": REVERT_KIND, **await self._revert(tenant, scope, target, body, reason, actor, steps_max)}

    async def _revert(self, tenant: str, scope: str, target: str, body: Mapping[str, Any], reason: str,
                      actor: str | None, steps_max: int) -> dict[str, Any]:
        memo: dict[str, Any] = {}
        if "entry" in body:
            return await self._revert_entry(tenant, scope, target, body["entry"], reason, actor, memo)
        bisect = body.get("bisect")
        if bisect is not None:
            if (not isinstance(bisect, dict) or not set(bisect) <= {"good", "bad", "check"}
                    or not version_number(bisect.get("good")) or not version_number(bisect.get("bad"))
                    or bisect["good"] >= bisect["bad"] or bisect.get("check", "all") not in ("all", "tier1", "rebuild")):
                raise RenderRefusal("BAD_REQUEST", "bisect is {good, bad: target versions, good below bad, check?: "
                                    "all, tier1 or rebuild}")
            await self.worlds.blocking(lambda: self._open_bisect(tenant, scope, target, bisect, reason, actor))
        steps = 0
        while steps < steps_max:
            steps += 1
            found = await self.worlds.blocking(lambda: self._bisect_step(tenant, scope, target, actor, memo))
            if found is None:
                continue
            if found.get("culprit") is None:
                return {"queue": target, "steps": steps, "more": False, "culprit": None, **found}
            answer = await self._revert_entry(tenant, scope, target, found["culprit"], found["reason"], actor, memo)
            return {**answer, "steps": steps, "more": False, "culprit": found["culprit"]}
        doc = await self.worlds.blocking(lambda: self._load(tenant, scope, target))
        return {"queue": target, "steps": steps, "more": doc["revert_work"] is not None,
                "revert_work": doc["revert_work"], "culprit": None}

    def _open_bisect(self, tenant: str, scope: str, target: str, bisect: Mapping[str, Any], reason: str,
                     actor: str | None) -> None:
        def edit(doc: dict[str, Any]) -> None:
            trains = [t["n"] for t in doc["trains"] if t["state"] == "landed"
                      and bisect["good"] < t["version"] <= bisect["bad"]]
            if not trains:
                raise RenderRefusal("QUEUE_BISECT_EMPTY", f"no train of this queue landed after version "
                                    f"{bisect['good']} up to {bisect['bad']}", 409)
            doc["revert_work"] = {"good": bisect["good"], "bad": bisect["bad"], "check": bisect.get("check", "all"),
                                  "reason": reason, "trains": trains, "phase": "verify", "lo": 0, "hi": len(trains),
                                  "train": None, "entries": None}
        self._next(tenant, scope, target, edit, actor=actor)

    def _bisect_step(self, tenant: str, scope: str, target: str, actor: str | None,
                     memo: dict) -> dict[str, Any] | None:
        """One check of the revert bisect; ``{culprit, reason}`` when found, ``{culprit: None, verdict}`` when the bad
        version is green after all, None to go on."""
        doc = self._load(tenant, scope, target)
        rw = doc["revert_work"]
        good, _ = self._files(tenant, scope, target, rw["good"])
        version_of = {t["n"]: t["version"] for t in doc["trains"]}

        def red_at(version: int) -> bool:
            files, _ = self._files(tenant, scope, target, version)
            return not self._checks(tenant, scope, doc, files, good, rw["check"])["green"]

        if rw["phase"] == "verify":
            last = version_of[rw["trains"][-1]]
            if not red_at(last):
                self._next(tenant, scope, target, lambda d: d.update(revert_work=None), actor=actor)
                return {"culprit": None, "verdict": f"version {last}, the last train landed by version {rw['bad']}, "
                        f"passes {rw['check']} against {rw['good']}: the red came from a version this queue did not "
                        "land"}
            update = {"phase": "trains"}
        elif rw["phase"] == "trains":
            if rw["hi"] - rw["lo"] == 1 or rw["hi"] == 1:
                n = rw["trains"][rw["hi"] - 1]
                entries = self._train(doc, n)["landed"]
                update = {"phase": "entries", "train": n, "entries": entries, "lo": 0, "hi": len(entries)}
            else:
                mid = (rw["lo"] + rw["hi"]) // 2
                red = red_at(version_of[rw["trains"][mid - 1]])
                update = {"lo": rw["lo"], "hi": mid} if red else {"lo": mid, "hi": rw["hi"]}
        else:
            entries = rw["entries"]
            if rw["hi"] - rw["lo"] == 1 or len(entries) == 1:
                culprit = entries[rw["hi"] - 1]
                self._next(tenant, scope, target, lambda d: d.update(revert_work=None), actor=actor)
                return {"culprit": culprit, "reason": rw["reason"] or f"bisected: {rw['check']} red at version "
                        f"{rw['bad']}"}
            mid = (rw["lo"] + rw["hi"]) // 2
            train = self._train(doc, rw["train"])
            merged = self._merge(tenant, scope, doc, (target, train["base"]["version"]),
                                 self._files(tenant, scope, target, train["base"]["version"])[0],
                                 [self._entry(doc, i) for i in entries[:mid]], memo)
            red = "conflict" in merged or not self._checks(tenant, scope, doc, merged["files"], good,
                                                           rw["check"])["green"]
            update = {"lo": rw["lo"], "hi": mid} if red else {"lo": mid, "hi": rw["hi"]}

        def edit(d: dict[str, Any]) -> None:
            if d["revert_work"] is not None:
                d["revert_work"].update(update)
        self._next(tenant, scope, target, edit, actor=actor)
        return None

    async def _revert_entry(self, tenant: str, scope: str, target: str, entry_id: Any, reason: str,
                            actor: str | None, memo: dict) -> dict[str, Any]:
        if not isinstance(entry_id, str):
            raise RenderRefusal("BAD_REQUEST", "entry is a queue entry id")

        def plan() -> dict[str, Any]:
            doc = self._load(tenant, scope, target)
            e = self._entry(doc, entry_id)
            if e["state"] != "landed":
                raise RenderRefusal("QUEUE_NOT_LANDED", f"entry {entry_id} is {e['state']}, not landed", 409)
            train = self._train(doc, e["train"])
            change = self._change_of(tenant, scope, (target, train["base"]["version"]), e, memo)
            head = self.worlds.record(tenant, scope, target, None)
            files = {f["path"]: f for f in head["files"]}
            owners, _ = self._control(tenant, scope, files)
            moved = [p for p in change["paths"] if _sha(files, p) != _sha(change["after"], p)]
            if moved:
                raise RenderRefusal("QUEUE_REVERT_CONFLICT", f"{len(moved)} path(s) changed since entry {entry_id} "
                                    f"landed: {', '.join(moved)[:300]}; its owner settles it", 409,
                                    details={"paths": moved[:50], "owner": _owner(moved, owners),
                                             "escalated": True})
            for p in change["paths"]:
                if p in change["before"]:
                    files[p] = change["before"][p]
                else:
                    files.pop(p, None)
            record = self.worlds.compose(tenant, scope, target, list(files.values()), if_head=head["version"],
                                         by={"queue": {"revert": entry_id, "reason": reason[:200]}},
                                         images=self.images, actor=actor)
            now = self.clock()

            def edit(doc: dict[str, Any]) -> list:
                self._settle(doc, [entry_id], "reverted", reverted={"version": record["version"],
                                                                    "reason": reason[:200]})
                doc["reverts"] += [{"path": p, "entry": entry_id, "t": now, "version": record["version"]}
                                   for p in change["paths"]]
                thrash = []
                for p in change["paths"]:
                    recent = [r for r in doc["reverts"] if r["path"] == p and now - r["t"] < THRASH_WINDOW_S]
                    if len(recent) >= THRASH_REVERTS and not any(f["glob"] == p for f in doc["config"]["freeze"]):
                        doc["config"]["freeze"].append({"glob": p, "reason": "QUEUE_THRASH", "at": iso(now),
                                                        "by": actor})
                        thrash.append(p)
                return thrash
            doc, thrash = self._next(tenant, scope, target, edit, actor=actor)
            return {"queue": target, "rev": doc["rev"], "entry": entry_id, "version": record["version"],
                    "head": record, "paths": change["paths"],
                    "frozen": [{"path": p, "code": "QUEUE_THRASH", "owner": _owner([p], owners), "escalated": True}
                               for p in thrash]}
        answer = await self.worlds.blocking(plan)
        self.worlds.wake(tenant, scope, target)
        return answer
