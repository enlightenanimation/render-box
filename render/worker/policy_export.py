"""``policy.export``: a policy file (``policy.json`` and ``weights.npz``, written by ``rl.train`` or ``policy.train``)
written as an ONNX model and checked before it goes onto a robot (NumPy and ONNX Runtime, CPU).

    python policy_export.py export <spec json>

The ONNX graph is written byte by byte here (no exporter package): ``obs`` [batch, n] float32, the observation
normalisation (Sub, Div), each layer as MatMul and Add with Tanh after it, then Mul by ``act_scale``, giving
``action`` [batch, act_dim]. Opset 13, so any ONNX runtime on a robot's computer reads it.

The check: ONNX Runtime loads the file and answers ``samples`` observations (drawn around the policy's own
normalisation, or ``observations``, an .npz ``obs`` [N, n] recorded by ``env.rollout``); the largest difference from the
NumPy policy (float64) must stay within ``tolerance`` times the largest action scale; every action is finite and within
its scale; the same input twice gives the same output; and one observation's answer time (median and 99th
percentile over ``timing_calls``) must fit inside one control period at ``control_hz``.

Writes ``out/policy.onnx``, ``out/export.json`` (the graph's names and shapes, the differences, the times),
``out/metrics.json`` (``studio.report.v1``) and ``out/report.json``.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

try:
    from .. import run_record as rr
except ImportError:   # by path (``-I``): the package's module beside the worker folder
    _rr = importlib.util.spec_from_file_location("render_run_record", Path(__file__).resolve().parent.parent / "run_record.py")
    rr = importlib.util.module_from_spec(_rr)
    sys.modules[_rr.name] = rr
    _rr.loader.exec_module(rr)

KIND = "render.policy_export.v1"
OPSET = 13
IR_VERSION = 8
SAMPLES_MAX = 100_000
LAYERS_MAX = 8
FLOAT = 1  # TensorProto.FLOAT


# -- protobuf, the few wire forms ONNX needs ---------------------------------------------------------------------------

def _varint(n: int) -> bytes:
    out = bytearray()
    n &= (1 << 64) - 1
    while True:
        b = n & 0x7F
        n >>= 7
        out.append(b | (0x80 if n else 0))
        if not n:
            return bytes(out)


def _key(field: int, wire: int) -> bytes:
    return _varint(field << 3 | wire)


def _int(field: int, n: int) -> bytes:
    return _key(field, 0) + _varint(n)


def _bytes(field: int, data: bytes) -> bytes:
    return _key(field, 2) + _varint(len(data)) + data


def _str(field: int, text: str) -> bytes:
    return _bytes(field, text.encode())


def tensor(name: str, arr: np.ndarray) -> bytes:
    """TensorProto: dims (1), data_type (2), name (8), raw_data (9, little-endian float32)."""
    a = np.ascontiguousarray(arr, dtype="<f4")
    return b"".join(_int(1, d) for d in a.shape) + _int(2, FLOAT) + _str(8, name) + _bytes(9, a.tobytes())


def value_info(name: str, dims: Sequence[int | str]) -> bytes:
    """ValueInfoProto with a float tensor type: a dim is a number (dim_value) or a name (dim_param)."""
    shape = b"".join(_bytes(1, _int(1, d) if isinstance(d, int) else _str(2, d)) for d in dims)
    tensor_type = _int(1, FLOAT) + _bytes(2, shape)
    return _str(1, name) + _bytes(2, _bytes(1, tensor_type))


def node(op: str, inputs: Sequence[str], outputs: Sequence[str], name: str) -> bytes:
    return b"".join(_str(1, i) for i in inputs) + b"".join(_str(2, o) for o in outputs) + _str(3, name) + _str(4, op)


def model_bytes(layers: Sequence[tuple[np.ndarray, np.ndarray]], mean: np.ndarray, std: np.ndarray,
                scale: np.ndarray, offset: np.ndarray | Sequence[float] | None = None) -> bytes:
    """The policy as an ONNX ModelProto."""
    inits = [tensor("obs_mean", mean), tensor("obs_std", std), tensor("act_scale", scale)]
    nodes = [node("Sub", ["obs", "obs_mean"], ["x_c"], "centre"), node("Div", ["x_c", "obs_std"], ["h0"], "normalise")]
    for k, (w, b) in enumerate(layers):
        inits += [tensor(f"W{k}", w), tensor(f"b{k}", b)]
        nodes += [node("MatMul", [f"h{k}", f"W{k}"], [f"m{k}"], f"matmul{k}"),
                  node("Add", [f"m{k}", f"b{k}"], [f"z{k}"], f"add{k}"),
                  node("Tanh", [f"z{k}"], [f"h{k + 1}"], f"tanh{k}")]
    offset_arr = np.asarray(offset, dtype=np.float64) if offset is not None else None
    if offset_arr is not None and np.any(offset_arr != 0):
        inits.append(tensor("act_offset", offset_arr))
        nodes.append(node("Mul", [f"h{len(layers)}", "act_scale"], ["scaled"], "scale"))
        nodes.append(node("Add", ["scaled", "act_offset"], ["action"], "offset"))
    else:
        nodes.append(node("Mul", [f"h{len(layers)}", "act_scale"], ["action"], "scale"))
    graph = (b"".join(_bytes(1, n) for n in nodes) + _str(2, "render_box_policy")
             + b"".join(_bytes(5, t) for t in inits)
             + _bytes(11, value_info("obs", ["batch", int(len(mean))]))
             + _bytes(12, value_info("action", ["batch", int(len(scale))])))
    opset = _str(1, "") + _int(2, OPSET)
    return _int(1, IR_VERSION) + _str(2, "render-box policy.export") + _bytes(7, graph) + _bytes(8, opset)


# -- the policy ----------------------------------------------------------------------------------------------------

def load_policy(doc_path: str, weights_path: str | None) -> dict[str, Any]:
    try:
        doc = json.loads(Path(doc_path).read_text())
    except (OSError, ValueError) as e:
        P.fail(f"policy.json does not read: {str(e)[:200]}")
    if not isinstance(doc, dict) or doc.get("kind") not in ("mlp", "linear"):
        P.fail("policy.json is an mlp or linear policy (a pd_targets table has no network to export)")
    if doc.get("activation", "tanh") != "tanh":
        P.fail("policy.json activation is tanh")
    weights = weights_path or str(Path(doc_path).with_name(str(doc.get("weights", "weights.npz"))))
    try:
        z = np.load(weights, allow_pickle=False)
    except OSError:
        P.fail("give params.weights, the policy's weights.npz")
    layers = []
    while f"W{len(layers)}" in z.files:
        k = len(layers)
        layers.append((np.asarray(z[f"W{k}"], dtype=np.float64), np.asarray(z[f"b{k}"], dtype=np.float64)))
    if not 1 <= len(layers) <= LAYERS_MAX:
        P.fail(f"weights.npz holds W0, b0 ... for 1 to {LAYERS_MAX} layers")
    for k, (w, b) in enumerate(layers):
        if w.ndim != 2 or b.shape != (w.shape[1],) or (k and w.shape[0] != layers[k - 1][0].shape[1]):
            P.fail(f"weights.npz layer {k}: W {w.shape} and b {b.shape} do not chain")
        if not (np.isfinite(w).all() and np.isfinite(b).all()):
            P.fail(f"weights.npz layer {k} holds a value that is not finite")
    size, act = layers[0][0].shape[0], layers[-1][0].shape[1]
    scale = np.asarray(doc.get("act_scale", []), dtype=np.float64)
    if scale.shape != (act,) or not np.isfinite(scale).all():
        P.fail(f"policy.json act_scale is {act} numbers")
    offset = (np.asarray(doc["act_offset"], dtype=np.float64)
              if "act_offset" in doc and doc["act_offset"] is not None else np.zeros(act, dtype=np.float64))
    if offset.shape != (act,) or not np.isfinite(offset).all():
        P.fail(f"policy.json act_offset is {act} numbers")
    norm = doc.get("obs_norm")
    mean = np.asarray(norm["mean"], dtype=np.float64) if norm else np.zeros(size)
    std = np.asarray(norm["std"], dtype=np.float64) if norm else np.ones(size)
    if mean.shape != (size,) or std.shape != (size,) or not (std > 0).all():
        P.fail(f"policy.json obs_norm is {size} means and {size} positive std")
    return {"doc": doc, "layers": layers, "mean": mean, "std": std, "scale": scale, "offset": offset, "size": size,
            "act": act, "weights": weights}


def forward(pol: Mapping[str, Any], obs: np.ndarray) -> np.ndarray:
    h = (obs - pol["mean"]) / pol["std"]
    for w, b in pol["layers"]:
        h = np.tanh(h @ w + b)
    return h * pol["scale"] + pol.get("offset", 0.0)


def observations(pol: Mapping[str, Any], params: Mapping[str, Any]) -> np.ndarray:
    if params.get("observations"):
        z = np.load(params["observations"], allow_pickle=False)
        if "obs" not in z.files:
            P.fail("params.observations is an .npz holding obs [N, n]")
        obs = np.asarray(z["obs"], dtype=np.float64).reshape(-1, pol["size"]) if z["obs"].size % pol["size"] == 0 \
            else None
        if obs is None or not len(obs) or not np.isfinite(obs).all():
            P.fail(f"params.observations obs is N finite rows of {pol['size']} numbers")
        return obs[:SAMPLES_MAX]
    n = int(params.get("samples", 1024))
    if not 1 <= n <= SAMPLES_MAX:
        P.fail(f"params.samples is 1 to {SAMPLES_MAX:,}")
    rng = np.random.default_rng(int(params.get("seed", 0)))
    return pol["mean"] + 3.0 * pol["std"] * rng.standard_normal((n, pol["size"]))


def _ort() -> Any:
    try:
        import onnxruntime  # noqa: PLC0415
    except ImportError:
        P.fail("this image has no ONNX Runtime (the onnxruntime Python package)", P.NOT_IN_IMAGE)
    return onnxruntime


def checks_doc(inputs: Mapping[str, str], facts: Mapping[str, Any], tol: float, period_us: float) -> dict[str, Any]:
    """``studio.report.v1``: parity and bounds block; timing warns."""
    tool = "render-box policy export v1"
    rows = [rr.check("loads", "blocker", "pass", True, True, tool=tool),
            rr.check("max_abs_diff", "blocker", "pass" if facts["max_abs_diff"] <= tol else "fail",
                     float(facts["max_abs_diff"]), tol, tool=tool),
            rr.check("finite", "blocker", "pass" if facts["finite"] else "fail", facts["finite"], True, tool=tool),
            rr.check("within_scale", "blocker", "pass" if facts["within_scale"] else "fail", facts["within_scale"], True,
                     tool=tool),
            rr.check("repeatable", "blocker", "pass" if facts["repeatable"] else "fail", facts["repeatable"], True,
                     tool=tool),
            rr.check("p99_us", "warning", "pass" if facts["p99_us"] <= period_us else "fail", float(facts["p99_us"]),
                     period_us, tool=tool)]
    quality = {"max_abs_diff": max(0.0, 1.0 - facts["max_abs_diff"] / tol),
               "p99_us": max(0.0, 1.0 - facts["p99_us"] / period_us)}
    doc = rr.metrics_doc("policy.export", inputs=inputs, thresholds={"tolerance": tol, "period_us": period_us},
                         checks=rows, code_digest=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                         quality=quality, extra={"export": dict(facts)})
    problems = rr.metrics_problems(doc)
    if problems:
        P.fail(f"the report breaks its rules: {problems[0]}")
    return doc


def export(spec: Mapping[str, Any]) -> dict[str, Any]:
    started = time.perf_counter()
    params = spec["params"]
    pol = load_policy(params["policy"], params.get("weights"))
    tol_rel = float(params.get("tolerance", 1e-4))
    hz = float(params.get("control_hz", 50.0))
    calls = int(params.get("timing_calls", 1000))
    if not (0 < tol_rel <= 1 and 0 < hz <= 100_000 and 1 <= calls <= 100_000):
        P.fail("params.tolerance is above 0 and at most 1, control_hz above 0, timing_calls 1 to 100,000")
    blob = model_bytes(pol["layers"], pol["mean"], pol["std"], pol["scale"], pol["offset"])
    P.OUT.mkdir(exist_ok=True)
    (P.OUT / "policy.onnx").write_bytes(blob)
    ort = _ort()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 1
    try:
        session = ort.InferenceSession(str(P.OUT / "policy.onnx"), sess_options=opts, providers=["CPUExecutionProvider"])
    except Exception as e:  # noqa: BLE001 - the runtime's own message is the reason
        P.fail(f"ONNX Runtime refused the written model: {str(e)[:300]}")
    obs = observations(pol, params)
    x32 = obs.astype(np.float32)
    got = session.run(["action"], {"obs": x32})[0].astype(np.float64)
    again = session.run(["action"], {"obs": x32})[0].astype(np.float64)
    want = forward(pol, obs)
    diff = np.abs(got - want)
    times = []
    one = x32[:1]
    for _ in range(calls):
        t0 = time.perf_counter()
        session.run(["action"], {"obs": one})
        times.append((time.perf_counter() - t0) * 1e6)
    scale = float(np.abs(pol["scale"]).max()) or 1.0
    facts = {"samples": int(len(obs)), "source": "observations" if params.get("observations") else "drawn",
             "max_abs_diff": float(diff.max()), "mean_abs_diff": float(diff.mean()),
             "worst_action": int(np.unravel_index(int(np.argmax(diff)), diff.shape)[1]),
             "finite": bool(np.isfinite(got).all()),
             "within_scale": bool((np.abs(got - pol["offset"]) <= np.abs(pol["scale"]) * (1 + 1e-6) + 1e-7).all()),
             "repeatable": bool(np.array_equal(got, again)),
             "p50_us": float(np.median(times)), "p99_us": float(np.percentile(times, 99)), "control_hz": hz}
    period_us = 1e6 / hz
    inputs = {Path(p).name: P._sha(Path(p)) for p in (params["policy"], pol["weights"], params.get("observations")) if p}
    metrics = checks_doc(inputs, facts, tol_rel * scale, period_us)
    text = json.dumps(metrics, sort_keys=True, indent=1) + "\n"
    (P.OUT / "metrics.json").write_text(text)
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "metrics.json").write_text(text)
    doc = {"kind": KIND, "onnx": "policy.onnx", "opset": OPSET, "input": {"name": "obs", "shape": ["batch", pol["size"]],
                                                                          "names": pol["doc"].get("obs")},
           "output": {"name": "action", "shape": ["batch", pol["act"]], "scale": pol["scale"].tolist(),
                      "offset": pol["offset"].tolist()},
           "layers": [list(w.shape) for w, _ in pol["layers"]], "bytes": len(blob),
           "sha256": hashlib.sha256(blob).hexdigest(), **facts}
    (P.OUT / "export.json").write_text(json.dumps(doc, sort_keys=True, indent=1))
    report = {"op": "policy.export", "versions": {"onnxruntime": ort.__version__, "numpy": np.__version__},
              "onnx_sha256": doc["sha256"], "max_abs_diff": facts["max_abs_diff"], "p99_us": facts["p99_us"],
              "score": metrics["score"], "verdict": metrics["verdict"], "s_call": round(time.perf_counter() - started, 4),
              "output_hash": hashlib.sha256(blob).hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1))
    return report


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "export":
        print("usage: policy_export.py export <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: export(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
