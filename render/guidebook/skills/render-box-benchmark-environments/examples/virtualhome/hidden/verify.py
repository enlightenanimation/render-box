"""Verifier: executes the submitted program on the graph with a minimal EvolvingGraph-style executor and scores
hidden/success.json. Written, not run. The real suite uses virtualhome/simulation/evolving_graph/execution.py (MIT),
which checks far more preconditions (hands, sitting, reachability of containers)."""
import json, re
T = "/tests/assets/"
g = json.load(open(T + "env/graph.json")); goal = {"all": json.load(open(T + "success.json"))["success"]["and"]}
N = {n["id"]: n for n in g["nodes"]}; E = {(e["from_id"], e["relation_type"], e["to_id"]) for e in g["edges"]}
held, near, ok = set(), None, True
def has(i, p): return p in N[i]["properties"]
def st(i, on, off):
    s = N[i]["states"]; s[:] = [x for x in s if x != off] + ([] if on in s else [on])
def closed_container(i):
    return any(r == "INSIDE" and b in N and "CLOSED" in N[b]["states"] for (a, r, b) in E if a == i)
try: lines = open("/home/user/submission/program.txt").read().splitlines()
except OSError: lines = []; ok = False
for ln in lines:
    mt = re.match(r"\[(\w+)\]((?: <\w+> \(\d+\))*)", ln.strip())
    if not mt: ok = False; break
    verb, args = mt.group(1), [int(x) for x in re.findall(r"\((\d+)\)", mt.group(2))]
    if any(a not in N for a in args): ok = False; break
    if verb == "Walk": near = args[0]
    elif verb == "Open" and near == args[0] and has(args[0], "CAN_OPEN"): st(args[0], "OPEN", "CLOSED")
    elif verb == "Close" and near == args[0] and has(args[0], "CAN_OPEN"): st(args[0], "CLOSED", "OPEN")
    elif verb == "Grab" and has(args[0], "GRABBABLE") and not closed_container(args[0]) and len(held) < 2:
        E = {e for e in E if not (e[0] == args[0] and e[1] in ("ON", "INSIDE") and N[e[2]].get("category") != "Rooms")}; held.add(args[0])
    elif verb in ("PutBack", "PutIn") and args[0] in held and near == args[1]:
        if verb == "PutIn" and "CLOSED" in N[args[1]]["states"]: ok = False; break
        E.add((args[0], "ON" if verb == "PutBack" else "INSIDE", args[1])); held.discard(args[0])
    elif verb == "SwitchOn" and near == args[0] and has(args[0], "HAS_SWITCH"): st(args[0], "ON", "OFF")
    elif verb == "SwitchOff" and near == args[0] and has(args[0], "HAS_SWITCH"): st(args[0], "OFF", "ON")
    else: ok = False; break
def true(c):
    if c["atom"] == "edge": return (c["a"], c["relation"], c["b"]) in E
    return c["state"] in N[c["a"]]["states"]
done = [true(c) for c in goal["all"]] if ok else [False]
json.dump({"reward": sum(done) / len(done)}, open("/logs/verifier/reward.json", "w"))   # unverified: ALE's reward path
