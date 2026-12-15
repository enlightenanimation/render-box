"""``line.flow``: rows of a serial production or warehouse line over a shift, by discrete events: stations with cycle
times, parallel servers and breakdowns, finite buffers, belts that take time, and items that block and starve.

    python line_flow.py run <spec json>

The LLM writes ``line.json`` (``render.line.v1``)::

    {"schema": "render.line.v1", "shift_s": 28800, "warmup_s": 1800,
     "arrival": {"interval_s": [12, 4]},
     "stations": [{"id": "pick", "cycle_s": [9, 2], "servers": 1, "buffer": 5, "mtbf_s": 3600, "mttr_s": [120, 60]},
                  {"id": "pack", "cycle_s": 11, "servers": 1, "buffer": 3, "transport_s": 6}]}

A time is a number (fixed) or [mean, sd] (a gamma draw: sd 0 is fixed, sd equal to the mean is exponential).
``arrival`` without ``interval_s`` (or ``"saturated": true``) keeps the first station always fed; arrivals wait in an unlimited inbound queue. ``buffer`` is the
room in front of a station, counting items on the belt to it (``transport_s``); a station that finishes an item with
no room downstream holds it, blocked. A breakdown is operation-dependent: an item's cycle draws Poisson(cycle /
``mtbf_s``) failures, each adding a ``mttr_s`` repair. Statistics count from ``warmup_s``.

Rows differ by ``seed`` (``seed + row``). Outputs: ``out/measures.json`` (per row ``throughput_per_h``, ``made``,
``lead_time_mean_s``, ``lead_time_p95_s``, ``wip_mean`` (Little's law), ``bottleneck`` (the station busiest with work
and repairs) and per station ``busy``, ``down``, ``blocked``, ``starved`` shares and ``queue_mean``),
``out/rows.npz`` (``row_id``, ``finish_t`` and ``lead_s`` of each item of the export row, ``throughput_per_h`` a row)
and ``out/report.json``; with ``export_row`` ``out/events.json`` (each item's start and end at each station, for a
Gantt chart, a page or a film of the line).
"""
from __future__ import annotations

import heapq
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

SCHEMA = "render.line.v1"
STATIONS_MAX = 64
ROWS_MAX = 64
EVENTS_MAX = 20_000_000


def _time(v: Any, field: str) -> tuple[float, float]:
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
        return float(v), 0.0
    if (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)
            and v[0] > 0 and v[1] >= 0):
        return float(v[0]), float(v[1])
    P.fail(f"{field} is a time in seconds above 0 or [mean, sd]")


def draw(rng: np.random.Generator, t: tuple[float, float]) -> float:
    mean, sd = t
    if sd <= 0:
        return mean
    shape = (mean / sd) ** 2
    return float(rng.gamma(shape, mean / shape))


def read_line(path: str) -> dict[str, Any]:
    try:
        doc = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"line is not JSON: {str(e)[:200]}")
    if not isinstance(doc, dict) or doc.get("schema") != SCHEMA:
        P.fail(f"line.json is a {SCHEMA} document")
    shift = doc.get("shift_s")
    warm = doc.get("warmup_s", 0)
    if not isinstance(shift, (int, float)) or not shift > 0 or not isinstance(warm, (int, float)) or not 0 <= warm < shift:
        P.fail("shift_s is above 0 and warmup_s 0 to shift_s")
    arrival = doc.get("arrival", {"saturated": True})
    if not isinstance(arrival, dict):
        P.fail("arrival is {interval_s} or {saturated: true}")
    interval = None if arrival.get("saturated") or "interval_s" not in arrival else _time(arrival["interval_s"], "arrival.interval_s")
    stations = doc.get("stations")
    if not isinstance(stations, list) or not 1 <= len(stations) <= STATIONS_MAX:
        P.fail(f"stations lists 1 to {STATIONS_MAX} stations, in flow order")
    out, ids = [], []
    for i, s in enumerate(stations):
        if not isinstance(s, dict) or not isinstance(s.get("id"), str) or s["id"] in ids:
            P.fail(f"stations[{i}] has its own id")
        ids.append(s["id"])
        servers, buffer = s.get("servers", 1), s.get("buffer", 1_000_000)
        if not isinstance(servers, int) or not 1 <= servers <= 100:
            P.fail(f"stations[{i}].servers is 1 to 100")
        if not isinstance(buffer, int) or buffer < 0:
            P.fail(f"stations[{i}].buffer is a whole number of items, 0 or more")
        mtbf = s.get("mtbf_s")
        if mtbf is not None and (not isinstance(mtbf, (int, float)) or mtbf <= 0):
            P.fail(f"stations[{i}].mtbf_s is above 0")
        out.append({"id": s["id"], "cycle": _time(s.get("cycle_s"), f"stations[{i}].cycle_s"), "servers": servers,
                    "buffer": buffer, "mtbf": float(mtbf) if mtbf else None,
                    "mttr": _time(s.get("mttr_s", 60), f"stations[{i}].mttr_s") if mtbf else None,
                    "transport": float(s.get("transport_s", 0))})
        if out[-1]["transport"] < 0:
            P.fail(f"stations[{i}].transport_s is 0 or more")
    return {"shift": float(shift), "warmup": float(warm), "interval": interval, "stations": out}


def run_row(line: Mapping[str, Any], seed: int, keep_events: bool) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    st = line["stations"]
    n = len(st)
    shift, warm = line["shift"], line["warmup"]
    queue = [[] for _ in range(n)]            # items waiting in front of each station (arrival times at the line)
    incoming = [0] * n                        # items on the belt to each station
    idle = [s["servers"] for s in st]
    held: list[list[int]] = [[] for _ in range(n)]   # finished items blocked at each station
    acc = {k: [0.0] * n for k in ("busy", "down", "blocked", "queue")}
    last = [0.0] * n
    blocked_since: dict[tuple[int, int], float] = {}
    events: list[tuple[float, int, str, int, int]] = []
    born: dict[int, float] = {}
    log: list[dict[str, Any]] = []
    done_t, lead = [], []
    counter = 0
    serial = 0

    def push(t: float, kind: str, station: int, item: int) -> None:
        nonlocal counter
        counter += 1
        heapq.heappush(events, (t, counter, kind, station, item))

    def clip(a: float, b: float) -> float:
        return max(0.0, min(b, shift) - max(a, warm))

    def note_queue(s: int, t: float) -> None:
        acc["queue"][s] += len(queue[s]) * clip(last[s], t)
        last[s] = t

    def room(s: int) -> bool:
        return len(queue[s]) + incoming[s] < st[s]["buffer"] + idle[s]

    def start(s: int, t: float) -> None:
        while idle[s] and queue[s]:
            note_queue(s, t)
            item = queue[s].pop(0)
            idle[s] -= 1
            work = draw(rng, st[s]["cycle"])
            repair = 0.0
            if st[s]["mtbf"]:
                for _ in range(int(rng.poisson(work / st[s]["mtbf"]))):
                    repair += draw(rng, st[s]["mttr"])
            acc["busy"][s] += clip(t, t + work + repair) * (work / (work + repair))
            acc["down"][s] += clip(t, t + work + repair) * (repair / (work + repair))
            if keep_events:
                log.append({"item": item, "station": st[s]["id"], "start": round(t, 3), "end": round(t + work + repair, 3)})
            push(t + work + repair, "done", s, item)
            # pull a blocked item from upstream into the room just made
            if s > 0 and held[s - 1]:
                unblock(s - 1, t)

    def unblock(s: int, t: float) -> None:
        while held[s] and (s == n - 1 or room(s + 1)):
            item = held[s].pop(0)
            acc["blocked"][s] += clip(blocked_since.pop((s, item)), t)
            leave(s, item, t)

    def leave(s: int, item: int, t: float) -> None:
        idle[s] += 1
        if s == n - 1:
            if t >= warm:
                done_t.append(t)
                lead.append(t - born[item])
        else:
            incoming[s + 1] += 1
            push(t + st[s]["transport"], "land", s + 1, item)
        start(s, t)
        if s > 0:
            unblock(s - 1, t)

    def new_item(t: float) -> None:
        nonlocal serial
        born[serial] = t
        note_queue(0, t)
        queue[0].append(serial)
        serial += 1
        start(0, t)

    if line["interval"] is None:
        for _ in range(st[0]["servers"] + 1):   # every server busy and one item waiting: the station never starves
            new_item(0.0)
    else:
        push(draw(rng, line["interval"]), "arrive", 0, -1)
    handled = 0
    while events:
        t, _, kind, s, item = heapq.heappop(events)
        if t > shift:
            break
        handled += 1
        if handled > EVENTS_MAX:
            P.fail(f"past {EVENTS_MAX:,} events in one row: shorten shift_s")
        if kind == "arrive":
            new_item(t)
            push(t + draw(rng, line["interval"]), "arrive", 0, -1)
        elif kind == "land":
            incoming[s] -= 1
            note_queue(s, t)
            queue[s].append(item)
            start(s, t)
        elif kind == "done":
            if s < n - 1 and not room(s + 1):
                held[s].append(item)
                blocked_since[(s, item)] = t
            else:
                leave(s, item, t)
            if s == 0 and line["interval"] is None:
                while len(queue[0]) < 1:
                    new_item(t)
    for s in range(n):
        note_queue(s, shift)
        for (bs, _), since in blocked_since.items():
            if bs == s:
                acc["blocked"][s] += clip(since, shift)
    span = shift - warm
    per = {}
    for s in range(n):
        cap = span * st[s]["servers"]
        busy, down, blocked = acc["busy"][s] / cap, acc["down"][s] / cap, acc["blocked"][s] / cap
        per[st[s]["id"]] = {"busy": P._f(busy), "down": P._f(down), "blocked": P._f(blocked),
                            "starved": P._f(max(0.0, 1 - busy - down - blocked)), "queue_mean": P._f(acc["queue"][s] / span)}
    tput = len(done_t) / span * 3600
    lead_arr = np.asarray(lead)
    measures = {"throughput_per_h": P._f(tput), "made": len(done_t),
                "lead_time_mean_s": P._f(lead_arr.mean()) if len(lead_arr) else None,
                "lead_time_p95_s": P._f(np.percentile(lead_arr, 95)) if len(lead_arr) else None,
                "wip_mean": P._f(tput / 3600 * lead_arr.mean()) if len(lead_arr) else None,
                "bottleneck": max(per, key=lambda k: (per[k]["busy"] or 0) + (per[k]["down"] or 0)),
                "stations": per, "diverged": False}
    return {"measures": measures, "done_t": np.asarray(done_t), "lead": lead_arr, "log": log}


def simulate(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    line = read_line(params["line"])
    count = int(params.get("count", 1))
    if not 1 <= count <= ROWS_MAX:
        P.fail(f"params.count is 1 to {ROWS_MAX}")
    row = params.get("export_row")
    if row is not None and not 0 <= int(row) < count:
        P.fail(f"params.export_row is a row index from 0 to {count - 1}")
    base = int(params.get("seed", 0))
    ids = [f"r{i}" for i in range(count)]
    runs = [run_row(line, base + i, row == i) for i in range(count)]
    measured = [r["measures"] for r in runs]
    show = runs[row if row is not None else 0]
    arrays = {"row_id": np.asarray(ids), "finish_t": show["done_t"], "lead_s": show["lead"],
              "throughput_per_h": np.asarray([m["throughput_per_h"] for m in measured], dtype=np.float64)}
    doc = P.measures_bytes(["line"], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    if row is not None:
        (P.OUT / "events.json").write_text(json.dumps({"schema": "render.line_events.v1", "row": ids[row],
                                                       "events": show["log"]}, separators=(",", ":")))
    output = P.arrays_hash(arrays)
    output.update(doc)
    tp = [m["throughput_per_h"] for m in measured]
    report = {"op": "line.flow", "engine": "python discrete events (heapq)", "versions": {"numpy": np.__version__},
              "units": {"time": "s", "throughput": "items per hour"}, "stations": len(line["stations"]),
              "rows": count, "shift_s": line["shift"], "warmup_s": line["warmup"],
              "throughput_per_h": {"mean": P._f(float(np.mean(tp))), "min": P._f(min(tp)), "max": P._f(max(tp))},
              "determinism": "the same file and seed repeat to the bit",
              "s_call": round(time.perf_counter() - started, 4), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "simulate":
        print("usage: line_flow.py simulate <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: simulate(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
