"""``dataset.labels``: a labelled picture set from one MuJoCo model. Each picture is one state seen by one of the
model's cameras. The states come from a ``physics.run`` trace, or are drawn here from a seeded recipe that scatters
the free bodies over a box and lets them settle. The labels are exact because they are computed, not drawn: one ray
a pixel through MuJoCo's own ray caster (``mj_multiRay``) gives the geom and the depth at every pixel, so the
instance mask, the box, the visible share and the pose of every object follow from the model's own numbers. The
colour picture is MuJoCo's renderer. One zip holds the pictures and three label forms: COCO, YOLO and a BOP scene.
MuJoCo C, numpy and Pillow only."""
from __future__ import annotations

import ctypes.util
import hashlib
import io
import json
import os
import zipfile
from pathlib import Path
from typing import Any, Mapping

# MuJoCo picks its GL platform when first imported: EGL, the headless one, where the machine has libEGL (every render
# image does), as physics.py does; its default (GLFW) needs a display no machine has.
if "MUJOCO_GL" not in os.environ and ctypes.util.find_library("EGL"):
    os.environ["MUJOCO_GL"] = "egl"

OUT = Path("out")
FORMS = ("coco", "yolo", "bop")
PICTURES_MAX = 1024
CAMERAS_MAX = 8
OBJECTS_MAX = 64
SIZE, SIZE_MAX = (320, 240), (640, 480)
VISIBLE_GROUPS = (1, 1, 1, 0, 0, 0)      # the geom groups MuJoCo's renderer draws by default
ZIP_DATE = (2020, 1, 1, 0, 0, 0)


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The model or its trace gave no result worth using."""


def _name(mujoco: Any, model: Any, kind: str, index: int) -> str:
    return mujoco.mj_id2name(model, getattr(mujoco.mjtObj, f"mjOBJ_{kind}"), index) or f"{kind.lower()}{index}"


def pick_objects(mujoco: Any, model: Any, params: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The labelled objects: the bodies named, else every body that moves on a free joint, else every child of the
    world. An object is a body with everything fixed or jointed below it; with ``parts`` every body below a named
    one is its own object, which is part segmentation."""
    parents = [int(p) for p in model.body_parentid]
    names = {_name(mujoco, model, "BODY", b): b for b in range(1, model.nbody)}
    if params.get("objects"):
        missing = [n for n in params["objects"] if n not in names]
        if missing or len(set(params["objects"])) != len(params["objects"]):
            raise Refusal(f"params.objects names bodies of the model once each; {', '.join(missing) or 'one repeats'} is not one")
        roots = [names[n] for n in params["objects"]]
    else:
        free = [int(model.jnt_bodyid[j]) for j in range(model.njnt) if int(model.jnt_type[j]) == int(mujoco.mjtJoint.mjJNT_FREE)]
        roots = free or [b for b in range(1, model.nbody) if parents[b] == 0]

    def below(root: int) -> list[int]:
        return [b for b in range(1, model.nbody) if b == root or root in _chain(parents, b)]

    groups = [[b] for root in roots for b in below(root)] if params.get("parts") else [below(root) for root in roots]
    if not groups or len(groups) > OBJECTS_MAX:
        raise Refusal(f"the call labels {len(groups)} objects; 1 to {OBJECTS_MAX} a call (name them in params.objects)")
    out = []
    for group in groups:
        geoms = [g for g in range(model.ngeom) if int(model.geom_bodyid[g]) in group and VISIBLE_GROUPS[int(model.geom_group[g])]]
        out.append({"body": group[0], "name": _name(mujoco, model, "BODY", group[0]), "bodies": group, "geoms": geoms})
    return out


def _chain(parents: list[int], body: int) -> list[int]:
    chain = []
    while body:
        body = parents[body]
        chain.append(body)
    return chain


def recipe_states(mujoco: Any, model: Any, params: Mapping[str, Any]) -> tuple[Any, dict[str, Any]]:
    """``count`` settled states drawn from the recipe: each free body at a uniform place in ``scatter``'s box with a
    uniform turn about the vertical, then ``settle_steps`` of physics. Scene ``i`` depends on ``seed`` and ``i``
    alone, so any one can be made again."""
    import numpy as np

    box = [float(v) for v in params["scatter"]]
    if len(box) != 5 or box[0] > box[2] or box[1] > box[3]:
        raise Refusal("params.scatter is [x min, y min, x max, y max, z]: where the free bodies are dropped")
    free = [j for j in range(model.njnt) if int(model.jnt_type[j]) == int(mujoco.mjtJoint.mjJNT_FREE)]
    if not free:
        raise Refusal("params.scatter moves bodies on free joints, and the model has none")
    count, seed, settle = int(params.get("count", 8)), int(params.get("seed", 0)), int(params.get("settle_steps", 500))
    data = mujoco.MjData(model)
    states = np.zeros((count, model.nq))
    for i in range(count):
        rng = np.random.default_rng([seed, i])
        mujoco.mj_resetData(model, data)
        for j in free:
            a = int(model.jnt_qposadr[j])
            turn = rng.uniform(0, 2 * np.pi)
            data.qpos[a:a + 3] = [rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3]), box[4]]
            data.qpos[a + 3:a + 7] = [np.cos(turn / 2), 0, 0, np.sin(turn / 2)]
        for _ in range(settle):
            mujoco.mj_step(model, data)
        if not np.isfinite(data.qpos).all():
            raise Failure(f"scene {i} of the recipe diverged while it settled")
        states[i] = data.qpos
    return states, {"scatter": box, "count": count, "seed": seed, "settle_steps": settle,
                    "free_bodies": [_name(mujoco, model, "BODY", int(model.jnt_bodyid[j])) for j in free],
                    "draw": "scene i uses numpy default_rng([seed, i]): x, y, then the turn, a free body at a time"}


def trace_states(model: Any, params: Mapping[str, Any]) -> tuple[Any, dict[str, Any]]:
    """States out of a ``physics.run`` trace: ``count`` evenly spaced samples of one row (``take: samples``), or the
    last sample of each of the first ``count`` rows (``take: rows``, a sweep's settled scenes)."""
    import numpy as np

    try:
        with np.load(params["trace"]) as held:
            qpos = np.asarray(held["qpos"], dtype=np.float64)
    except (OSError, KeyError, ValueError):
        raise Failure(f"{params['trace']} is not a trace with qpos (out/rows.npz of physics.run)") from None
    if qpos.ndim != 3 or qpos.shape[2] != model.nq:
        raise Failure(f"the trace is not [row, sample, {model.nq}] positions: it is another model's")
    take, row = params.get("take", "samples"), int(params.get("row", 0))
    if take == "rows":
        picked = list(range(min(int(params.get("count", len(qpos))), len(qpos))))
        return qpos[picked, -1], {"trace": str(params["trace"]), "take": take, "rows": picked}
    if not 0 <= row < len(qpos):
        raise Refusal(f"params.row is a row of the trace, 0 to {len(qpos) - 1}")
    count = min(int(params.get("count", 8)), qpos.shape[1])
    picked = sorted({int(round(v)) for v in np.linspace(0, qpos.shape[1] - 1, count)})
    return qpos[row, picked], {"trace": str(params["trace"]), "take": take, "row": row, "samples": picked}


def camera_rays(model: Any, camera: int, width: int, height: int) -> tuple[Any, float]:
    """Unit ray directions ``[height * width, 3]`` in the camera's frame (x right, y up, looking along -z), through
    the pixel centres of a pinhole with the camera's vertical field of view, and its focal length in pixels."""
    import numpy as np

    focal = 0.5 * height / np.tan(np.radians(float(model.cam_fovy[camera])) / 2)
    u, v = np.meshgrid(np.arange(width) + 0.5 - width / 2, np.arange(height) + 0.5 - height / 2)
    rays = np.stack([u / focal, -v / focal, -np.ones_like(u)], axis=-1).reshape(-1, 3)
    return rays / np.linalg.norm(rays, axis=1, keepdims=True), float(focal)


def _box(mask: Any) -> list[int]:
    import numpy as np

    ys, xs = np.nonzero(mask)
    return [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)] if len(xs) else [0, 0, 0, 0]


def rle(mask: Any) -> dict[str, Any]:
    """COCO's uncompressed run-length form: runs counted down the columns, the first run of zeros."""
    import numpy as np

    flat = np.asarray(mask, dtype=np.uint8).flatten(order="F")
    edges = np.flatnonzero(np.diff(flat)) + 1
    runs = np.diff(np.concatenate([[0], edges, [len(flat)]])).tolist()
    return {"size": [int(mask.shape[0]), int(mask.shape[1])], "counts": ([0] if flat[0] else []) + runs}


def _png(array: Any) -> bytes:
    from PIL import Image

    buffer = io.BytesIO()
    Image.fromarray(array).save(buffer, format="PNG")
    return buffer.getvalue()


def _flat(matrix: Any) -> list[float]:
    return [round(float(v), 9) for v in matrix.reshape(-1)]


def labels(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    import numpy as np

    try:
        import mujoco
    except ImportError:
        raise Absent("dataset.labels needs MuJoCo, which this image does not carry") from None
    try:
        model = mujoco.MjModel.from_xml_path(str(params["model"]))
    except ValueError as error:
        raise Failure(f"MuJoCo cannot load the model: {str(error)[:300]}") from None
    forms = list(params.get("forms") or FORMS)
    if set(forms) - set(FORMS) or len(set(forms)) != len(forms):
        raise Refusal(f"params.forms lists some of {', '.join(FORMS)}, once each")
    width, height = (int(v) for v in params.get("size") or SIZE)
    all_cameras = [_name(mujoco, model, "CAMERA", c) for c in range(model.ncam)]
    cameras = list(params.get("cameras") or all_cameras[:CAMERAS_MAX])
    if not cameras or set(cameras) - set(all_cameras) or len(set(cameras)) != len(cameras):
        raise Refusal(f"params.cameras names the model's cameras once each; it has {', '.join(all_cameras) or 'none'}")
    objects = pick_objects(mujoco, model, params)
    states, recipe = recipe_states(mujoco, model, params) if params.get("scatter") else (
        trace_states(model, params) if params.get("trace") else (np.asarray(model.qpos0, dtype=np.float64)[None], {"state": "the model's initial state"}))
    if len(states) * len(cameras) > PICTURES_MAX:
        raise Refusal(f"states x cameras is at most {PICTURES_MAX} pictures a call")
    renderer = None
    if params.get("rgb", True):
        model.vis.global_.offwidth, model.vis.global_.offheight = max(width, int(model.vis.global_.offwidth)), max(height, int(model.vis.global_.offheight))
        try:
            renderer = mujoco.Renderer(model, height, width)
        except Exception as error:  # noqa: BLE001 - MuJoCo raises its own kinds when no display backend loads
            raise Absent(f"this machine has no offscreen renderer for the colour pictures ({str(error)[:160]}): "
                         "pass rgb false for labels, masks and depth alone") from None
    data = mujoco.MjData(model)
    own_groups = model.geom_group.copy()
    visible = np.array(VISIBLE_GROUPS, dtype=np.uint8)
    only = np.array((0, 0, 0, 0, 0, 1), dtype=np.uint8)
    min_pixels = int(params.get("min_pixels", 4))
    files: dict[str, bytes] = {}
    pictures, coco_notes, bop_camera, bop_gt, bop_info = [], [], {}, {}, {}
    flip = np.diag([1.0, -1.0, -1.0])            # MuJoCo's camera frame (y up, looking along -z) to OpenCV's
    for s, qpos in enumerate(states):
        mujoco.mj_resetData(model, data)
        data.qpos[:] = qpos
        mujoco.mj_forward(model, data)
        for name in cameras:
            cam = all_cameras.index(name)
            rays, focal = camera_rays(model, cam, width, height)
            turn, eye = data.cam_xmat[cam].reshape(3, 3), data.cam_xpos[cam].copy()
            world = np.ascontiguousarray(rays @ turn.T).reshape(-1)
            geom, dist = np.zeros(len(rays), np.int32), np.zeros(len(rays))
            mujoco.mj_multiRay(model, data, eye, world, visible, 1, -1, geom, dist, None, len(rays), 1e6)
            depth = np.where(geom >= 0, dist * -rays[:, 2], 0.0).reshape(height, width)
            ids = np.zeros(len(rays), np.uint16)
            number = len(pictures)
            stem = f"{number:06d}"
            to_cam = flip @ turn.T
            entry = {"image": number, "file": f"images/{stem}.png", "state": s, "camera": name, "width": width, "height": height,
                     "K": [round(focal, 6), 0, width / 2 - 0.5, 0, round(focal, 6), height / 2 - 0.5, 0, 0, 1],
                     "R_world_to_camera": _flat(to_cam), "t_world_to_camera_m": _flat(-to_cam @ eye), "objects": []}
            gts, infos = [], []
            for k, thing in enumerate(objects):
                seen = np.isin(geom, thing["geoms"])
                ids[seen] = k + 1
                model.geom_group[:] = 0
                model.geom_group[thing["geoms"]] = 5
                alone, far = np.zeros(len(rays), np.int32), np.zeros(len(rays))
                mujoco.mj_multiRay(model, data, eye, world, only, 1, -1, alone, far, None, len(rays), 1e6)
                model.geom_group[:] = own_groups
                whole = (alone >= 0).reshape(height, width)
                mask = seen.reshape(height, width)
                pose_r = to_cam @ data.xmat[thing["body"]].reshape(3, 3)
                pose_t = to_cam @ (data.xpos[thing["body"]] - eye)
                joints = []
                for j in range(model.njnt):
                    kind = int(model.jnt_type[j])
                    if int(model.jnt_bodyid[j]) in thing["bodies"] and kind in (int(mujoco.mjtJoint.mjJNT_HINGE), int(mujoco.mjtJoint.mjJNT_SLIDE)):
                        joints.append({"name": _name(mujoco, model, "JOINT", j),
                                       "type": "hinge" if kind == int(mujoco.mjtJoint.mjJNT_HINGE) else "slide",
                                       "axis_world": _flat(data.xaxis[j]), "axis_camera": _flat(to_cam @ data.xaxis[j]),
                                       "anchor_world_m": _flat(data.xanchor[j]), "anchor_camera_m": _flat(to_cam @ (data.xanchor[j] - eye)),
                                       "value": round(float(data.qpos[model.jnt_qposadr[j]]), 9),
                                       "range": _flat(model.jnt_range[j]) if model.jnt_limited[j] else None})
                share = float(mask.sum()) / float(whole.sum()) if whole.any() else 0.0
                item = {"object": k + 1, "name": thing["name"], "box_visible": _box(mask), "box_whole": _box(whole),
                        "pixels_visible": int(mask.sum()), "pixels_whole": int(whole.sum()), "visible_share": round(share, 6),
                        "annotated": bool(mask.sum() >= min_pixels),
                        "R_object_to_camera": _flat(pose_r), "t_object_to_camera_m": _flat(pose_t), "joints": joints}
                entry["objects"].append(item)
                if not item["annotated"]:
                    continue
                x, y, w, h = item["box_visible"]
                coco_notes.append({"id": len(coco_notes) + 1, "image_id": number, "category_id": k + 1, "bbox": [x, y, w, h],
                                   "area": int(mask.sum()), "iscrowd": 0, "segmentation": rle(mask)})
                files.setdefault(f"labels/{stem}.txt", b"")
                files[f"labels/{stem}.txt"] += (f"{k} {(x + w / 2) / width:.6f} {(y + h / 2) / height:.6f} "
                                                f"{w / width:.6f} {h / height:.6f}\n").encode()
                if "bop" in forms:
                    files[f"bop/000000/mask_visib/{stem}_{len(gts):06d}.png"] = _png(mask.astype(np.uint8) * 255)
                gts.append({"cam_R_m2c": _flat(pose_r), "cam_t_m2c": _flat(pose_t * 1000.0), "obj_id": k + 1})
                infos.append({"bbox_obj": item["box_whole"], "bbox_visib": item["box_visible"], "px_count_all": int(whole.sum()),
                              "px_count_valid": int(whole.sum()), "px_count_visib": int(mask.sum()), "visib_fract": round(share, 6)})
            files.setdefault(f"labels/{stem}.txt", b"")
            depth_mm = np.clip(np.round(depth * 1000.0), 0, 65535).astype(np.uint16)
            files[f"masks/{stem}.png"] = _png(ids.reshape(height, width))
            files[f"depth/{stem}.png"] = _png(depth_mm)
            if renderer is not None:
                renderer.update_scene(data, name)
                files[f"images/{stem}.png"] = _png(renderer.render())
            if "bop" in forms:
                files[f"bop/000000/depth/{stem}.png"] = files[f"depth/{stem}.png"]
                if renderer is not None:
                    files[f"bop/000000/rgb/{stem}.png"] = files[f"images/{stem}.png"]
                bop_camera[str(number)] = {"cam_K": entry["K"], "depth_scale": 1.0, "cam_R_w2c": entry["R_world_to_camera"],
                                           "cam_t_w2c": _flat(-to_cam @ eye * 1000.0)}
                bop_gt[str(number)], bop_info[str(number)] = gts, infos
            pictures.append(entry)
    if renderer is not None:
        renderer.close()
    names = [thing["name"] for thing in objects]
    if "coco" in forms:
        files["coco.json"] = (json.dumps({
            "info": {"description": "written by dataset.labels from a MuJoCo model"},
            "images": [{"id": p["image"], "file_name": p["file"], "width": width, "height": height} for p in pictures],
            "categories": [{"id": k + 1, "name": n} for k, n in enumerate(names)], "annotations": coco_notes}) + "\n").encode()
    if "yolo" in forms:
        files["data.yaml"] = ("path: .\ntrain: images\nval: images\nnames:\n" + "".join(f"  {k}: {json.dumps(n)}\n" for k, n in enumerate(names))).encode()
    else:
        files = {path: blob for path, blob in files.items() if not path.startswith("labels/")}
    if "bop" in forms:
        for path, doc in (("scene_camera", bop_camera), ("scene_gt", bop_gt), ("scene_gt_info", bop_info)):
            files[f"bop/000000/{path}.json"] = (json.dumps(doc) + "\n").encode()
    document = {"schema": "render.dataset_labels.v1", "op": "dataset.labels", "size": [width, height], "cameras": cameras,
                "objects": [{"object": k + 1, "name": n} for k, n in enumerate(names)], "forms": forms,
                "units": {"depth_png": "millimetres along the camera's axis, 0 where nothing is hit",
                          "masks_png": "the object number at each pixel, 0 for none", "pose": "metres, OpenCV camera frame "
                          "(x right, y down, z ahead); the object's frame is its MuJoCo body frame"},
                "pictures": pictures}
    files["labels.json"] = (json.dumps(document) + "\n").encode()
    OUT.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT / "dataset.zip", "w", zipfile.ZIP_STORED) as bundle:
        for path in sorted(files):
            bundle.writestr(zipfile.ZipInfo(path, ZIP_DATE), files[path])
    digest = hashlib.sha256()
    for path in sorted(files):
        if not path.startswith("images/") and "/rgb/" not in path:
            digest.update(path.encode() + files[path])
    (OUT / "labels.json").write_bytes(files["labels.json"])
    report = {"schema": "render.dataset_recipe.v1", "op": "dataset.labels", "model_sha256": hashlib.sha256(Path(str(params["model"])).read_bytes()).hexdigest(),
              "states": recipe, "pictures": len(pictures), "annotations": len(coco_notes), "objects": names, "cameras": cameras,
              "size": [width, height], "forms": forms, "rgb": renderer is not None, "min_pixels": min_pixels,
              "files": len(files), "labels_hash": digest.hexdigest(),
              "note": "labels_hash covers the labels, masks and depth, which are the same on every machine; the "
                      "colour pictures come from the machine's renderer and are left out of it",
              "versions": {"mujoco": mujoco.__version__, "numpy": np.__version__}}
    (OUT / "recipe.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"pictures": len(pictures), "annotations": len(coco_notes)}
