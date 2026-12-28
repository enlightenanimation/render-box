"""Compact serialization and deterministic token-budgeting helpers for Render Box.

Stdlib-only and cloud-free. Compacts JSON payloads, deduplicates overlapping
fields in guide search responses, trims verbose operation and tool catalogs,
and tracks before/after byte and token savings without dropping required
contract keys or altering top-k ranking order.

Public API:

- ``compact_dumps(doc) -> str``
- ``estimate_tokens(obj) -> int``
- ``truncate_to_tokens(text, max_tokens) -> str``
- ``truncate_chars(text, max_chars) -> str``
- ``compact_docs_answer(answer, *, budget_tokens=None, mode="compact", ...) -> dict``
- ``compact_ops_listing(doc, *, op_names=None, include_guidance=True, ...) -> dict``
- ``compact_job_status(record, *, include_logs=False, include_metrics=True) -> dict``
- ``compact_tool_list(tools, *, mode="compact") -> list[dict]``
- ``TokenMetrics``
"""
from __future__ import annotations

import copy
import json
import re
import threading
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

#: Matches CJK Unified Ideographs (aligned with the knowledge index estimator).
_HAN_RE = re.compile(r"[\u3400-\u9fff]")
_WS_RE = re.compile(r"\s+")
_FIRST_SENTENCE_RE = re.compile(r"^(.+?[.!?])(?:\s|$)")
_BOILERPLATE_GUIDANCE_RE = re.compile(
    r"\s*(?:State:\s[^.]+\.(?:\s+(?:Rebuild|Keep|Never|Results)[^.]+\.)*"
    r"|First published:[^.]+\."
    r"|Judge the result with[^.]+\.)",
    re.IGNORECASE,
)

#: Modes accepted by compaction helpers.
MODES = ("compact", "minimal", "full")

#: Top-level contract keys preserved even under tight token budgets.
REQUIRED_DOC_KEYS = frozenset({
    "schema",
    "skill_receipt",
    "style_receipt",
    "path",
    "title",
    "error",
    "next",
    "wish",
    "no_route",
    "start",
    "tokens",
})

#: Redundant default values stripped from op catalog rows.
_OP_DEFAULT_DROPS = {
    "needs_code": False,
    "user_sized": False,
    "cacheable": False,
    "warm": False,
    "model_output": "none",
    "seats": 1,
}

#: Mode defaults for guide search compaction.
_DOC_MODE_LIMITS: dict[str, dict[str, int]] = {
    "compact": {
        "max_matches": 8,
        "max_guides_with_matches": 4,
        "max_guides_only": 25,
        "max_facts": 3,
        "max_skills": 5,
        "max_routes": 3,
        "desc_chars": 160,
        "choice_chars": 140,
        "fact_chars": 220,
        "preview_chars": 120,
        "limit_chars": 120,
        "max_limits": 2,
        "max_matched": 6,
    },
    "minimal": {
        "max_matches": 5,
        "max_guides_with_matches": 0,
        "max_guides_only": 10,
        "max_facts": 1,
        "max_skills": 3,
        "max_routes": 2,
        "desc_chars": 80,
        "choice_chars": 90,
        "fact_chars": 140,
        "preview_chars": 80,
        "limit_chars": 80,
        "max_limits": 1,
        "max_matched": 4,
    },
}


def compact_dumps(doc: Any) -> str:
    """Serialize ``doc`` as compact UTF-8 JSON with no wasted whitespace."""
    return json.dumps(doc, default=str, separators=(",", ":"), ensure_ascii=False)


def _baseline_dumps(doc: Any) -> str:
    """Serialize ``doc`` using Python's historical default JSON formatting."""
    return json.dumps(doc, default=str)


def estimate_tokens(obj: Any) -> int:
    """Deterministically estimate tokens (~1/char for CJK, ~1/4 chars otherwise)."""
    text = obj if isinstance(obj, str) else compact_dumps(obj)
    if not text:
        return 0
    han = len(_HAN_RE.findall(text))
    return han + (len(text) - han + 3) // 4


def truncate_chars(text: str, max_chars: int) -> str:
    """Collapse internal whitespace and truncate ``text`` at a word boundary."""
    clean = _WS_RE.sub(" ", text).strip()
    if max_chars <= 0:
        return ""
    if len(clean) <= max_chars:
        return clean
    if max_chars == 1:
        return "…"
    cut = clean[: max_chars - 1]
    space = cut.rfind(" ")
    if space >= max_chars // 2:
        cut = cut[:space]
    return cut.rstrip(" ,;:-") + "…"


def truncate_to_tokens(text: str, max_tokens: int) -> str:
    """Truncate ``text`` deterministically so ``estimate_tokens(out) <= max_tokens``."""
    clean = _WS_RE.sub(" ", text).strip()
    if max_tokens <= 0:
        return ""
    if estimate_tokens(clean) <= max_tokens:
        return clean
    lo, hi = 0, len(clean)
    best = ""
    while lo <= hi:
        mid = (lo + hi) // 2
        if mid == 0:
            candidate = ""
        else:
            candidate = clean[:mid].rstrip() + ("…" if mid < len(clean) else "")
        if estimate_tokens(candidate) <= max_tokens:
            best = candidate
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def _is_empty(value: Any) -> bool:
    """Return True for null or empty containers, preserving ``False`` and ``0``."""
    return value is None or value == "" or value == [] or value == {}


def _strip_empty(mapping: Mapping[str, Any], *, keep: frozenset[str] = frozenset()) -> dict[str, Any]:
    return {k: v for k, v in mapping.items() if k in keep or not _is_empty(v)}


def _validate_mode(mode: str) -> str:
    if mode not in MODES:
        raise ValueError(f"mode must be one of {', '.join(MODES)}, not {mode!r}")
    return mode


def _pct(saved: int, raw: int) -> float:
    if raw <= 0:
        return 0.0
    return round((saved / raw) * 100.0, 2)


@dataclass
class TokenMetrics:
    """Thread-safe tracker for raw vs. compacted byte and token counts."""

    calls: int = 0
    raw_bytes: int = 0
    compact_bytes: int = 0
    raw_tokens: int = 0
    compact_tokens: int = 0
    by_surface: dict[str, dict[str, int]] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

    def record(self, raw_obj: Any, compact_obj: Any, *, surface: str = "default") -> dict[str, Any]:
        """Measure one raw/compacted pair and accumulate totals under ``surface``."""
        raw_text = (
            raw_obj.decode("utf-8", errors="replace")
            if isinstance(raw_obj, (bytes, bytearray))
            else (raw_obj if isinstance(raw_obj, str) else _baseline_dumps(raw_obj))
        )
        comp_text = (
            compact_obj.decode("utf-8", errors="replace")
            if isinstance(compact_obj, (bytes, bytearray))
            else (compact_obj if isinstance(compact_obj, str) else compact_dumps(compact_obj))
        )
        rb = len(raw_text.encode("utf-8"))
        cb = len(comp_text.encode("utf-8"))
        rt = estimate_tokens(raw_text)
        ct = estimate_tokens(comp_text)
        with self._lock:
            self.calls += 1
            self.raw_bytes += rb
            self.compact_bytes += cb
            self.raw_tokens += rt
            self.compact_tokens += ct
            bucket = self.by_surface.setdefault(
                surface, {"calls": 0, "raw_bytes": 0, "compact_bytes": 0, "raw_tokens": 0, "compact_tokens": 0}
            )
            bucket["calls"] += 1
            bucket["raw_bytes"] += rb
            bucket["compact_bytes"] += cb
            bucket["raw_tokens"] += rt
            bucket["compact_tokens"] += ct
        return {
            "raw_bytes": rb,
            "compact_bytes": cb,
            "saved_bytes": rb - cb,
            "byte_reduction_pct": _pct(rb - cb, rb),
            "raw_tokens": rt,
            "compact_tokens": ct,
            "saved_tokens": rt - ct,
            "token_reduction_pct": _pct(rt - ct, rt),
        }

    def summary(self) -> dict[str, Any]:
        """Return aggregate and per-surface byte/token reduction metrics."""
        with self._lock:
            surfaces = {
                name: {
                    **vals,
                    "byte_reduction_pct": _pct(vals["raw_bytes"] - vals["compact_bytes"], vals["raw_bytes"]),
                    "token_reduction_pct": _pct(vals["raw_tokens"] - vals["compact_tokens"], vals["raw_tokens"]),
                }
                for name, vals in self.by_surface.items()
            }
            return {
                "calls": self.calls,
                "raw_bytes": self.raw_bytes,
                "compact_bytes": self.compact_bytes,
                "saved_bytes": self.raw_bytes - self.compact_bytes,
                "byte_reduction_pct": _pct(self.raw_bytes - self.compact_bytes, self.raw_bytes),
                "raw_tokens": self.raw_tokens,
                "compact_tokens": self.compact_tokens,
                "saved_tokens": self.raw_tokens - self.compact_tokens,
                "token_reduction_pct": _pct(self.raw_tokens - self.compact_tokens, self.raw_tokens),
                "by_surface": surfaces,
            }

    def reset(self) -> None:
        with self._lock:
            self.calls = 0
            self.raw_bytes = 0
            self.compact_bytes = 0
            self.raw_tokens = 0
            self.compact_tokens = 0
            self.by_surface.clear()


def _compact_entry(entry: Mapping[str, Any], *, desc_chars: int, choice_chars: int,
                   max_matched: int, include_desc: bool = True) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if "path" in entry and entry["path"] is not None:
        out["path"] = entry["path"]
    if "title" in entry and entry["title"] is not None:
        out["title"] = entry["title"]
    kind = entry.get("kind")
    entry_type = entry.get("type")
    if kind:
        out["kind"] = kind
    if entry_type and entry_type != kind:
        out["type"] = entry_type
    node = entry.get("node")
    if node and node != f"{entry_type or kind}:{entry.get('title', '')}":
        out["node"] = node
    if include_desc and isinstance(entry.get("description"), str) and entry["description"]:
        desc = truncate_chars(entry["description"], desc_chars)
        if desc and desc != entry.get("title"):
            out["description"] = desc
    if isinstance(entry.get("choice"), str) and entry["choice"]:
        out["choice"] = truncate_chars(entry["choice"], choice_chars)
    if isinstance(entry.get("why"), str) and entry["why"]:
        out["why"] = truncate_chars(entry["why"], desc_chars)
    matched = entry.get("matched")
    if isinstance(matched, Sequence) and not isinstance(matched, (str, bytes)) and matched:
        deduped = list(dict.fromkeys(str(m) for m in matched if m))[:max_matched]
        if deduped:
            out["matched"] = deduped
    via = entry.get("via")
    if isinstance(via, Sequence) and not isinstance(via, (str, bytes)) and via:
        out["via"] = list(dict.fromkeys(via))
    if "next" in entry and not _is_empty(entry["next"]):
        out["next"] = entry["next"]
    for key in ("skill_receipt", "style_receipt", "error"):
        if key in entry and not _is_empty(entry[key]):
            out[key] = entry[key]
    return out


def _compact_fact(fact: Mapping[str, Any], *, fact_chars: int) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("id", "kind", "page", "entry"):
        if fact.get(key):
            out[key] = fact[key]
    if isinstance(fact.get("fact"), str) and fact["fact"]:
        out["fact"] = truncate_chars(fact["fact"], fact_chars)
    src = fact.get("source")
    if isinstance(src, Mapping):
        if src.get("url"):
            out["source"] = {"url": src["url"]}
        elif src.get("by") and src.get("passage") not in ("our own check on this entry", ""):
            out["source"] = _strip_empty({"by": src.get("by"), "title": src.get("title")})
    return out


def _compact_route_time(time_doc: Any) -> dict[str, Any] | None:
    if not isinstance(time_doc, Mapping):
        return None
    out: dict[str, Any] = {}
    for key in ("start_s", "run_s_per"):
        if not _is_empty(time_doc.get(key)):
            out[key] = time_doc[key]
    seen = time_doc.get("seen")
    if isinstance(seen, Mapping):
        compact_seen = {k: seen[k] for k in ("p50_s", "p90_s") if seen.get(k) is not None}
        if compact_seen:
            out["seen"] = compact_seen
    return out or None


def _compact_routes(routes: Mapping[str, Any], cfg: Mapping[str, int]) -> dict[str, Any] | None:
    items = routes.get("items")
    if not isinstance(items, Sequence) or isinstance(items, (str, bytes)) or not items:
        return None
    compact_items: list[dict[str, Any]] = []
    for item in list(items)[: cfg["max_routes"]]:
        if not isinstance(item, Mapping):
            continue
        row: dict[str, Any] = {}
        for key in ("id", "system", "method", "fit", "steps", "skill", "grade"):
            if not _is_empty(item.get(key)):
                row[key] = item[key]
        if item.get("hosted_now") is True:
            row["hosted_now"] = True
        ctime = _compact_route_time(item.get("time"))
        if ctime:
            row["time"] = ctime
        if isinstance(item.get("preview"), str) and item["preview"]:
            row["preview"] = truncate_chars(item["preview"], cfg["preview_chars"])
        limits = item.get("limits")
        if isinstance(limits, Sequence) and not isinstance(limits, (str, bytes)) and limits:
            trimmed = [truncate_chars(str(x), cfg["limit_chars"]) for x in list(limits)[: cfg["max_limits"]] if x]
            if trimmed:
                row["limits"] = trimmed
        if row:
            compact_items.append(row)
    if not compact_items:
        return None
    out: dict[str, Any] = {"items": compact_items}
    if routes.get("style") and not _is_empty(routes.get("style")):
        out["style"] = routes["style"]
    return out


def _compact_sim_grid(sim_grid: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("system", "project", "cell"):
        val = sim_grid.get(key)
        if isinstance(val, Mapping) and val.get("path"):
            out[key] = val["path"]
        elif val is not None and not _is_empty(val):
            out[key] = val
    return out


def _dedup_paths(entries: Iterable[Mapping[str, Any]], seen: set[str]) -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = []
    for item in entries:
        if not isinstance(item, Mapping):
            continue
        path = item.get("path")
        if isinstance(path, str) and path in seen:
            continue
        if isinstance(path, str):
            seen.add(path)
        kept.append(dict(item))
    return kept


def _enforce_doc_budget(out: dict[str, Any], budget_tokens: int) -> dict[str, Any]:
    """Deterministically shrink ``out`` to fit ``budget_tokens`` while keeping required keys."""
    if estimate_tokens(out) <= budget_tokens:
        return out

    # Step 1: Drop secondary navigational / boilerplate keys.
    for key in (
        "grid_list",
        "systems",
        "knowledge_mcp_privacy",
        "guides_omitted",
        "index",
        "start_here",
        "pipeline",
        "sim_grid",
        "grid",
        "candidates",
        "short_list",
    ):
        if key in out and key not in REQUIRED_DOC_KEYS:
            out.pop(key, None)
            if estimate_tokens(out) <= budget_tokens:
                return out

    # Step 2: Trim extra guides down to zero.
    if isinstance(out.get("guides"), list):
        while out["guides"] and estimate_tokens(out) > budget_tokens:
            out["guides"].pop()
        if not out["guides"]:
            out.pop("guides", None)
        if estimate_tokens(out) <= budget_tokens:
            return out

    # Step 3: Trim extra facts down to 1, then strip source metadata.
    if isinstance(out.get("facts"), list):
        while len(out["facts"]) > 1 and estimate_tokens(out) > budget_tokens:
            out["facts"].pop()
        for fact in out["facts"]:
            if isinstance(fact, dict):
                fact.pop("source", None)
                fact.pop("id", None)
        if estimate_tokens(out) <= budget_tokens:
            return out

    # Step 4: Trim extra route items down to 1 and shed preview/limits/time.seen.
    if isinstance(out.get("routes"), dict) and isinstance(out["routes"].get("items"), list):
        items = out["routes"]["items"]
        while len(items) > 1 and estimate_tokens(out) > budget_tokens:
            items.pop()
        for item in items:
            if isinstance(item, dict):
                item.pop("preview", None)
                item.pop("limits", None)
                if isinstance(item.get("time"), dict):
                    item["time"].pop("seen", None)
        out["routes"].pop("style", None)
        if estimate_tokens(out) <= budget_tokens:
            return out

    # Step 5: Strip verbose match fields from tail to head, keeping path/title/next.
    if isinstance(out.get("matches"), list):
        for field_name in ("description", "choice", "why", "via", "matched", "node"):
            for item in reversed(out["matches"]):
                if estimate_tokens(out) <= budget_tokens:
                    return out
                if isinstance(item, dict):
                    item.pop(field_name, None)
        while len(out["matches"]) > 1 and estimate_tokens(out) > budget_tokens:
            out["matches"].pop()
        if estimate_tokens(out) <= budget_tokens:
            return out

    # Step 6: Trim skills down to top 1.
    if isinstance(out.get("skills"), list):
        while len(out["skills"]) > 1 and estimate_tokens(out) > budget_tokens:
            out["skills"].pop()
        if estimate_tokens(out) <= budget_tokens:
            return out

    # Step 7: Drop remaining optional sections (routes, facts, plan, cards).
    for key in ("routes", "facts", "cards", "plan", "knowledge_mcp", "knowledge_mcp_env"):
        if key in out and key not in REQUIRED_DOC_KEYS:
            out.pop(key, None)
            if estimate_tokens(out) <= budget_tokens:
                return out

    # Step 8: Truncate longest non-required string field (e.g. docs_get text).
    if isinstance(out.get("text"), str) and estimate_tokens(out) > budget_tokens:
        base_cost = estimate_tokens({**out, "text": ""})
        room = max(0, budget_tokens - base_cost)
        out["text"] = truncate_to_tokens(out["text"], room)

    if isinstance(out.get("facts"), list) and estimate_tokens(out) > budget_tokens:
        out.pop("facts", None)

    return out


def compact_docs_answer(
    answer: Mapping[str, Any],
    *,
    budget_tokens: int | None = None,
    mode: str = "compact",
    max_guides: int | None = None,
    max_matches: int | None = None,
    max_facts: int | None = None,
) -> dict[str, Any]:
    """Deduplicate, strip boilerplate, and budget a ``docs_list`` / ``docs_get`` answer.

    Always preserves ``REQUIRED_DOC_KEYS`` (including ``skill_receipt``, ``style_receipt``,
    ``path``, ``title``, ``error``, ``next``) and maintains exact top-k ranking order
    for ``matches`` and ``skills``.
    """
    mode = _validate_mode(mode)
    if mode == "full" and budget_tokens is None:
        return dict(answer)
    if mode == "full":
        out = copy.deepcopy(dict(answer))
        return _enforce_doc_budget(out, max(1, int(budget_tokens)))

    cfg = dict(_DOC_MODE_LIMITS[mode])
    if max_matches is not None:
        cfg["max_matches"] = max(0, int(max_matches))
    if max_facts is not None:
        cfg["max_facts"] = max(0, int(max_facts))

    out: dict[str, Any] = {}
    seen_paths: set[str] = set()

    # Copy required contract keys verbatim first.
    for key in REQUIRED_DOC_KEYS:
        if key in answer and answer[key] is not None:
            out[key] = answer[key]

    # Preserve docs_get payload fields intact (text is only trimmed under budget_tokens).
    for key in ("media_type", "bytes", "sha256", "text", "files", "skill_ops", "style"):
        if key in answer and not _is_empty(answer[key]):
            out[key] = answer[key]

    # Preserve card-mode fields cleanly.
    for key in ("plan", "cards", "short_list", "more", "pipeline", "grid"):
        if key in answer and not _is_empty(answer[key]):
            out[key] = answer[key]

    # Deduplicated matches in exact input order.
    raw_matches = answer.get("matches")
    has_matches = isinstance(raw_matches, Sequence) and not isinstance(raw_matches, (str, bytes)) and len(raw_matches) > 0
    if has_matches:
        deduped_matches = _dedup_paths(raw_matches, seen_paths)
        kept_matches = [
            _compact_entry(m, desc_chars=cfg["desc_chars"], choice_chars=cfg["choice_chars"], max_matched=cfg["max_matched"])
            for m in deduped_matches[: cfg["max_matches"]]
        ]
        if kept_matches:
            out["matches"] = kept_matches

    # Deduplicated candidates not already in matches.
    raw_candidates = answer.get("candidates")
    if isinstance(raw_candidates, Sequence) and not isinstance(raw_candidates, (str, bytes)) and raw_candidates:
        unique_candidates = _dedup_paths(raw_candidates, seen_paths)
        if unique_candidates:
            out["candidates"] = [
                _compact_entry(
                    c, desc_chars=cfg["desc_chars"], choice_chars=cfg["choice_chars"], max_matched=cfg["max_matched"]
                )
                for c in unique_candidates
            ]

    # Deduplicated skills in exact input order.
    raw_skills = answer.get("skills")
    if isinstance(raw_skills, Sequence) and not isinstance(raw_skills, (str, bytes)) and raw_skills:
        skills = list(dict.fromkeys(raw_skills))[: cfg["max_skills"]]
        if skills:
            out["skills"] = skills

    # Deduplicated guides not already in matches/candidates.
    raw_guides = answer.get("guides")
    if isinstance(raw_guides, Sequence) and not isinstance(raw_guides, (str, bytes)) and raw_guides:
        unique_guides = _dedup_paths(raw_guides, seen_paths)
        guide_cap = (
            max(0, int(max_guides))
            if max_guides is not None
            else (cfg["max_guides_with_matches"] if has_matches else cfg["max_guides_only"])
        )
        if unique_guides and guide_cap > 0:
            out["guides"] = [
                _compact_entry(
                    g,
                    desc_chars=min(cfg["desc_chars"], 120),
                    choice_chars=cfg["choice_chars"],
                    max_matched=cfg["max_matched"],
                    include_desc=(mode == "compact"),
                )
                for g in unique_guides[:guide_cap]
            ]
        omitted = len(unique_guides) - min(len(unique_guides), guide_cap)
        if omitted > 0 and mode == "compact":
            out["guides_omitted"] = omitted

    # Routes (drop repeated ask prose and verbose time provenance).
    raw_routes = answer.get("routes")
    has_routes = False
    if isinstance(raw_routes, Mapping):
        comp_routes = _compact_routes(raw_routes, cfg)
        if comp_routes:
            out["routes"] = comp_routes
            has_routes = True

    # Facts (strip boilerplate internal source blocks).
    raw_facts = answer.get("facts")
    if isinstance(raw_facts, Sequence) and not isinstance(raw_facts, (str, bytes)) and raw_facts:
        facts = [
            _compact_fact(f, fact_chars=cfg["fact_chars"])
            for f in list(raw_facts)[: cfg["max_facts"]]
            if isinstance(f, Mapping)
        ]
        if facts:
            out["facts"] = facts

    # sim_grid compact paths; drop redundant systems dict when sim_grid/matches/routes exist.
    raw_sim_grid = answer.get("sim_grid")
    if isinstance(raw_sim_grid, Mapping):
        csg = _compact_sim_grid(raw_sim_grid)
        if csg:
            out["sim_grid"] = csg
    raw_systems = answer.get("systems")
    if isinstance(raw_systems, Mapping) and not _is_empty(raw_systems) and "sim_grid" not in out and not has_routes:
        if mode == "compact" and raw_systems.get("named"):
            out["systems"] = {"named": list(raw_systems["named"])}

    # Drop repetitive start_here/index/grid_list on substantive search answers.
    has_results = has_matches or has_routes or bool(out.get("guides"))
    if not has_results and mode == "compact":
        raw_start = answer.get("start_here")
        if isinstance(raw_start, Sequence) and not isinstance(raw_start, (str, bytes)) and raw_start:
            out["start_here"] = [
                _strip_empty({"path": item.get("path"), "why": truncate_chars(str(item.get("why", "")), 80)})
                for item in list(raw_start)[:5]
                if isinstance(item, Mapping) and item.get("path")
            ]
        if not _is_empty(answer.get("index")):
            out["index"] = list(answer["index"])
    elif mode == "compact" and not has_routes and isinstance(answer.get("grid_list"), Mapping):
        if answer["grid_list"].get("path"):
            out["grid_list"] = {"path": answer["grid_list"]["path"]}

    # Knowledge MCP metadata (preserve URL and env var; condense privacy boilerplate).
    if answer.get("knowledge_mcp"):
        out["knowledge_mcp"] = answer["knowledge_mcp"]
    if answer.get("knowledge_mcp_env"):
        out["knowledge_mcp_env"] = answer["knowledge_mcp_env"]
    if mode == "compact" and answer.get("knowledge_mcp") and answer.get("knowledge_mcp_privacy"):
        env_name = answer.get("knowledge_mcp_env") or "RENDER_KNOWLEDGE_MCP_URL"
        out["knowledge_mcp_privacy"] = f"Set {env_name}=off to disable remote lookups; no files or keys leave this host."

    # Preserve any unexpected non-empty extra keys (e.g. caller provenance/status flags).
    handled = {
        *REQUIRED_DOC_KEYS,
        "media_type", "bytes", "sha256", "text", "files", "skill_ops", "style",
        "plan", "cards", "short_list", "more", "pipeline", "grid",
        "matches", "candidates", "skills", "guides", "routes", "facts",
        "sim_grid", "systems", "start_here", "index", "grid_list",
        "knowledge_mcp", "knowledge_mcp_env", "knowledge_mcp_privacy",
    }
    for key, val in answer.items():
        if key not in handled and not _is_empty(val):
            out[key] = val

    out = _strip_empty(out, keep=REQUIRED_DOC_KEYS & set(out))
    if budget_tokens is not None:
        out = _enforce_doc_budget(out, max(1, int(budget_tokens)))
    return out


def _compact_param(param: Mapping[str, Any], *, keep_desc: bool = False, desc_chars: int = 80) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("kind", "type", "enum", "const", "choices", "minimum", "maximum", "maxLength", "default"):
        if key in param and param[key] is not None:
            out[key] = param[key]
    if param.get("required") is True:
        out["required"] = True
    if keep_desc and isinstance(param.get("description"), str) and param["description"]:
        out["description"] = truncate_chars(param["description"], desc_chars)
    return out


def _compact_op_row(
    row: Mapping[str, Any],
    *,
    include_guidance: bool,
    guidance_max_chars: int,
    include_params: bool,
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("name", "version", "family", "compute", "tier", "class", "rate_key", "state", "wall_s_max",
                "default_wall_s", "output_rule", "declared_outputs", "max_output_files", "machines", "vram_gib",
                "slot_count", "runs_on", "available", "unavailable", "hosted_url", "judge_with", "join", "long_job",
                "frames", "members", "named_outputs"):
        if key not in row:
            continue
        val = row[key]
        if _is_empty(val):
            continue
        if key == "rate_key" and val == row.get("class"):
            continue
        if key == "vram_gib" and val == 0:
            continue
        out[key] = val

    for key, default_val in _OP_DEFAULT_DROPS.items():
        if key in row and row[key] != default_val and row[key] is not None:
            out[key] = row[key]

    est = row.get("estimate")
    if isinstance(est, Mapping):
        comp_est = {k: est[k] for k in ("start_s", "run_s", "unit", "measured") if est.get(k) is not None}
        if comp_est:
            out["estimate"] = comp_est

    if include_params and isinstance(row.get("params"), Mapping) and row["params"]:
        out["params"] = {
            pname: _compact_param(pdef) if isinstance(pdef, Mapping) else pdef
            for pname, pdef in row["params"].items()
        }

    if include_guidance and isinstance(row.get("guidance"), str) and row["guidance"]:
        cleaned = _BOILERPLATE_GUIDANCE_RE.sub("", row["guidance"])
        cleaned = _WS_RE.sub(" ", cleaned).strip()
        if cleaned:
            out["guidance"] = truncate_chars(cleaned, guidance_max_chars)
    return out


def compact_ops_listing(
    doc: Mapping[str, Any],
    *,
    op_names: Iterable[str] | None = None,
    include_guidance: bool = True,
    guidance_max_chars: int = 200,
    include_params: bool = True,
) -> dict[str, Any]:
    """Compact an ``ops_list`` response by stripping default flags, dates, and verbose prose."""
    allowed = set(op_names) if op_names is not None else None
    out: dict[str, Any] = {}
    for key in ("contract", "engine", "host"):
        if key in doc and not _is_empty(doc[key]):
            out[key] = doc[key]
    raw_ops = doc.get("ops")
    if isinstance(raw_ops, Sequence) and not isinstance(raw_ops, (str, bytes)):
        rows = [
            _compact_op_row(
                row,
                include_guidance=include_guidance,
                guidance_max_chars=guidance_max_chars,
                include_params=include_params,
            )
            for row in raw_ops
            if isinstance(row, Mapping) and (allowed is None or row.get("name") in allowed)
        ]
        out["ops"] = rows
    return out


def _compact_job_item(record: Mapping[str, Any], *, include_logs: bool, include_metrics: bool) -> dict[str, Any]:
    out: dict[str, Any] = {}
    drop_keys = set()
    if not include_logs:
        drop_keys.update({"log", "logs", "log_tail", "stdout", "stderr", "log_url", "log_path"})
    if not include_metrics:
        drop_keys.update({"meters", "metrics", "usage"})

    always_keep = frozenset({"schema", "call_id", "session_id", "state", "op", "op_version", "error", "exec_error", "world"})
    for key, val in record.items():
        if key in drop_keys:
            continue
        if key == "outputs" and isinstance(val, Sequence) and not isinstance(val, (str, bytes)):
            out["outputs"] = [
                _strip_empty({k: item[k] for k in ("name", "path", "url", "sha256", "bytes", "media_type") if k in item})
                if isinstance(item, Mapping)
                else item
                for item in val
            ]
            continue
        if key == "internal" and not record.get("error") and not record.get("exec_error"):
            continue
        if key in always_keep:
            if val is not None:
                out[key] = val
        elif not _is_empty(val):
            out[key] = val
    return out


def compact_job_status(
    record: Mapping[str, Any],
    *,
    include_logs: bool = False,
    include_metrics: bool = True,
) -> dict[str, Any]:
    """Compact a ``call_get``, ``call_wait``, ``call_list``, or ``session_get`` record."""
    if isinstance(record.get("calls"), Sequence) and not isinstance(record["calls"], (str, bytes)):
        return {
            "calls": [
                _compact_job_item(c, include_logs=include_logs, include_metrics=include_metrics)
                if isinstance(c, Mapping)
                else c
                for c in record["calls"]
            ]
        }
    return _compact_job_item(record, include_logs=include_logs, include_metrics=include_metrics)


def _compact_json_schema(schema: Mapping[str, Any], *, keep_desc: bool, desc_chars: int) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key in ("type", "enum", "const", "minimum", "maximum", "minLength", "maxLength", "default"):
        if key in schema and schema[key] is not None:
            out[key] = schema[key]
    if keep_desc and isinstance(schema.get("description"), str) and schema["description"]:
        out["description"] = truncate_chars(schema["description"], desc_chars)
    req = schema.get("required")
    if isinstance(req, Sequence) and not isinstance(req, (str, bytes)) and req:
        out["required"] = list(req)
    props = schema.get("properties")
    if isinstance(props, Mapping) and props:
        out["properties"] = {
            pname: _compact_json_schema(pdef, keep_desc=keep_desc, desc_chars=desc_chars)
            if isinstance(pdef, Mapping)
            else pdef
            for pname, pdef in props.items()
        }
    items = schema.get("items")
    if isinstance(items, Mapping):
        out["items"] = _compact_json_schema(items, keep_desc=keep_desc, desc_chars=desc_chars)
    return out


def compact_tool_list(tools: Sequence[Mapping[str, Any]], *, mode: str = "compact") -> list[dict[str, Any]]:
    """Compact MCP ``tools/list`` definitions while keeping types, required fields, and bounds."""
    mode = _validate_mode(mode)
    if mode == "full":
        return [dict(t) for t in tools]
    tool_desc_chars = 160 if mode == "compact" else 80
    keep_prop_desc = mode == "compact"
    prop_desc_chars = 72
    out: list[dict[str, Any]] = []
    for tool in tools:
        entry: dict[str, Any] = {"name": tool["name"]}
        desc = tool.get("description")
        if isinstance(desc, str) and desc:
            clean_desc = _WS_RE.sub(" ", desc).strip()
            match = _FIRST_SENTENCE_RE.match(clean_desc)
            if mode == "minimal" and match and len(match.group(1)) <= tool_desc_chars:
                entry["description"] = match.group(1)
            else:
                entry["description"] = truncate_chars(clean_desc, tool_desc_chars)
        schema = tool.get("inputSchema")
        if isinstance(schema, Mapping):
            entry["inputSchema"] = _compact_json_schema(
                schema, keep_desc=keep_prop_desc, desc_chars=prop_desc_chars
            )
        ann = tool.get("annotations")
        if isinstance(ann, Mapping):
            truthy = {k: v for k, v in ann.items() if v is True}
            if truthy:
                entry["annotations"] = truthy
        out.append(entry)
    return out
