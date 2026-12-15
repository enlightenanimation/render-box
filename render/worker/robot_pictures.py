"""Pictures for robot datasets, and a policy that reads them.

``dataset.render`` (``render``) draws the pictures of a recorded dataset, from any simulator:

- ``params.record`` (a record ``.npz`` with ``states`` [episode, step, nq + nv], as ``env.rollout`` with ``record:
  states``, ``demo.generate`` or ``dataset.read`` write it) and ``params.model`` (an environment package ``.zip`` or an
  MJCF ``.xml``): MuJoCo's own renderer sets each state and draws it from ``params.camera_name`` (default the free
  camera). ``out/record.npz`` is the record with ``images`` [episode, step, height, width, 3] beside it: ``images[e, t]``
  shows the state after action ``t``.
- ``params.points`` (``points.npz``: ``points`` [frame, point, 3], optional ``groups`` [point] and ``radius`` [point],
  the form ``labels.points`` reads, written by any particle, cloth, molecule, orbit or soft-body simulator) and
  ``params.camera`` (the ``labels.points`` camera): every point is a shaded disc of its radius, nearest in front, so the
  pictures, ``out/masks.npz`` (``instance`` [frame, h, w] group or -1, ``depth``) and the ``labels.points`` labels from
  the same camera line up pixel for pixel.
- ``params.field`` (``field.npz``: ``field`` [frame, rows, cols], a heat, wave or concentration grid): each frame mapped
  through one colour scale fixed over the whole run.

Every source also writes ``out/sheet.png`` (a contact sheet of up to 16 pictures) and ``out/report.json``.

``policy.chunks`` (``chunks``) trains a picture-and-action-chunk policy on a CPU: a small convolution encoder (two
layers, written in NumPy with its own backward pass) reads ``images[t]`` (one camera, or up to 8 cameras as
``[episode, step, camera, h, w, c]``, their channels stacked as ALOHA-style rigs record them), joins ``observations[t + 1]`` and predicts
the next ``chunk`` actions ``actions[t + 1 .. t + chunk]`` (behaviour cloning with action chunks; the actions past an
episode's end are masked). ``out/policy.json`` is the policy contract with ``kind: conv_chunk`` and its ``image``
input; ``out/weights.npz``; ``out/training.json`` holds the loss curve and the held-out error. A runner runs the first
action of each new chunk or averages the chunks that cover a step (``temporal_ensemble``).
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
import zipfile
import zlib
from pathlib import Path
from typing import Any, Mapping

KIND_RENDER = "render.dataset_render.v1"
KIND_CHUNKS = "render.policy_chunks.v1"
RENDER_PARAMS = {"record", "model", "env", "camera_name", "points", "camera", "field", "width", "height", "stride",
                 "episodes"}
CHUNK_MAX = 128
CHUNK_PARAMS = {"record", "chunk", "epochs", "lr", "hidden", "channels", "image_size", "batch", "seed", "holdout"}
PICTURES_MAX = 20_000
PIXELS_MAX = 512 * 512


class Absent(Exception):
    """The image lacks a library."""


class Refusal(Exception):
    """The request is outside what this operation does."""


class Failure(Exception):
    """The work ran and did not finish."""


def _np() -> Any:
    try:
        import numpy  # noqa: PLC0415
    except ImportError:
        raise Absent("this image has no numpy") from None
    return numpy


def png(path: Path, rgb: Any) -> None:
    """A plain 8-bit RGB PNG (no imaging library)."""
    np = _np()
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    h, w = rgb.shape[:2]
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(tag: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def sheet(pictures: Any) -> Any:
    np = _np()
    pick = pictures[np.linspace(0, len(pictures) - 1, min(16, len(pictures))).astype(int)]
    cols = min(4, len(pick))
    rows = -(-len(pick) // cols)
    h, w = pick.shape[1:3]
    out = np.zeros((rows * h, cols * w, 3), dtype=np.uint8)
    for k, picture in enumerate(pick):
        out[(k // cols) * h:(k // cols + 1) * h, (k % cols) * w:(k % cols + 1) * w] = picture
    return out


# A perceptually even scale (viridis at nine stops), interpolated.
SCALE = [(68, 1, 84), (71, 44, 122), (59, 81, 139), (44, 113, 142), (33, 144, 141), (39, 173, 129),
         (92, 200, 99), (170, 220, 50), (253, 231, 37)]


def colour(np: Any, unit: Any) -> Any:
    stops = np.asarray(SCALE, dtype=float)
    x = np.clip(unit, 0, 1) * (len(stops) - 1)
    lo = np.floor(x).astype(int).clip(0, len(stops) - 2)
    f = (x - lo)[..., None]
    return (stops[lo] * (1 - f) + stops[lo + 1] * f).round().astype(np.uint8)


GROUP_COLOURS = [(230, 85, 13), (49, 130, 189), (49, 163, 84), (117, 107, 177), (222, 45, 38), (253, 174, 107),
                 (99, 99, 99), (158, 202, 225)]


def draw_points(np: Any, camera: Any, points: Any, groups: Any, radius: Any) -> tuple[Any, Any, Any]:
    """One frame: discs far to near, shaded by depth; the group under each pixel and its depth."""
    h, w = camera.height, camera.width
    picture = np.full((h, w, 3), 245, dtype=np.uint8)
    instance = np.full((h, w), -1, dtype=np.int32)
    depth_map = np.full((h, w), np.inf)
    uv, depth = camera.project(points)
    seen = depth > 1e-6
    near, far = (depth[seen].min(), depth[seen].max()) if seen.any() else (1.0, 1.0)
    ys, xs = np.mgrid[0:h, 0:w]
    for i in np.argsort(-np.where(seen, depth, -np.inf)):
        if not seen[i]:
            continue
        r = max(camera.focal * radius[i] / depth[i], 0.5)
        x0, x1 = int(max(uv[i, 0] - r, 0)), int(min(uv[i, 0] + r + 1, w))
        y0, y1 = int(max(uv[i, 1] - r, 0)), int(min(uv[i, 1] + r + 1, h))
        if x0 >= x1 or y0 >= y1:
            continue
        inside = (xs[y0:y1, x0:x1] + 0.5 - uv[i, 0]) ** 2 + (ys[y0:y1, x0:x1] + 0.5 - uv[i, 1]) ** 2 <= r * r
        shade = 1.0 - 0.45 * (depth[i] - near) / max(far - near, 1e-9)
        base = np.asarray(GROUP_COLOURS[int(groups[i]) % len(GROUP_COLOURS)], dtype=float) * shade
        picture[y0:y1, x0:x1][inside] = base.round().astype(np.uint8)
        instance[y0:y1, x0:x1][inside] = int(groups[i])
        depth_map[y0:y1, x0:x1][inside] = depth[i]
    return picture, instance, depth_map


def _load_model(path: Path, work: Path) -> tuple[Any, Any]:
    import mujoco  # noqa: PLC0415

    if path.suffix.lower() == ".xml":
        return mujoco, mujoco.MjModel.from_xml_path(str(path))
    if path.suffix.lower() != ".zip":
        raise Refusal("params.model is an environment package .zip or an MJCF .xml")
    with zipfile.ZipFile(path) as bundle:
        for name in bundle.namelist():
            if name.startswith("/") or ".." in Path(name).parts:
                raise Refusal(f"the package names a path outside itself: {name}")
        bundle.extractall(work)
    found = sorted(work.rglob("env/env.json"), key=lambda p: len(p.parts))
    if not found:
        raise Refusal("the package holds no env/env.json")
    sys.path.insert(0, str(Path(__file__).parent))
    import rbenv  # noqa: PLC0415

    try:
        return mujoco, rbenv.Core(found[0].parent.parent).model
    except rbenv.Unsupported as error:
        raise Refusal(str(error)) from None


def _env_points(np: Any, params: Mapping[str, Any]) -> dict[str, Any]:
    """A record of another simulator's states, drawn as points: its step adapter (``params.env``, a
    ``render.sim_env.v1`` .json) puts each state back and names the bodies."""
    if "record" not in params or "model" in params:
        raise Refusal("params.env draws params.record's states through its step adapter, in place of params.model")
    sys.path.insert(0, str(Path(__file__).parent))
    import sim_env  # noqa: PLC0415

    try:
        env = sim_env.load(Path(str(params["env"])), Path("work/sim"))
        with np.load(str(params["record"])) as bundle:
            if "states" not in bundle.files:
                raise Refusal("params.record holds states; record them with env.rollout record: states")
            arrays = sim_env.record_points(env, bundle["states"])
    except sim_env.Unsupported as error:
        raise Refusal(f"params.env: {error}") from None
    Path("work").mkdir(exist_ok=True)
    np.savez(Path("work/env_points.npz"), **arrays)
    return {**{k: v for k, v in params.items() if k not in ("record", "env")}, "points": "work/env_points.npz"}


def render(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/record.npz`` or ``out/images.npz``, ``out/masks.npz`` (points), ``out/sheet.png``, ``out/report.json``."""
    unknown = sorted(set(params) - RENDER_PARAMS)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not one of dataset.render's")
    np = _np()
    if "env" in params:
        params = _env_points(np, params)
    sources = [name for name in ("record", "points", "field") if name in params]
    if len(sources) != 1:
        raise Refusal("give one of params.record (with params.model), params.points (with params.camera) or "
                      "params.field")
    source = sources[0]
    width, height = int(params.get("width", 128)), int(params.get("height", 96))
    if not (8 <= width and 8 <= height and width * height <= PIXELS_MAX):
        raise Refusal(f"params.width × params.height is at least 8 × 8 and at most {PIXELS_MAX:,} pixels")
    stride = max(1, int(params.get("stride", 1)))
    out = Path("out")
    out.mkdir(exist_ok=True)
    report: dict[str, Any] = {"kind": KIND_RENDER, "source": source, "width": width, "height": height,
                              "stride": stride, "numpy": np.__version__}
    if source == "record":
        if "model" not in params:
            raise Refusal("params.record pictures need params.model (the package or MJCF the states belong to)")
        try:
            mujoco, model = _load_model(Path(str(params["model"])), Path("work/model"))
        except ImportError:
            raise Absent("this image has no mujoco") from None
        except ValueError as error:
            raise Refusal(f"params.model did not load: {str(error)[:300]}") from None
        with np.load(str(params["record"])) as bundle:
            record = {name: bundle[name] for name in bundle.files}
        states = record.get("states")
        if states is None or states.ndim != 3 or states.shape[2] != model.nq + model.nv:
            raise Refusal(f"params.record holds states [episode, step, {model.nq + model.nv}] (nq + nv of the model); "
                          "record them with env.rollout record: states")
        episodes = min(len(states), int(params.get("episodes", len(states))))
        steps = list(range(0, states.shape[1], stride))
        if episodes * len(steps) > PICTURES_MAX:
            raise Refusal(f"{episodes * len(steps):,} pictures: at most {PICTURES_MAX:,} a call (raise params.stride)")
        glob = model.vis.global_
        glob.offwidth, glob.offheight = max(int(glob.offwidth), width), max(int(glob.offheight), height)
        try:
            renderer = mujoco.Renderer(model, height, width)
        except Exception as error:  # noqa: BLE001 - the renderer's own message names the missing GL platform
            raise Failure(f"no offscreen renderer on this machine: {str(error)[:300]}") from None
        camera = params.get("camera_name", -1)
        if camera != -1 and mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_CAMERA, str(camera)) < 0:
            raise Refusal(f"params.camera_name {camera!r} is not a camera of the model")
        data = mujoco.MjData(model)
        images = np.zeros((episodes, len(steps), height, width, 3), dtype=np.uint8)
        drawn = 0
        for e in range(episodes):
            for k, t in enumerate(steps):
                state = states[e, t]
                if not np.all(np.isfinite(state)):
                    continue                     # padding after the episode ended stays black
                data.qpos[:], data.qvel[:] = state[:model.nq], state[model.nq:]
                mujoco.mj_forward(model, data)
                renderer.update_scene(data, camera=camera)
                images[e, k] = renderer.render()
                drawn += 1
        renderer.close()
        record = {**record, "images": images, "image_steps": np.asarray(steps, dtype=np.int64)}
        np.savez_compressed(out / "record.npz", **record)
        pictures = images.reshape(-1, height, width, 3)
        report.update({"episodes": episodes, "pictures": drawn, "mujoco": mujoco.__version__,
                       "camera": "free" if camera == -1 else camera})
        written = images
    elif source == "points":
        sys.path.insert(0, str(Path(__file__).parent))
        import robot_tools  # noqa: PLC0415

        if "camera" not in params:
            raise Refusal("params.points pictures need params.camera (the labels.points camera .json)")
        try:
            spec = json.loads(Path(str(params["camera"])).read_text())
        except (OSError, ValueError):
            raise Refusal("params.camera is a .json camera") from None
        try:
            camera = robot_tools.Camera({**spec, "width": width, "height": height})
        except robot_tools.Refusal as error:
            raise Refusal(str(error)) from None
        with np.load(str(params["points"])) as bundle:
            if "points" not in bundle.files:
                raise Refusal("params.points holds points [frame, point, 3]")
            points = bundle["points"].astype(float)
            n = points.shape[1] if points.ndim == 3 else 0
            groups = bundle["groups"].astype(int) if "groups" in bundle.files else np.arange(n)
            radius = bundle["radius"].astype(float) if "radius" in bundle.files else None
        if points.ndim != 3 or points.shape[2] != 3 or len(groups) != n:
            raise Refusal("params.points holds points [frame, point, 3] and groups [point]")
        if radius is None:
            span = float(np.ptp(points[0], axis=0).max()) if n > 1 else 1.0
            radius = np.full(n, max(span, 1e-6) / (4 * max(n, 1) ** (1 / 3)))
        frames = list(range(0, len(points), stride))
        if len(frames) > PICTURES_MAX or len(frames) * n > 50_000_000:
            raise Refusal(f"{len(frames):,} frames of {n:,} points: at most {PICTURES_MAX:,} frames and 50,000,000 "
                          "point draws a call (raise params.stride)")
        images = np.zeros((len(frames), height, width, 3), dtype=np.uint8)
        instance = np.zeros((len(frames), height, width), dtype=np.int32)
        depth = np.zeros((len(frames), height, width), dtype=np.float32)
        for k, f in enumerate(frames):
            images[k], instance[k], depth[k] = draw_points(np, camera, points[f], groups, radius)
        np.savez_compressed(out / "images.npz", images=images, frames=np.asarray(frames, dtype=np.int64))
        np.savez_compressed(out / "masks.npz", instance=instance, depth=depth)
        pictures = images
        report.update({"frames": len(frames), "points": n, "groups": int(groups.max()) + 1 if n else 0})
        written = images
    else:
        with np.load(str(params["field"])) as bundle:
            if "field" not in bundle.files:
                raise Refusal("params.field holds field [frame, rows, cols]")
            field = bundle["field"].astype(float)
        if field.ndim != 3 or not np.isfinite(field).any():
            raise Refusal("params.field holds field [frame, rows, cols] with finite values")
        frames = list(range(0, len(field), stride))
        if len(frames) > PICTURES_MAX:
            raise Refusal(f"{len(frames):,} frames: at most {PICTURES_MAX:,} a call (raise params.stride)")
        lo, hi = float(np.nanmin(field)), float(np.nanmax(field))
        rows = (np.arange(height) * field.shape[1] / height).astype(int)
        cols = (np.arange(width) * field.shape[2] / width).astype(int)
        grid = field[frames][:, rows][:, :, cols]
        images = colour(np, (grid - lo) / max(hi - lo, 1e-12))
        images[~np.isfinite(grid)] = 0
        np.savez_compressed(out / "images.npz", images=images, frames=np.asarray(frames, dtype=np.int64))
        pictures = images
        report.update({"frames": len(frames), "scale": [lo, hi], "colour_scale": "viridis, fixed over the run"})
        written = images
    png(out / "sheet.png", sheet(pictures))
    report["output_hash"] = hashlib.sha256(np.ascontiguousarray(written).tobytes()).hexdigest()
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"source": source, "pictures": int(len(pictures))}


# ---- policy.chunks: a convolution encoder and action chunks, in NumPy -------------------------------------------


def im2col(np: Any, x: Any, k: int, stride: int) -> tuple[Any, int, int]:
    """[n, c, h, w] to [n, oh, ow, c·k·k] patches (no padding)."""
    n, c, h, w = x.shape
    oh, ow = (h - k) // stride + 1, (w - k) // stride + 1
    s = x.strides
    patches = np.lib.stride_tricks.as_strided(x, (n, c, oh, ow, k, k), (s[0], s[1], s[2] * stride, s[3] * stride,
                                                                       s[2], s[3]))
    return patches.transpose(0, 2, 3, 1, 4, 5).reshape(n, oh, ow, c * k * k), oh, ow


def col2im(np: Any, cols: Any, shape: tuple[int, ...], k: int, stride: int) -> Any:
    n, c, h, w = shape
    oh, ow = cols.shape[1:3]
    cols = cols.reshape(n, oh, ow, c, k, k)
    out = np.zeros(shape)
    for i in range(k):
        for j in range(k):
            out[:, :, i:i + stride * oh:stride, j:j + stride * ow:stride] += cols[:, :, :, :, i, j].transpose(0, 3, 1, 2)
    return out


class ChunkNet:
    """conv(k5, s2) → relu → conv(k3, s2) → relu → flatten ⊕ observations → tanh MLP → chunk × action (tanh)."""

    CONV = ((5, 2), (3, 2))

    def __init__(self, np: Any, rng: Any, size: int, channels: int, conv: list[int], n_obs: int, hidden: list[int],
                 out: int) -> None:
        self.np = np
        self.params: dict[str, Any] = {}
        c, s = channels, size
        for k, ((ksize, stride), width) in enumerate(zip(self.CONV, conv)):
            self.params[f"C{k}"] = rng.standard_normal((c * ksize * ksize, width)) * (2 / (c * ksize * ksize)) ** 0.5
            self.params[f"c{k}"] = np.zeros(width)
            c, s = width, (s - ksize) // stride + 1
        if s < 1:
            raise Refusal("params.image_size is too small for the two convolution layers (at least 16)")
        self.flat = c * s * s
        sizes = [self.flat + n_obs, *hidden, out]
        for k in range(len(sizes) - 1):
            scale = 0.01 if k == len(sizes) - 2 else (1 / sizes[k]) ** 0.5
            self.params[f"W{k}"] = rng.standard_normal((sizes[k], sizes[k + 1])) * scale
            self.params[f"b{k}"] = np.zeros(sizes[k + 1])
        self.layers = len(sizes) - 1

    def forward(self, image: Any, obs: Any) -> tuple[Any, dict[str, Any]]:
        np, p, cache = self.np, self.params, {}
        x = image
        for k, (ksize, stride) in enumerate(self.CONV):
            cols, oh, ow = im2col(np, np.ascontiguousarray(x), ksize, stride)
            z = cols @ p[f"C{k}"] + p[f"c{k}"]
            cache[f"conv{k}"] = (x.shape, cols, z)
            x = np.maximum(z, 0).transpose(0, 3, 1, 2)
        h = np.concatenate([x.reshape(len(x), -1), obs], axis=1)
        cache["conv_out"] = x.shape
        acts = [h]
        for k in range(self.layers):
            h = h @ p[f"W{k}"] + p[f"b{k}"]
            h = np.tanh(h)
            acts.append(h)
        cache["acts"] = acts
        return h, cache

    def backward(self, cache: Mapping[str, Any], grad: Any) -> dict[str, Any]:
        np, p, g = self.np, self.params, {}
        acts = cache["acts"]
        for k in reversed(range(self.layers)):
            grad = grad * (1 - acts[k + 1] ** 2)
            g[f"W{k}"], g[f"b{k}"] = acts[k].T @ grad, grad.sum(axis=0)
            grad = grad @ p[f"W{k}"].T
        grad = grad[:, :self.flat].reshape(cache["conv_out"])
        for k in reversed(range(len(self.CONV))):
            ksize, stride = self.CONV[k]
            shape, cols, z = cache[f"conv{k}"]
            gz = grad.transpose(0, 2, 3, 1) * (z > 0)
            g[f"C{k}"] = cols.reshape(-1, cols.shape[-1]).T @ gz.reshape(-1, gz.shape[-1])
            g[f"c{k}"] = gz.sum(axis=(0, 1, 2))
            if k:
                grad = col2im(np, gz @ p[f"C{k}"].T, shape, ksize, stride)
        return g


def _shrink(np: Any, images: Any, size: int) -> Any:
    """[..., h, w, c] uint8 to [..., c, size, size] floats in [0, 1] (area mean, then nearest)."""
    h, w = images.shape[-3:-1]
    rows = (np.arange(size) * h / size).astype(int)
    cols = (np.arange(size) * w / size).astype(int)
    small = images[..., rows, :, :][..., cols, :].astype(np.float32) / 255.0
    return np.moveaxis(small, -1, -3)


def _views(np: Any, images: Any, size: int, cameras: int) -> Any:
    """[n, (camera,) h, w, c] pictures to [n, cameras x c, size, size]: each camera's channels side by side."""
    x = _shrink(np, images, size)
    return x.reshape(x.shape[0], -1, size, size) if cameras else x


def chunks(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``out/policy.json``, ``out/weights.npz`` and ``out/training.json``."""
    unknown = sorted(set(params) - CHUNK_PARAMS)
    if unknown:
        raise Refusal(f"params.{unknown[0]} is not one of policy.chunks'")
    np = _np()
    with np.load(str(params["record"])) as bundle:
        record = {name: bundle[name] for name in bundle.files}
    for name in ("images", "observations", "actions"):
        if name not in record:
            raise Refusal(f"params.record holds no {name}: draw images with dataset.render, observations and "
                          "actions with env.rollout record: states or demo.generate")
    images, obs, actions = record["images"], record["observations"].astype(float), record["actions"].astype(float)
    if images.ndim not in (5, 6) or images.shape[-1] not in (1, 3) or obs.ndim != 3 or actions.ndim != 3:
        raise Refusal("params.record: images [episode, step, h, w, 3] or [episode, step, camera, h, w, 3], "
                      "observations [episode, step + 1, n], actions [episode, step, a]")
    cameras = int(images.shape[2]) if images.ndim == 6 else 0
    if cameras > 8:
        raise Refusal("params.record images hold at most 8 cameras")
    steps_taken = record.get("image_steps", np.arange(images.shape[1]))
    E, A = actions.shape[0], actions.shape[2]
    chunk = int(params.get("chunk", 8))
    size = int(params.get("image_size", 32))
    if not (1 <= chunk <= CHUNK_MAX and 16 <= size <= 96):
        raise Refusal(f"params.chunk is 1 to {CHUNK_MAX} and params.image_size 16 to 96")
    rows = []
    for e in range(E):
        done = np.isfinite(actions[e]).all(axis=1)
        last = int(done.sum())
        for k, t in enumerate(steps_taken):
            if t + 1 < last and np.isfinite(obs[e, t + 1]).all():
                rows.append((e, k, int(t)))
    if len(rows) < 8:
        raise Refusal(f"{len(rows)} usable pictures: policy.chunks needs at least 8 (a picture with a next action)")
    target = np.zeros((len(rows), chunk, A))
    mask = np.zeros((len(rows), chunk, 1))
    for r, (e, _, t) in enumerate(rows):
        span = actions[e, t + 1:t + 1 + chunk]
        good = np.isfinite(span).all(axis=1)
        n = int(good.sum()) if good.all() else int(np.argmin(good))
        target[r, :n], mask[r, :n] = span[:n], 1
    x_img = _views(np, np.stack([images[e, k] for e, k, _ in rows]), size, cameras)
    x_obs = np.stack([obs[e, t + 1] for e, _, t in rows])
    mean, std = x_obs.mean(axis=0), x_obs.std(axis=0) + 1e-6
    flat_actions = actions[np.isfinite(actions).all(axis=2)]
    offset = (flat_actions.max(axis=0) + flat_actions.min(axis=0)) / 2
    scale = (flat_actions.max(axis=0) - flat_actions.min(axis=0)) / 2 * 1.05 + 1e-6
    y = (target - offset) / scale
    seed = int(params.get("seed", 0))
    rng = np.random.default_rng(seed)
    episodes = rng.permutation(E)
    held = set(episodes[:max(1, int(round(E * float(params.get("holdout", 0.2)))))].tolist()) if E > 1 else set()
    train_rows = np.array([r for r, (e, _, _) in enumerate(rows) if e not in held])
    test_rows = np.array([r for r, (e, _, _) in enumerate(rows) if e in held])
    conv = [int(c) for c in params.get("channels", [8, 16])][:2]
    hidden = [int(h) for h in params.get("hidden", [64])]
    net = ChunkNet(np, rng, size, x_img.shape[1], conv, x_obs.shape[1], hidden, chunk * A)
    lr, epochs, batch = float(params.get("lr", 3e-3)), int(params.get("epochs", 60)), int(params.get("batch", 32))
    if epochs * len(train_rows) > 2_000_000:
        raise Refusal("params.epochs × pictures is at most 2,000,000 a call")
    m1 = {k: np.zeros_like(v) for k, v in net.params.items()}
    m2 = {k: np.zeros_like(v) for k, v in net.params.items()}

    def loss_of(sel: Any) -> float:
        if not len(sel):
            return float("nan")
        pred, _ = net.forward(x_img[sel], (x_obs[sel] - mean) / std)
        err = (pred.reshape(-1, chunk, A) - y[sel]) * scale * mask[sel]
        return float((err ** 2).sum() / max(mask[sel].sum() * A, 1))

    curve, start, t_adam = [], loss_of(train_rows), 0
    for _ in range(epochs):
        order = rng.permutation(train_rows)
        for b in range(0, len(order), batch):
            sel = order[b:b + batch]
            pred, cache = net.forward(x_img[sel], (x_obs[sel] - mean) / std)
            diff = (pred.reshape(-1, chunk, A) - y[sel]) * mask[sel]
            grads = net.backward(cache, (2 * diff / max(mask[sel].sum() * A, 1)).reshape(len(sel), -1))
            t_adam += 1
            for k, g in grads.items():
                m1[k] = 0.9 * m1[k] + 0.1 * g
                m2[k] = 0.999 * m2[k] + 0.001 * g * g
                net.params[k] -= lr * (m1[k] / (1 - 0.9 ** t_adam)) / (np.sqrt(m2[k] / (1 - 0.999 ** t_adam)) + 1e-8)
        curve.append(loss_of(train_rows))
    out = Path("out")
    out.mkdir(exist_ok=True)
    np.savez(out / "weights.npz", **net.params)
    policy = {"kind": "conv_chunk", "obs": "observations", "act_dim": A, "chunk": chunk, "hidden": hidden,
              "activation": "tanh", "weights": "weights.npz",
              "image": {"key": "images", "size": size, "channels": int(x_img.shape[1]), "scale": "pixel / 255",
                        "resize": "nearest", "cameras": max(cameras, 1),
                        "layout": "[camera, h, w, c], channels camera by camera" if cameras else "[h, w, c]"},
              "conv": [{"kernel": k, "stride": s, "out": c, "activation": "relu"} for (k, s), c in zip(ChunkNet.CONV, conv)],
              "obs_norm": {"mean": mean.tolist(), "std": std.tolist()}, "act_scale": scale.tolist(),
              "act_offset": offset.tolist(), "temporal_ensemble": 0.01, "made_by": "policy.chunks",
              "reads": "images[t] with observations[t + 1]; answers actions[t + 1 .. t + chunk]"}
    (out / "policy.json").write_text(json.dumps(policy, indent=1, sort_keys=True) + "\n")
    digest = hashlib.sha256()
    for name in sorted(net.params):
        digest.update(name.encode() + np.ascontiguousarray(net.params[name]).tobytes())
    training = {"kind": KIND_CHUNKS, "pictures": len(rows), "train_pictures": int(len(train_rows)),
                "heldout_pictures": int(len(test_rows)), "heldout_episodes": sorted(int(e) for e in held),
                "start_loss": start, "final_loss": curve[-1] if curve else start, "curve": curve,
                "heldout_loss": loss_of(test_rows), "seed": seed, "numpy": np.__version__,
                "output_hash": digest.hexdigest()}
    (out / "training.json").write_text(json.dumps(training, indent=1, sort_keys=True) + "\n")
    return {"pictures": len(rows), "final_loss": training["final_loss"], "heldout_loss": training["heldout_loss"]}


def act(policy_dir: Path, image: Any, observation: Any) -> Any:
    """The chunk [chunk, action] a ``policy.chunks`` policy answers for one picture and observation."""
    np = _np()
    policy = json.loads((policy_dir / "policy.json").read_text())
    with np.load(policy_dir / policy["weights"]) as bundle:
        weights = {name: bundle[name] for name in bundle.files}
    net = ChunkNet.__new__(ChunkNet)
    net.np, net.params = np, weights
    net.layers = sum(1 for name in weights if name.startswith("W"))
    net.flat = weights["W0"].shape[0] - len(policy["obs_norm"]["mean"])
    image = np.asarray(image)
    x = _views(np, image[None], policy["image"]["size"], int(image.ndim == 4))
    o = (np.asarray(observation, dtype=float)[None] - policy["obs_norm"]["mean"]) / policy["obs_norm"]["std"]
    pred, _ = net.forward(x, o)
    return pred.reshape(policy["chunk"], policy["act_dim"]) * policy["act_scale"] + policy["act_offset"]
