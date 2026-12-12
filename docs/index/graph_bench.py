"""Score how well a brief in an agent's own words finds the right page: the knowledge-graph retrieval benchmark.

    python3 docs/index/graph_bench.py                          # the dev set on this tree, as a table
    python3 docs/index/graph_bench.py --probes F --engine DIR  # another probe file, or another copy of the engine
    python3 docs/index/graph_bench.py --json                   # the scores as JSON (what build_index.py records)
    python3 docs/index/graph_bench.py --version 1              # round 1's scoring: answerable probes only
    python3 docs/index/graph_bench.py --surface matches        # score the ranked shortlist separately

A probe is ``{name, stratum, brief, expected, path?}``. ``expected`` lists the right answers: a node id
(``method:...``, ``op:...``) or a guide path (``skills/<name>/SKILL.md``); any one counts. A skill's node and its
``SKILL.md`` are the same answer. A merged node keeps its old id in ``formerly``, so a probe written before a merge
still resolves. A multi-hop probe adds ``path``: its first node must be found and every next node must be one typed
edge from the one before, or the probe misses.

Three systems answer every brief, each a ranked list of pages:

- ``agent``: what an agent gets from ``docs_list?q=<brief>`` (``guides.Guides.listing``): the guides holding every
  word, else the ranked candidates, in the order served;
- ``docs_only``: the same call with the knowledge graph taken away (skills, documents and examples only);
- ``bm25``: plain Okapi BM25 (k1 1.2, b 0.75) over the full text of every page both lists can serve.

The default surface is the historical guide list. With --surface matches, agent and docs_only instead use the
ranked matches exactly as served, including an empty shortlist. Missing ranks stay empty even when there are
literal guide hits. BM25 is unchanged. Compare results only within one surface and one version.

Two versions score the same files (``VERSION`` is the current one, recorded in every result). Version 2 adds the
no-answer probe: ``stratum`` ``no_answer`` and ``expected`` ``[]``, a brief nothing in the tree answers. It counts
as found at place 1 only when the system returns nothing (every result fell below its floor), and as a miss when it
returns anything: a perfect index does not invent an answer. BM25 has no floor, so it answers every brief that
shares a word with any page. Version 1, round 1's scoring, leaves the no-answer probes out and scores the rest exactly
as before, so its numbers compare with round 1's.

Scores per system and per stratum: recall@1, recall@5 and MRR over the first ten. A probe that cannot be scored
stops the run instead of counting as a miss: an unknown id, a duplicate name, an empty brief, or a brief that
contains its own answer's name or id (that would test string matching, not finding). Answers are compared as whole
paths, never substrings. Standard library only; the same tree gives the same numbers.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.machinery
import importlib.util
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parents[1]
PROBES = HERE / "graph-probes.json"
SYSTEMS = ("agent", "docs_only", "bm25")
TOP = 10
VERSION = 2
NO_ANSWER = "no_answer"
K1, B = 1.2, 0.75


def engine_dir(root: Path) -> Path:
    """Accept the source engine directory and either the root or render/ in a public checkout."""
    if not (root / "guides.py").is_file() and (root / "render" / "guides.py").is_file():
        return root / "render"
    return root


def load_guides(engine: Path):
    """``guides.py`` of ``engine`` as served, imported under its own package name so two copies never mix."""
    name = "graph_bench_engine_" + hashlib.sha256(str(engine.resolve()).encode()).hexdigest()[:8]
    if name not in sys.modules:
        spec = importlib.machinery.ModuleSpec(name, None, is_package=True)
        spec.submodule_search_locations = [str(engine)]
        sys.modules[name] = importlib.util.module_from_spec(spec)
    writes = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        return importlib.import_module(name + ".guides")
    finally:
        sys.dont_write_bytecode = writes


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def norm(text: str) -> str:
    return " ".join(words(text))


class Bench:
    def __init__(self, engine: Path, surface: str = "legacy") -> None:
        if surface not in ("legacy", "matches"):
            raise ValueError(f"unknown search surface {surface!r}")
        self.surface = surface
        engine = engine_dir(engine)
        self.module = load_guides(engine)
        self.guides = self.module.Guides(engine)
        graph = self.guides.graph
        self.nodes = {n["id"]: n for n in graph["nodes"]}
        self.formerly = {old: n["id"] for n in graph["nodes"] for old in n.get("formerly") or ()}
        self.linked: set[tuple[str, str]] = set()
        for e in graph["edges"]:
            self.linked |= {(e["from"], e["to"]), (e["to"], e["from"])}
        self.bare = self.module.Guides(engine)
        self.bare.__dict__["graph"] = {"nodes": [], "edges": []}  # no graph-derived aliases or profiles either
        self.bare.__dict__["node_rows"] = ()
        self._bm25 = None
        self.guide_pages = {row["path"] for row in self.guides.rows} | {n["page"] for n in self.nodes.values()}

    # -- answers --------------------------------------------------------------------------------------------------

    def node(self, ref: str) -> dict | None:
        return self.nodes.get(self.formerly.get(ref, ref))

    def pages(self, ref: str) -> set[str]:
        """Every page that is the answer ``ref`` names."""
        # Repository and project IDs may themselves end in ".md". Resolve IDs before file suffixes.
        node = self.node(ref)
        if node is None and ref in self.guide_pages:
            m = re.fullmatch(r"skills/([^/]+)/SKILL\.md", ref)
            node = self.node(f"skill:{m.group(1)}") if m else None
            return {ref, *([node["page"]] if node else [])}
        if node is None:
            raise SystemExit(f"graph_bench: no node or standalone guide {ref!r}")
        out = {node["page"]}
        if node["type"] == "skill":
            out.add(f"skills/{node['name']}/SKILL.md")
        return out

    def leaks(self, probe: dict) -> list[str]:
        """Names or ids of the probe's own answers that its brief spells out."""
        brief = f" {norm(probe['brief'])} "
        found = []
        for ref in [*probe["expected"], *(probe.get("path") or ())]:
            node = self.node(ref)
            names = [ref.split(":", 1)[-1].rsplit("/", 1)[-1]] if node else [Path(ref).parent.name or Path(ref).stem]
            if node:
                names.append(node["name"])
            found += [n for n in names if len(norm(n)) >= 4 and f" {norm(n)} " in brief]
        return found

    # -- the three systems ----------------------------------------------------------------------------------------

    def served(self, guides, brief: str) -> list[str]:
        answer = guides.listing(None, brief)
        if self.surface == "matches":
            if "matches" not in answer:
                raise SystemExit("graph_bench: this engine does not expose ranked matches")
            return [row["path"] for row in answer["matches"]]
        return [row["path"] for row in answer["guides"] or answer.get("candidates") or ()]

    def bm25(self, brief: str) -> list[str]:
        if self._bm25 is None:
            docs = {}
            for row in (*self.guides.rows, *self.guides.node_rows):
                docs[row["path"]] = Counter(words(self.guides.read(row["path"]).decode("utf-8")))
            df = Counter(w for bag in docs.values() for w in bag)
            avg = sum(sum(b.values()) for b in docs.values()) / len(docs)
            self._bm25 = (docs, df, avg)
        docs, df, avg = self._bm25
        n, query = len(docs), set(words(brief)) - self.module.STOPWORDS
        scores = []
        for path, bag in docs.items():
            size, s = sum(bag.values()), 0.0
            for w in query:
                f = bag.get(w)
                if f:
                    idf = math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5))
                    s += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * size / avg))
            if s:
                scores.append((-round(s, 9), path))
        return [p for _, p in sorted(scores)[:TOP]]

    def answer(self, system: str, brief: str) -> list[str]:
        if system == "agent":
            return self.served(self.guides, brief)[:TOP]
        if system == "docs_only":
            return self.served(self.bare, brief)[:TOP]
        return self.bm25(brief)

    # -- scoring --------------------------------------------------------------------------------------------------

    def rank(self, probe: dict, found: list[str], system: str) -> int | None:
        """1-based place of the first right answer, or None. A no-answer probe is found at 1 when nothing is."""
        if not probe["expected"]:
            return None if found else 1
        good = set().union(*(self.pages(r) for r in probe["expected"]))
        place = next((i for i, p in enumerate(found, 1) if p in good), None)
        chain = probe.get("path") or ()
        if place and chain:
            if system == "docs_only":
                return None  # without the graph there are no links to follow
            ids = [self.node(r)["id"] for r in chain]
            if any((a, b) not in self.linked for a, b in zip(ids, ids[1:])):
                return None
        return place


def validate(bench: Bench, probes: list[dict], version: int = VERSION) -> None:
    names = Counter(p.get("name") for p in probes)
    bad = [n for n, c in names.items() if c > 1 or not n]
    for p in probes:
        if not str(p.get("brief") or "").strip() or "expected" not in p:
            bad.append(f"{p.get('name')}: empty brief or no expected")
        elif (not p["expected"]) != (p.get("stratum") == NO_ANSWER) or \
                (not p["expected"] and (version < 2 or p.get("path"))):
            bad.append(f"{p.get('name')}: only a version-2 no_answer probe has expected [] (and no path)")
        for ref in [*p.get("expected", ()), *(p.get("path") or ())]:
            bench.pages(ref)  # an unknown id stops here
        if any(bench.node(ref) is None for ref in (p.get("path") or ())):
            bad.append(f"{p.get('name')}: a path must contain only node IDs")
        if bench.leaks(p):
            bad.append(f"{p['name']}: brief names its answer {bench.leaks(p)}")
    if bad:
        raise SystemExit("graph_bench: probes that cannot be scored: " + "; ".join(map(str, bad[:20])))


def score(engine: Path, probes: list[dict], version: int = VERSION, surface: str = "legacy") -> dict[str, Any]:
    """Each system's scores on ``probes``; version 1 leaves the no-answer probes out."""
    if version == 1:
        probes = [p for p in probes if p.get("stratum") != NO_ANSWER]
    bench = Bench(engine, surface)
    validate(bench, probes, version)
    out: dict[str, Any] = {"version": version, "probes": len(probes), "systems": {}}
    if surface != "legacy":
        out["surface"] = surface
    for system in SYSTEMS:
        per: dict[str, list] = {}
        misses = []
        for p in probes:
            place = bench.rank(p, bench.answer(system, p["brief"]), system)
            per.setdefault(p.get("stratum") or "other", []).append(place)
            if not place:
                misses.append(p["name"])
        everything = [x for xs in per.values() for x in xs]
        out["systems"][system] = {"all": metrics(everything),
                                  "by_stratum": {s: metrics(xs) for s, xs in sorted(per.items())},
                                  "missed": sorted(misses)}
    return out


def metrics(places: list[int | None]) -> dict[str, float]:
    n = len(places) or 1
    return {"n": len(places),
            "recall@1": round(sum(1 for p in places if p == 1) / n, 4),
            "recall@5": round(sum(1 for p in places if p and p <= 5) / n, 4),
            "mrr@10": round(sum(1 / p for p in places if p and p <= TOP) / n, 4)}


def scorer_sha256() -> str:
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def read_probes(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    return json.loads(text) if text.lstrip().startswith("[") else [json.loads(l) for l in text.splitlines() if l.strip()]


def table(result: dict) -> str:
    strata = sorted(result["systems"]["agent"]["by_stratum"])
    lines = [f"{'stratum':<12} {'n':>4}  " + "  ".join(f"{s:>22}" for s in SYSTEMS),
             f"{'':<12} {'':>4}  " + "  ".join(f"{'R@1   R@5   MRR':>22}" for _ in SYSTEMS)]
    for key in ["all", *strata]:
        cells = []
        for s in SYSTEMS:
            m = result["systems"][s]["all"] if key == "all" else result["systems"][s]["by_stratum"][key]
            cells.append(f"{m['recall@1']:.2f}  {m['recall@5']:.2f}  {m['mrr@10']:.2f}".rjust(22))
        n = result["systems"]["agent"]["all" if key == "all" else "by_stratum"]
        n = n["n"] if key == "all" else n[key]["n"]
        lines.append(f"{key:<12} {n:>4}  " + "  ".join(cells))
    if result.get("surface"):
        lines.insert(0, f"Search surface {result['surface']}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--probes", type=Path, default=PROBES)
    ap.add_argument("--engine", type=Path, default=ENGINE, help="the engine folder to score (default: this one)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--version", type=int, choices=(1, 2), default=VERSION)
    ap.add_argument("--surface", choices=("legacy", "matches"), default="legacy")
    args = ap.parse_args(argv)
    probes = read_probes(args.probes)
    result = {"scorer_sha256": scorer_sha256(), "probes_sha256": hashlib.sha256(args.probes.read_bytes()).hexdigest(),
              **score(args.engine, probes, args.version, args.surface)}
    print(json.dumps(result, indent=1, sort_keys=True) if args.json else table(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
