# measure.py: each route against the previs numbers.
# Inputs: camera.json (the previs, every frame) and det/<route>_f<NNN>.json (image.detect on the conformed
# 1280x720 frames, labels "a person", "a mannequin" and "a chair"; the clay stand-in is found as a mannequin). Writes out/measure.json and out/measure.png.
import glob, json, os, re
import numpy as np

W, H = 1280.0, 720.0
cam = json.load(open("camera.json"))
frames = cam["frames"]
CHAIR = [(x, y, z) for x in (0.67, 1.13) for y in (3.18, 3.63) for z in (0.0, 0.945)]


def proj(fr, p):
    M = np.array(fr["matrix"])
    pc = np.linalg.inv(M) @ np.array([*p, 1.0])
    z = -pc[2]
    k = fr["lens"] / fr["sensor"]
    return 0.5 + pc[0] / z * k, 0.5 - pc[1] / z * k * 16 / 9


def truth(i):
    fr = frames[i]
    pts = [proj(fr, p) for p in CHAIR]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return {"person": fr["body_box"], "chair": [min(xs), min(ys), max(xs), max(ys)]}


def boxes(d):
    """Accept the shapes image.detect may write: a list, or {detections|boxes...}."""
    out = []
    if isinstance(d, dict):
        if "detections" in d:
            d = d["detections"]
        elif "boxes" in d:
            d = [{"box": b, "score": s, "label": l} for b, s, l in zip(d["boxes"], d.get("scores", []), d.get("labels", []))]
    for e in d:
        b = e.get("box") or e.get("bbox") or e.get("xyxy")
        out.append({"label": str(e.get("label", "")), "score": float(e.get("score", 0)), "box": [float(v) for v in b]})
    return out


def best(dets, words):
    c = [e for e in dets if any(w in e["label"] for w in words)]
    if not c:
        return None
    e = max(c, key=lambda e: e["score"])
    x0, y0, x1, y1 = e["box"]
    if max(x1, y1) > 2:  # pixels
        x0, x1, y0, y1 = x0 / W, x1 / W, y0 / H, y1 / H
    return [x0, y0, x1, y1], e["score"]


det = {}
for p in glob.glob("det/*.json"):
    d = json.load(open(p))
    name = d.get("image", os.path.basename(p)) if isinstance(d, dict) else os.path.basename(p)
    m = re.match(r"([a-z]+)_f(\d+)\.", name)  # sample frames are named <route>_f<NNN>.jpg
    det.setdefault(m.group(1), {})[int(m.group(2))] = boxes(d)

cx = lambda b: (b[0] + b[2]) / 2
hh = lambda b: b[3] - b[1]
ww = lambda b: b[2] - b[0]
res = {"previs": {}, "routes": {}}
samples = sorted({i for r in det.values() for i in r})
res["previs"] = {str(i): {k: [round(v, 4) for v in b] for k, b in truth(i).items()} for i in samples}
t0, t1 = truth(samples[0]), truth(samples[-1])
res["previs_summary"] = {"chair_growth": round(ww(t1["chair"]) / ww(t0["chair"]), 3),
                         "person_cx_first": round(cx(t0["person"]), 3), "person_cx_last": round(cx(t1["person"]), 3),
                         "person_h_first": round(hh(t0["person"]), 3), "person_h_last": round(hh(t1["person"]), 3)}
for r, by in det.items():
    track = []
    for i in samples:
        p = best(by.get(i, []), ("person", "mannequin"))
        c = best(by.get(i, []), ("chair",))
        track.append({"f": i, "person": p and [round(v, 4) for v in p[0]], "person_score": p and round(p[1], 3),
                      "chair": c and [round(v, 4) for v in c[0]], "chair_score": c and round(c[1], 3)})
    errs = [abs(cx(t["person"]) - cx(truth(t["f"])["person"])) for t in track if t["person"]]
    first, last = track[0], track[-1]
    s = {"person_found": f"{len(errs)}/{len(track)}",
         "person_cx_err_mean": round(float(np.mean(errs)), 3) if errs else None,
         "person_cx_err_first": first["person"] and round(cx(first["person"]) - cx(t0["person"]), 3),
         "person_cx_err_last": last["person"] and round(cx(last["person"]) - cx(t1["person"]), 3),
         "person_h_ratio_first": first["person"] and round(hh(first["person"]) / hh(t0["person"]), 3),
         "person_h_ratio_last": last["person"] and round(hh(last["person"]) / hh(t1["person"]), 3)}
    if first["chair"] and last["chair"]:
        s["chair_growth"] = round(ww(last["chair"]) / ww(first["chair"]), 3)
        s["chair_cx_err_first"] = round(cx(first["chair"]) - cx(t0["chair"]), 3)
        s["chair_cx_err_last"] = round(cx(last["chair"]) - cx(t1["chair"]), 3)
    res["routes"][r] = {"summary": s, "track": track}

os.makedirs("out", exist_ok=True)
json.dump(res, open("out/measure.json", "w"), indent=1)
print(json.dumps(res["previs_summary"]))
for r in res["routes"]:
    print(r, json.dumps(res["routes"][r]["summary"]))

# one picture: where she is across the frame, and how wide the chair is (the push in), against the previs.
COL = {"clay": (127, 127, 127), "a": (180, 119, 31), "c": (40, 39, 214), "b": (44, 160, 44), "cclay": (14, 127, 255)}
NAME = {"clay": "clay (detector)", "a": "route A", "c": "route C, repainted ends", "b": "route B",
        "cclay": "route C, clay ends"}
order = [k for k in COL if k in res["routes"]]
chair_w = [ww(truth(i)["chair"]) for i in range(len(frames))]
series = [("where she is: box centre across the frame", lambda fr_i: cx(frames[fr_i]["body_box"]), lambda x: x["person"] and cx(x["person"]), (0.0, 1.0)),
          ("chair width in the frame (the push in)", lambda fr_i: chair_w[fr_i], lambda x: x["chair"] and ww(x["chair"]), (0.0, 0.16))]
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.6), dpi=100)
    t = [i / 24 for i in range(len(frames))]
    for a, (title, tf, rf, ylim) in zip(ax, series):
        a.plot(t, [tf(i) for i in range(len(frames))], color="black", lw=2.5, label="previs numbers")
        for r in order:
            tr = [x for x in res["routes"][r]["track"] if rf(x) is not None]
            b, g, rr = COL[r]
            a.plot([x["f"] / 24 for x in tr], [rf(x) for x in tr], "o-", color=(rr / 255, g / 255, b / 255), ms=4, lw=1.2, label=NAME[r])
        a.set_title(title, fontsize=9); a.set_xlabel("seconds", fontsize=8); a.set_ylim(*ylim); a.grid(alpha=0.3)
        a.tick_params(labelsize=8)
    ax[1].legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig("out/measure.png")
except ImportError:
    import cv2
    W2, H2, P = 480, 360, 44
    panels = []
    for title, tf, rf, (y0, y1) in series:
        im = np.full((H2, W2, 3), 255, np.uint8)
        X = lambda f: int(P + (W2 - P - 12) * f / 143)
        Y = lambda v: int(H2 - P - (H2 - P - 40) * (v - y0) / (y1 - y0))
        for k in range(5):
            yy = Y(y0 + (y1 - y0) * k / 4)
            cv2.line(im, (P, yy), (W2 - 12, yy), (225, 225, 225), 1)
            cv2.putText(im, f"{y0 + (y1 - y0) * k / 4:.2f}", (4, yy + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (90, 90, 90), 1, cv2.LINE_AA)
        for s in range(7):
            xx = X(s * 24 if s < 6 else 143)
            cv2.putText(im, f"{s}s", (xx - 6, H2 - P + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (90, 90, 90), 1, cv2.LINE_AA)
        pts = np.array([[X(i), Y(tf(i))] for i in range(len(frames))], np.int32)
        cv2.polylines(im, [pts], False, (0, 0, 0), 3, cv2.LINE_AA)
        for r in order:
            tr = [x for x in res["routes"][r]["track"] if rf(x) is not None]
            q = np.array([[X(x["f"]), Y(rf(x))] for x in tr], np.int32)
            if len(q):
                cv2.polylines(im, [q], False, COL[r], 2, cv2.LINE_AA)
                for pt in q:
                    cv2.circle(im, tuple(int(v) for v in pt), 4, COL[r], -1, cv2.LINE_AA)
        cv2.putText(im, title, (P, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
        panels.append(im)
    leg = np.full((24, 2 * W2, 3), 255, np.uint8)
    xx = 10
    for name, col in [("previs numbers", (0, 0, 0))] + [(NAME[r], COL[r]) for r in order]:
        cv2.line(leg, (xx, 12), (xx + 22, 12), col, 3)
        cv2.putText(leg, name, (xx + 28, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1, cv2.LINE_AA)
        xx += 40 + 8 * len(name)
    cv2.imwrite("out/measure.png", np.vstack([np.hstack(panels), leg]))
print("chart written")
