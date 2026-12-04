"""The render library's in-memory search over one loaded catalogue version (design-v5 section 4).

``Index(version, entries, collections, takedown=None)`` builds an inverted index over normalised tokens (accents
folded, lower case, split on non-letters and camelCase, a light stem so "flutes" and "flute" or "brushes" and "brush"
meet, and a small synonym table; a title's or tag's adjacent words are also indexed joined, so "hand drawn" and
"handdrawn" meet, and a query's adjacent words are tried joined) and answers:

- ``search(params)``: two tiers. First every entry that matches in its own words, by BM25F (title 3, tags 2, path
  1.5, description 1, facts 1: the kind, its family and the font family and style read from the file), plus a small
  bonus where its collection's words also match. Then, ranked last, the other entries of every collection whose own
  words (title, id, description and kinds; common words left out) match the query, collection by collection in
  descending match and ``rank_weight``, then by address: so "flute" still lands in an instrument library that says it
  holds flutes when no file there is named one. Within the first tier the score is times the collection's
  ``rank_weight`` and 1.1 for an entry with a preview, ties by address; an empty ``q`` browses by ``rank_weight``
  then address. Filters are ANDed, a list inside one filter is ORed. ``limit`` 1 to 100 (default 20), an opaque
  cursor, offsets past 10,000 refused, ``total`` and facets by kind and verdict (both tiers counted).

Cost: the first tier walks the postings of the query's tokens, as before; the second walks the entries of the matched
collections once, with no sort, so a query costs at most one pass over the version (400,000 entries), the same bound
an empty query's browse already has. The index holds no collection words per entry: they sit once per collection.
- ``ls(address, limit, cursor)``: a folder's sub-folders and files; ``lib://`` lists the collections.
- ``get(address)``, ``by_sha(sha256)`` and ``collections(kind)``.

Entries taken down are left out of every answer. Nothing here touches storage or signs a link.
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import re
import unicodedata
from typing import Any, Iterable, Mapping, Sequence

from .catalogue import FAMILIES, FLAGS, KIND_FAMILY, KINDS, VERDICTS, LibraryRefusal, Takedown, parse_address

FIELD_WEIGHTS = {"title": 3.0, "tags": 2.0, "path": 1.5, "description": 1.0, "facts": 1.0}
#: Fields whose adjacent words are also indexed joined ("hand drawn" -> "handdrawn"): short ones, to bound memory.
JOINED_FIELDS = ("title", "tags")
#: A collection word's weight, for the bonus on a first-tier entry and the score of a second-tier collection.
COLLECTION_WEIGHT = 0.5
#: Words a collection's description uses that say nothing about what it holds.
COLLECTION_STOPWORDS = frozenset(
    "a an and are as at be best by each for from in including is it its of on or per plus that the this to use used "
    "with about all any more most one free open file asset library collection licence license".split())
#: Meta fields whose words describe the asset (the rest are measurements).
META_WORDS = ("font_family", "font_style")
K1, B = 1.2, 0.75
PREVIEW_BOOST = 1.1
LIMIT_DEFAULT, LIMIT_MAX, OFFSET_MAX = 20, 100, 10_000
SYNONYMS = {"swoosh": "whoosh", "swish": "whoosh", "woosh": "whoosh", "whooshes": "whoosh", "swooshes": "whoosh",
            "colour": "color", "grey": "gray", "thumbsup": "like", "logo": "logo", "emoticon": "emoji",
            "smiley": "emoji", "typeface": "font", "soundfx": "sfx", "fx": "sfx", "handwritten": "handwriting",
            "cursive": "handwriting", "monospaced": "monospace"}
FILTERS = ("kind", "family", "verdict", "collection", "format", "media_type", "min_duration_s", "max_duration_s",
           "max_bytes", "min_width", "min_height", "orientation", "exclude_flags")
ORIENTATIONS = ("landscape", "portrait", "square")

_CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")
_WORD = re.compile(r"[a-z0-9]+")


def stem(token: str) -> str:
    """A light stem that only has to make a word's forms meet: a plural loses its s ("ies" becomes "y", and "es" goes
    after x, sh, ch and ss), then a final
    e goes ("flute", "flutes" -> "flut"; "brush", "brushes" -> "brush") and a final y becomes i ("berry", "berries" ->
    "berri"). Words of three letters or fewer, and numbers, stay as they are."""
    if len(token) <= 3 or token.isdigit():
        return token
    if token.endswith("ies") and len(token) > 4:
        token = token[:-3] + "y"
    elif token.endswith(("xes", "shes", "ches", "sses")):
        token = token[:-2]
    elif token.endswith("s") and not token.endswith(("ss", "us", "is")):
        token = token[:-1]
    if len(token) > 4 and token.endswith("e") and not token.endswith("ee"):
        token = token[:-1]
    if len(token) > 3 and token.endswith("y"):
        token = token[:-1] + "i"
    return token


def _words(text: str) -> list[str]:
    """Accents folded, camelCase split, lower case, runs of letters and digits."""
    text = unicodedata.normalize("NFKD", _CAMEL.sub(" ", text or ""))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return _WORD.findall(text.lower())


def _norm(word: str) -> str:
    word = stem(SYNONYMS.get(word, word))
    return SYNONYMS.get(word, word)


def tokens(text: str) -> list[str]:
    return [_norm(word) for word in _words(text)]


def joined(text: str) -> list[str]:
    """Each pair of adjacent words written as one ("hand drawn" -> "handdrawn")."""
    words = _words(text)
    return [_norm(a + b) for a, b in zip(words, words[1:])]


def _bad(message: str) -> LibraryRefusal:
    return LibraryRefusal("LIBRARY_QUERY_INVALID", message)


def _list(value: Any, allowed: Iterable[str] | None, name: str) -> set[str] | None:
    if value in (None, ""):
        return None
    items = value if isinstance(value, (list, tuple)) else str(value).split(",")
    items = {str(i).strip() for i in items if str(i).strip()}
    if allowed is not None and not items <= set(allowed):
        raise _bad(f"{name} takes {sorted(allowed)}")
    return items or None


def _num(value: Any, name: str, *, integer: bool = False) -> float | None:
    if value in (None, ""):
        return None
    try:
        number = int(value) if integer else float(value)
    except (TypeError, ValueError):
        raise _bad(f"{name} is a number") from None
    if number < 0 or (isinstance(number, float) and not math.isfinite(number)):
        raise _bad(f"{name} is a non-negative number")
    return number


def encode_cursor(version: int, query_hash: str, offset: int) -> str:
    raw = json.dumps({"v": version, "q": query_hash, "o": offset}, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_cursor(cursor: str) -> dict[str, Any]:
    try:
        doc = json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))
        if not (isinstance(doc, dict) and isinstance(doc.get("v"), int) and isinstance(doc.get("q"), str)
                and isinstance(doc.get("o"), int) and doc["o"] >= 0):
            raise ValueError
        return doc
    except (ValueError, TypeError):
        raise _bad("the cursor is not one this library issued") from None


class Index:
    def __init__(self, version: int, entries: Sequence[Mapping[str, Any]], collections: Sequence[Mapping[str, Any]],
                 takedown: Takedown | None = None) -> None:
        self.version = version
        self.takedown = takedown or Takedown()
        self.cols = {c["id"]: dict(c) for c in collections}
        self.entries = sorted((dict(e) for e in entries if not self.takedown.hit(e)), key=lambda e: e["address"])
        #: Addresses this version holds but a takedown hides: a resolve answers LIBRARY_TAKEN_DOWN, not NOT_FOUND.
        self.taken_down = {e["address"] for e in entries if self.takedown.hit(e)} | self.takedown.addresses
        self.by_address = {e["address"]: i for i, e in enumerate(self.entries)}
        self.by_hash: dict[str, list[int]] = {}
        self.by_pack: dict[tuple[str, str, str], int] = {}
        for i, e in enumerate(self.entries):
            self.by_hash.setdefault(e["sha256"], []).append(i)
            self.by_pack.setdefault((e["collection"], e["pack"]["id"], e["pack"]["path"]), i)
        n = len(self.entries)
        self.postings: dict[str, dict[int, dict[str, int]]] = {}
        lengths = {f: [0] * n for f in FIELD_WEIGHTS}
        self.by_collection: dict[str, list[int]] = {}
        for i, e in enumerate(self.entries):
            self.by_collection.setdefault(e["collection"], []).append(i)
            meta = e.get("meta") or {}
            facts = " ".join([e["kind"], KIND_FAMILY.get(e["kind"], ""),
                              *(str(meta[k]) for k in META_WORDS if isinstance(meta.get(k), str))])
            fields = {"title": e["title"], "tags": " ".join(e["tags"]), "path": e["path"].replace("/", " "),
                      "description": e["description"], "facts": facts}
            for field, text in fields.items():
                toks = tokens(text)
                if field in JOINED_FIELDS:
                    toks += joined(text) if field == "title" else [j for t in e["tags"] for j in joined(t)]
                lengths[field][i] = len(toks)
                for tok in toks:
                    slot = self.postings.setdefault(tok, {}).setdefault(i, {})
                    slot[field] = slot.get(field, 0) + 1
        self.lengths = lengths
        self.avg = {f: (sum(v) / n if n else 0.0) or 1.0 for f, v in lengths.items()}
        self.weight = [float(self.cols.get(e["collection"], {}).get("rank_weight", 1.0)) for e in self.entries]
        #: token -> the collections whose own words hold it (title, id, description, kinds), once per collection.
        self.col_words: dict[str, set[str]] = {}
        for cid, col in self.cols.items():
            text = " ".join([str(col.get("title", "")), cid, str(col.get("description", "")),
                             *(f"{k} {KIND_FAMILY.get(k, '')}" for k in col.get("kinds", []))])
            words = [w for w in _words(text) if w not in COLLECTION_STOPWORDS]
            for tok in {_norm(w) for w in words} | {_norm(a + b) for a, b in zip(words, words[1:])}:
                self.col_words.setdefault(tok, set()).add(cid)

    # -- search -------------------------------------------------------------------------------------------------

    def _score(self, query: list[str]) -> dict[int, float]:
        n = len(self.entries)
        scores: dict[int, float] = {}
        for tok in dict.fromkeys(query):
            posting = self.postings.get(tok)
            if not posting:
                continue
            idf = math.log(1 + (n - len(posting) + 0.5) / (len(posting) + 0.5))
            for i, freqs in posting.items():
                tf = sum(FIELD_WEIGHTS[f] * c / (1 - B + B * self.lengths[f][i] / self.avg[f]) for f, c in freqs.items())
                scores[i] = scores.get(i, 0.0) + idf * tf / (K1 + tf)
        return scores

    def _collection_scores(self, query: list[str]) -> dict[str, float]:
        """Each collection whose own words match the query, scored by the matched tokens' rarity across entries."""
        n = len(self.entries)
        scores: dict[str, float] = {}
        for tok in dict.fromkeys(query):
            cids = self.col_words.get(tok)
            if not cids:
                continue
            m = sum(len(self.by_collection.get(c, ())) for c in cids)
            idf = math.log(1 + (n - m + 0.5) / (m + 0.5))
            for cid in cids:
                scores[cid] = scores.get(cid, 0.0) + COLLECTION_WEIGHT * idf
        return scores

    def _query(self, q: str) -> list[str]:
        """The query's tokens, plus each adjacent pair joined where the library knows the joined word."""
        return tokens(q) + [j for j in joined(q) if j in self.postings or j in self.col_words]

    def _filters(self, params: Mapping[str, Any]) -> list[Any]:
        kinds = _list(params.get("kind"), KINDS, "kind")
        families = _list(params.get("family"), FAMILIES, "family")
        verdicts = _list(params.get("verdict"), VERDICTS, "verdict")
        collections = _list(params.get("collection"), None, "collection")
        formats = _list(params.get("format"), None, "format")
        media = _list(params.get("media_type"), None, "media_type")
        exclude = _list(params.get("exclude_flags"), FLAGS, "exclude_flags")
        orient = _list(params.get("orientation"), ORIENTATIONS, "orientation")
        min_d, max_d = _num(params.get("min_duration_s"), "min_duration_s"), _num(params.get("max_duration_s"), "max_duration_s")
        max_b = _num(params.get("max_bytes"), "max_bytes", integer=True)
        min_w, min_h = _num(params.get("min_width"), "min_width", integer=True), _num(params.get("min_height"), "min_height", integer=True)
        tests = []
        if kinds:
            tests.append(lambda e: e["kind"] in kinds)
        if families:
            tests.append(lambda e: KIND_FAMILY[e["kind"]] in families)
        if verdicts:
            tests.append(lambda e: e["verdict"] in verdicts)
        if collections:
            tests.append(lambda e: e["collection"] in collections)
        if formats:
            tests.append(lambda e: e["format"] in formats)
        if media:
            tests.append(lambda e: e["media_type"] in media)
        if exclude:
            tests.append(lambda e: not exclude.intersection(e["flags"]))
        if min_d is not None:
            tests.append(lambda e: e["duration_s"] is not None and e["duration_s"] >= min_d)
        if max_d is not None:
            tests.append(lambda e: e["duration_s"] is not None and e["duration_s"] <= max_d)
        if max_b is not None:
            tests.append(lambda e: e["bytes"] <= max_b)
        if min_w is not None:
            tests.append(lambda e: e["width"] is not None and e["width"] >= min_w)
        if min_h is not None:
            tests.append(lambda e: e["height"] is not None and e["height"] >= min_h)
        if orient:
            def shape(e: Mapping[str, Any]) -> str | None:
                w, h = e["width"], e["height"]
                if not w or not h:
                    return None
                return "square" if w == h else ("landscape" if w > h else "portrait")
            tests.append(lambda e: shape(e) in orient)
        return tests

    def search(self, params: Mapping[str, Any]) -> dict[str, Any]:
        unknown = sorted(set(params) - set(FILTERS) - {"q", "limit", "cursor"})
        if unknown:
            raise _bad(f"unknown parameters {unknown}")
        q = str(params.get("q") or "")
        if len(q) > 200:
            raise _bad("q is at most 200 characters")
        limit = _num(params.get("limit"), "limit", integer=True)
        limit = LIMIT_DEFAULT if limit is None else int(limit)
        if not 1 <= limit <= LIMIT_MAX:
            raise _bad(f"limit is 1 to {LIMIT_MAX}")
        tests = self._filters(params)
        key = {k: params.get(k) for k in ("q", *FILTERS) if params.get(k) not in (None, "")}
        query_hash = hashlib.sha256(json.dumps(key, sort_keys=True, default=str).encode()).hexdigest()[:16]
        offset, changed = 0, False
        if params.get("cursor"):
            cursor = decode_cursor(str(params["cursor"]))
            if cursor["q"] != query_hash:
                raise _bad("the cursor belongs to another query")
            offset, changed = cursor["o"], cursor["v"] != self.version
        if offset > OFFSET_MAX:
            raise LibraryRefusal("LIBRARY_QUERY_TOO_DEEP", f"past {OFFSET_MAX} results; narrow the filters")
        query = self._query(q)
        if query:
            scored = self._score(query)
            col_scores = self._collection_scores(query)
            hits = [((s + col_scores.get(self.entries[i]["collection"], 0.0)) * self.weight[i]
                     * (PREVIEW_BOOST if self.entries[i]["preview"] else 1.0), i)
                    for i, s in scored.items() if all(t(self.entries[i]) for t in tests)]
            hits.sort(key=lambda h: (-h[0], self.entries[h[1]]["address"]))
            order = [i for _, i in hits]
            # Ranked last: the rest of each collection whose own words match, best collection first, by address.
            for cid in sorted(col_scores, key=lambda c: (-col_scores[c] * float(self.cols[c].get("rank_weight", 1.0)), c)):
                order += [i for i in self.by_collection.get(cid, ())
                          if i not in scored and all(t(self.entries[i]) for t in tests)]
        else:
            order = [i for i in range(len(self.entries)) if all(t(self.entries[i]) for t in tests)]
            order.sort(key=lambda i: (-self.weight[i], self.entries[i]["address"]))
        facets = {"kind": {}, "verdict": {}}
        for i in order:
            e = self.entries[i]
            facets["kind"][e["kind"]] = facets["kind"].get(e["kind"], 0) + 1
            facets["verdict"][e["verdict"]] = facets["verdict"].get(e["verdict"], 0) + 1
        page = order[offset:offset + limit]
        nxt = offset + limit
        answer = {"catalogue_version": self.version, "total": len(order),
                  "results": [dict(self.entries[i]) for i in page], "facets": facets,
                  "next_cursor": encode_cursor(self.version, query_hash, nxt) if nxt < len(order) else None}
        if changed:
            answer["catalogue_changed"] = True
        return answer

    # -- browse -------------------------------------------------------------------------------------------------

    def get(self, address: str) -> dict[str, Any]:
        parse_address(address)
        i = self.by_address.get(address)
        if i is None and address in self.taken_down:
            raise LibraryRefusal("LIBRARY_TAKEN_DOWN", f"{address} was taken down", 410)
        if i is None:
            raise LibraryRefusal("LIBRARY_NOT_FOUND", f"no library file {address}", 404)
        return dict(self.entries[i])

    def by_sha(self, sha256: str) -> dict[str, Any] | None:
        hits = self.by_hash.get(sha256)
        return dict(self.entries[hits[0]]) if hits else None

    def collections(self, kind: str | None = None) -> list[dict[str, Any]]:
        if kind and kind not in KINDS:
            raise _bad(f"kind {kind!r} is not one of the library's kinds")
        return [dict(c) for _, c in sorted(self.cols.items()) if not kind or kind in c["kinds"]]

    def ls(self, address: str, limit: Any = None, cursor: Any = None) -> dict[str, Any]:
        collection, path = parse_address(address, directory_ok=True)
        if not (path == "" or path.endswith("/")):
            raise LibraryRefusal("LIBRARY_ADDRESS_INVALID", "ls takes a folder address ending in /")
        lim = _num(limit, "limit", integer=True)
        lim = LIMIT_DEFAULT if lim is None else int(lim)
        if not 1 <= lim <= LIMIT_MAX:
            raise _bad(f"limit is 1 to {LIMIT_MAX}")
        if not collection:
            dirs = [{"address": f"lib://{c}/", "entries": col["counts"]["entries"]} for c, col in sorted(self.cols.items())]
            return {"catalogue_version": self.version, "dirs": dirs, "entries": [], "next_cursor": None}
        if collection not in self.cols:
            raise LibraryRefusal("LIBRARY_NOT_FOUND", f"no collection {collection}", 404)
        prefix = f"lib://{collection}/{path}"
        dirs: dict[str, int] = {}
        files = []
        for e in self.entries:
            if not e["address"].startswith(prefix):
                continue
            rest = e["address"][len(prefix):]
            if "/" in rest:
                sub = prefix + rest.split("/", 1)[0] + "/"
                dirs[sub] = dirs.get(sub, 0) + 1
            else:
                files.append(e)
        if not dirs and not files:
            raise LibraryRefusal("LIBRARY_NOT_FOUND", f"no library folder {address}", 404)
        query_hash = hashlib.sha256(prefix.encode()).hexdigest()[:16]
        offset = 0
        if cursor:
            doc = decode_cursor(str(cursor))
            if doc["q"] != query_hash:
                raise _bad("the cursor belongs to another folder")
            offset = doc["o"]
        page = files[offset:offset + lim]
        nxt = offset + lim
        return {"catalogue_version": self.version,
                "dirs": [{"address": d, "entries": n} for d, n in sorted(dirs.items())] if offset == 0 else [],
                "entries": [dict(e) for e in page],
                "next_cursor": encode_cursor(self.version, query_hash, nxt) if nxt < len(files) else None}
