"""Bounded, thread-safe, privacy-scrubbed in-memory telemetry for Render Knowledge Index reads.

Records anonymized ``docs_list`` and ``docs_get`` observations in a fixed-size ring buffer with
zero database or network I/O on the hot path. Never stores workspace IDs, user IDs, emails, URLs,
API keys, bearer tokens, or hex secrets.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
import threading
import time
from collections import Counter, defaultdict, deque
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from typing import Any

DEFAULT_MAX_EVENTS = 5000
MAX_QUERY_CHARS = 160
MAX_PATH_CHARS = 240
DEFAULT_LOW_SCORE_THRESHOLD = 0.35
DEFAULT_LOW_GAP_THRESHOLD = 0.05

_DISABLED_ML_VALUES = frozenset({"off", "0", "false", "no", "disabled"})
_FALLBACK_VIAS = frozenset({"fallback", "fallback_only", "default", "broad"})
_ML_VIAS = frozenset({"biencoder", "reranker", "ltr", "ml"})

# Ordered privacy scrubbers: strip sensitive patterns before whitespace normalization.
_URL_RE = re.compile(r"(?i)\b(?:https?|ftp)://\S+|\bwww\.\S+")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_KV_SECRET_RE = re.compile(
    r"(?i)\b(?:bearer|token|api[_-]?key|apikey|secret|password|passwd|auth|authorization|"
    r"access[_-]?token|refresh[_-]?token|session[_-]?id|workspace[_-]?id|user[_-]?id|tenant[_-]?id)"
    r"(?:\s*[:=]\s*|\s+)\S+"
)
_PREFIXED_KEY_RE = re.compile(
    r"\b(?:sk|pk|rk|ak|ghp|gho|ghu|ghs|ghr|glpat|xox[baprs]|AIza|AKIA|ASIA|eyJ)[A-Za-z0-9_\-.]{8,}\b"
)
_HEX_SECRET_RE = re.compile(r"\b(?:0x)?[0-9a-fA-F]{16,}\b")
_OPAQUE_TOKEN_RE = re.compile(r"(?<![/\w])[A-Za-z0-9+/_-]{32,}={0,2}(?![/\w])")
_WS_RE = re.compile(r"\s+")


def _ml_env_disabled() -> bool:
    return os.environ.get("RENDER_ML", "").strip().casefold() in _DISABLED_ML_VALUES


def scrub_query(raw: str | None) -> tuple[str, str]:
    """Return ``(normalized_short_query, sha256_prefix)`` with PII and secrets removed.

    The hash is computed over the scrubbed, normalized text so raw PII is never retained.
    """
    if not raw or not isinstance(raw, str):
        return "", ""
    text = raw
    text = _URL_RE.sub(" ", text)
    text = _EMAIL_RE.sub(" ", text)
    text = _KV_SECRET_RE.sub(" ", text)
    text = _PREFIXED_KEY_RE.sub(" ", text)
    text = _HEX_SECRET_RE.sub(" ", text)
    text = _OPAQUE_TOKEN_RE.sub(" ", text)
    normalized = _WS_RE.sub(" ", text).strip().casefold()
    if len(normalized) > MAX_QUERY_CHARS:
        normalized = normalized[:MAX_QUERY_CHARS].rstrip()
    if not normalized:
        return "", ""
    digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
    return normalized, digest


def scrub_path(raw: str | None) -> str:
    """Normalize a doc/skill path and strip any accidental query string or PII."""
    if not raw or not isinstance(raw, str):
        return ""
    cleaned = raw.split("?", 1)[0].split("#", 1)[0].strip()
    if _URL_RE.search(cleaned) or _EMAIL_RE.search(cleaned):
        return ""
    if len(cleaned) > MAX_PATH_CHARS:
        cleaned = cleaned[:MAX_PATH_CHARS]
    return cleaned


def _item_vias(item: Mapping[str, Any]) -> set[str]:
    via = item.get("via")
    if isinstance(via, str) and via:
        return {via.casefold()}
    if isinstance(via, Sequence) and not isinstance(via, (str, bytes)):
        return {str(v).casefold() for v in via if v}
    return set()


def _item_score(item: Mapping[str, Any]) -> float | None:
    for key in ("score", "ltr_score", "rerank_score", "rrf_score", "sim"):
        val = item.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val):
            return float(val)
    return None


def _percentile(sorted_values: Sequence[float], pct: float) -> float:
    if not sorted_values:
        return 0.0
    n = len(sorted_values)
    if n == 1:
        return round(sorted_values[0], 3)
    pos = (pct / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    frac = pos - lo
    val = sorted_values[lo] + frac * (sorted_values[hi] - sorted_values[lo])
    return round(val, 3)


class KnowledgeTelemetry:
    """Thread-safe bounded ring buffer for anonymized ``render_docs`` telemetry."""

    def __init__(
        self,
        *,
        max_events: int = DEFAULT_MAX_EVENTS,
        low_score_threshold: float = DEFAULT_LOW_SCORE_THRESHOLD,
        low_gap_threshold: float = DEFAULT_LOW_GAP_THRESHOLD,
    ) -> None:
        if max_events < 1:
            raise ValueError("max_events must be >= 1")
        self.max_events = int(max_events)
        self.low_score_threshold = float(low_score_threshold)
        self.low_gap_threshold = float(low_gap_threshold)
        self._lock = threading.Lock()
        self._events: deque[dict[str, Any]] = deque(maxlen=self.max_events)
        self._total_recorded = 0

    def reset(self) -> None:
        """Clear all buffered events (intended for tests)."""
        with self._lock:
            self._events.clear()
            self._total_recorded = 0

    def record_list(
        self,
        *,
        query: str | None = None,
        kind: str | None = None,
        world_stage: str | None = None,
        intent: str | None = None,
        result: Mapping[str, Any] | None = None,
        latency_ms: float = 0.0,
        ml_active: bool | None = None,
    ) -> dict[str, Any]:
        """Record one anonymized ``docs_list`` observation in O(1) time."""
        q_norm, q_hash = scrub_query(query)
        res = result if isinstance(result, Mapping) else {}
        raw_items = res.get("matches")
        if not isinstance(raw_items, list):
            raw_items = res.get("cards") if isinstance(res.get("cards"), list) else []
        items = [m for m in raw_items if isinstance(m, Mapping)]
        hit_count = len(items)

        top_paths: list[str] = []
        scores: list[float] = []
        observed_vias: set[str] = set()
        fallback_items = 0

        for item in items[:10]:
            p = scrub_path(str(item.get("path") or ""))
            if p and len(top_paths) < 5:
                top_paths.append(p)
            sc = _item_score(item)
            if sc is not None:
                scores.append(sc)
            vias = _item_vias(item)
            observed_vias.update(vias)
            if vias and vias.issubset(_FALLBACK_VIAS):
                fallback_items += 1

        top_score = scores[0] if scores else None
        score_gap = (scores[0] - scores[1]) if len(scores) >= 2 else None
        fallback_only = bool(res.get("fallback")) or (
            hit_count > 0 and fallback_items == min(hit_count, 10) and fallback_items > 0
        )

        zero_hit = hit_count == 0
        low_confidence = False
        if hit_count > 0:
            if fallback_only:
                low_confidence = True
            elif top_score is not None and top_score < self.low_score_threshold:
                low_confidence = True
            elif score_gap is not None and score_gap < self.low_gap_threshold:
                low_confidence = True

        if ml_active is not None:
            ml_used = bool(ml_active)
        elif isinstance(res.get("ml_active"), bool):
            ml_used = bool(res["ml_active"])
        elif observed_vias & _ML_VIAS:
            ml_used = True
        else:
            ml_used = not _ml_env_disabled()

        lat = float(latency_ms) if math.isfinite(float(latency_ms)) else 0.0
        event = {
            "event": "list",
            "ts": round(time.time(), 3),
            "query": q_norm,
            "query_hash": q_hash,
            "kind": str(kind)[:32] if isinstance(kind, str) and kind else None,
            "world_stage": str(world_stage)[:48] if isinstance(world_stage, str) and world_stage else None,
            "intent": str(intent)[:48] if isinstance(intent, str) and intent else None,
            "hit_count": hit_count,
            "top_paths": top_paths,
            "top_score": round(top_score, 5) if top_score is not None else None,
            "score_gap": round(score_gap, 5) if score_gap is not None else None,
            "fallback_only": fallback_only,
            "zero_hit": zero_hit,
            "low_confidence": low_confidence,
            "latency_ms": round(max(0.0, lat), 3),
            "ml_active": ml_used,
        }
        with self._lock:
            self._events.append(event)
            self._total_recorded += 1
        return event

    def record_get(
        self,
        *,
        path: str | None = None,
        result: Mapping[str, Any] | None = None,
        latency_ms: float = 0.0,
    ) -> dict[str, Any]:
        """Record one anonymized ``docs_get`` observation in O(1) time."""
        res = result if isinstance(result, Mapping) else {}
        resolved = scrub_path(str(res.get("path") or path or ""))
        size_bytes = res.get("bytes")
        lat = float(latency_ms) if math.isfinite(float(latency_ms)) else 0.0
        event = {
            "event": "get",
            "ts": round(time.time(), 3),
            "path": resolved,
            "is_skill": resolved.startswith("skills/") and resolved.endswith("/SKILL.md"),
            "bytes": int(size_bytes) if isinstance(size_bytes, int) and size_bytes >= 0 else 0,
            "latency_ms": round(max(0.0, lat), 3),
        }
        with self._lock:
            self._events.append(event)
            self._total_recorded += 1
        return event

    def snapshot(self, *, top_n: int = 20, include_events: bool = False) -> dict[str, Any]:
        """Return an aggregated, privacy-safe telemetry snapshot over the ring buffer."""
        with self._lock:
            events = list(self._events)
            total_recorded = self._total_recorded

        total_queries = 0
        total_gets = 0
        zero_hit_count = 0
        low_confidence_count = 0
        latencies: list[float] = []

        zero_counts: Counter[tuple[str, str]] = Counter()
        low_counts: Counter[tuple[str, str]] = Counter()
        low_scores: dict[tuple[str, str], list[float]] = defaultdict(list)
        low_gaps: dict[tuple[str, str], list[float]] = defaultdict(list)
        low_paths: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        low_fallback: Counter[tuple[str, str]] = Counter()
        skill_reads: Counter[str] = Counter()

        ml_seen: list[bool] = []

        for ev in events:
            lat = ev.get("latency_ms")
            if isinstance(lat, (int, float)) and math.isfinite(lat):
                latencies.append(float(lat))

            kind = ev.get("event")
            if kind == "list":
                total_queries += 1
                if isinstance(ev.get("ml_active"), bool):
                    ml_seen.append(ev["ml_active"])
                q = str(ev.get("query") or "")
                qh = str(ev.get("query_hash") or "")
                if ev.get("zero_hit"):
                    zero_hit_count += 1
                    if q:
                        zero_counts[(q, qh)] += 1
                elif ev.get("low_confidence"):
                    low_confidence_count += 1
                    if q:
                        key = (q, qh)
                        low_counts[key] += 1
                        if ev.get("top_score") is not None:
                            low_scores[key].append(float(ev["top_score"]))
                        if ev.get("score_gap") is not None:
                            low_gaps[key].append(float(ev["score_gap"]))
                        for p in ev.get("top_paths") or ():
                            low_paths[key][str(p)] += 1
                        if ev.get("fallback_only"):
                            low_fallback[key] += 1
            elif kind == "get":
                total_gets += 1
                p = str(ev.get("path") or "")
                if p:
                    skill_reads[p] += 1

        latencies.sort()
        p50_ms = _percentile(latencies, 50.0)
        p95_ms = _percentile(latencies, 95.0)

        top_zero = [
            {"query": q, "query_hash": qh, "count": count}
            for (q, qh), count in sorted(zero_counts.items(), key=lambda kv: (-kv[1], kv[0][0]))[:top_n]
        ]

        top_low = []
        for (q, qh), count in sorted(low_counts.items(), key=lambda kv: (-kv[1], kv[0][0]))[:top_n]:
            sc_list = low_scores.get((q, qh), [])
            gap_list = low_gaps.get((q, qh), [])
            paths_ranked = [p for p, _ in low_paths[(q, qh)].most_common(5)]
            top_low.append({
                "query": q,
                "query_hash": qh,
                "count": count,
                "avg_top_score": round(sum(sc_list) / len(sc_list), 5) if sc_list else None,
                "avg_score_gap": round(sum(gap_list) / len(gap_list), 5) if gap_list else None,
                "fallback_count": low_fallback.get((q, qh), 0),
                "top_paths": paths_ranked,
            })

        top_reads = [
            {
                "path": path,
                "count": count,
                "is_skill": path.startswith("skills/") and path.endswith("/SKILL.md"),
            }
            for path, count in sorted(skill_reads.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
        ]

        if _ml_env_disabled():
            ml_active = False
        elif ml_seen:
            ml_active = any(ml_seen)
        else:
            ml_active = True

        out: dict[str, Any] = {
            "schema": "render.knowledge_telemetry.v1",
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "max_events": self.max_events,
            "buffered_events": len(events),
            "total_recorded_events": total_recorded,
            "total_queries": total_queries,
            "total_gets": total_gets,
            "zero_hit_count": zero_hit_count,
            "zero_hit_rate": round(zero_hit_count / total_queries, 4) if total_queries else 0.0,
            "low_confidence_count": low_confidence_count,
            "low_confidence_rate": round(low_confidence_count / total_queries, 4) if total_queries else 0.0,
            "top_zero_hit_queries": top_zero,
            "top_low_confidence_queries": top_low,
            "top_skill_reads": top_reads,
            "p50_ms": p50_ms,
            "p95_ms": p95_ms,
            "ml_active": ml_active,
        }
        if include_events:
            out["events"] = events
        return out


TELEMETRY = KnowledgeTelemetry()
