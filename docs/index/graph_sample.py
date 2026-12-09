"""Check the knowledge graph against its sources: a seeded sample of edges and nodes, and the precision it shows.

    python3 docs/index/graph_sample.py draw --seed 20261209 > sample.json      # what to check, with each claim's source
    python3 docs/index/graph_sample.py score sample.json verdicts.jsonl        # precision by edge type, licence accuracy

The draw is stratified so every edge type is seen: 100 edges shared out by each type's size, at least
``FLOOR`` of each type that has that many, and 50 nodes at random. Each sampled item carries what it claims (the edge
and its evidence, or the node's summary and licence) and where to check it (the locators of its ends, pinned where the
node has a pin).

A reader (a person, or an agent with ``gh api repos/<owner>/<name>/contents/<path>?ref=<pin>`` and a web reader) opens
each source at its pinned commit and writes one verdict line per item:
``{"key": ..., "verdict": "correct" | "wrong" | "unverifiable", "licence": "correct" | "wrong" | null, "note": ...}``.
``score`` reports the precision of edges by type (correct / (correct + wrong)), how many could not be checked, node
accuracy, and licence accuracy over every licence claim in the sample. The same seed on the same graph draws the same
items, so a later round can check the same items again or draw a fresh seed.
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GRAPH = HERE.parents[1] / "docs" / "graph" / "graph.json"
EDGES, NODES, FLOOR = 100, 50, 3


def draw(seed: int) -> dict:
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in graph["nodes"]}
    rng = random.Random(seed)
    by_type = defaultdict(list)
    for e in graph["edges"]:
        by_type[e["type"]].append(e)
    total = sum(len(v) for v in by_type.values())
    share = {t: max(min(FLOOR, len(v)), round(EDGES * len(v) / total)) for t, v in by_type.items()}
    while sum(share.values()) > EDGES:  # trim the largest share back to the total
        share[max(share, key=share.get)] -= 1

    def where(node_id: str) -> dict:
        n = nodes[node_id]
        return {"id": node_id, "name": n["name"], "locator": n.get("locator"), "pin": n.get("pin")}

    edges = []
    for t in sorted(by_type):
        for e in rng.sample(sorted(by_type[t], key=lambda e: (e["from"], e["to"])), share[t]):
            edges.append({"key": f"edge {e['from']} {e['type']} {e['to']}", "type": e["type"],
                          "evidence": e["evidence"], "from": where(e["from"]), "to": where(e["to"])})
    picked = rng.sample(sorted(nodes), NODES)
    sample_nodes = [{"key": f"node {i}", "type": nodes[i]["type"], "summary": nodes[i].get("summary"),
                     "licence": nodes[i].get("licence"), **where(i)} for i in picked]
    return {"graph_version": graph["version"], "seed": seed, "edges": edges, "nodes": sample_nodes}


def score(sample: dict, verdicts: list[dict]) -> dict:
    said = {v["key"]: v for v in verdicts}
    missing = [i["key"] for i in [*sample["edges"], *sample["nodes"]] if i["key"] not in said]
    if missing:
        raise SystemExit(f"graph_sample: {len(missing)} items have no verdict, e.g. {missing[:3]}")
    per = defaultdict(Counter)
    for e in sample["edges"]:
        per[e["type"]][said[e["key"]]["verdict"]] += 1
    nodes = Counter(said[n["key"]]["verdict"] for n in sample["nodes"])
    lic = Counter(v["licence"] for v in verdicts if v.get("licence"))

    def precision(c: Counter) -> float | None:
        judged = c["correct"] + c["wrong"]
        return round(c["correct"] / judged, 3) if judged else None

    every = sum(per.values(), Counter())
    return {"graph_version": sample["graph_version"], "seed": sample["seed"],
            "edges": {"precision": precision(every), **dict(every),
                      "by_type": {t: {"precision": precision(c), **dict(c)} for t, c in sorted(per.items())}},
            "nodes": {"accuracy": precision(nodes), **dict(nodes)},
            "licences": {"accuracy": precision(lic), **dict(lic)}}


def main(argv: list[str]) -> int:
    if argv[:1] == ["draw"]:
        seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else 20261209
        print(json.dumps(draw(seed), indent=1, ensure_ascii=False))
        return 0
    if argv[:1] == ["score"] and len(argv) == 3:
        sample = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        verdicts = [json.loads(l) for l in Path(argv[2]).read_text(encoding="utf-8").splitlines() if l.strip()]
        print(json.dumps(score(sample, verdicts), indent=1))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
