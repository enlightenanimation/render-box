"""``video.mocap``: a filmed body read into a skeleton's motion with MoCapAnything V2, and that motion checked.

Loaded by path from ``ml_media.py mocap`` (``-I`` keeps this folder off ``sys.path``) and run in the ML set's interpreter
(PyTorch with CUDA). The steps, each on the GPU when there is one:

1. the clip, at the model's own 30 frames a second, at most ``MOST_FRAMES`` (MoCapAnything's sequence cap);
2. the subject's matte: BiRefNet lite (MIT), the image's own ``rembg/birefnet-general-lite.onnx`` with its weights
   read back into PyTorch at bake time (``bake``), run in half precision at ``MATTE_SIDE``. MoCapAnything's own matte is
   RMBG-1.4, whose licence is non-commercial: it is not used;
3. MoCapAnything's crop (Otsu on the matte, small blobs dropped, the largest blob's box padded 10 % to a square on
   white), DINOv2-L (Apache-2.0, half precision) on it;
4. the model (MIT): video to joint positions, positions to each joint's rotation, on the reference skeleton
   ``mocap_human.json`` (human.build's game_engine rig, built once by MoCapAnything's own custom-rig steps); the arm
   bones then take their swing from the joint positions (``AIMED``, ``aim_arms``), which keep a raised arm's height;
5. the root's travel in a still camera of ``hfov_deg``: its depth from how large the legs stand in the picture
   (MediaPipe's hips, knees and ankles against the posed skeleton's, ``leg_scale``), which the arms never touch; the
   matte's box against the posed skeleton's own height (``pose_heights``) where the legs are not seen. Written as BVH
   on that skeleton;
6. the check (``verify``): the skeleton projected back onto the picture against MediaPipe's body landmarks (pixels),
   foot slide while a foot is down (centimetres), and joints turned past a human range (``LIMITS_DEG``). A motion that
   fails one is refused by name (``REFUSALS``);
7. with ``figure``, the BVH put on that figure by ``motion_build.py``, the same Blender step as ``motion.retarget``.

``bake`` runs once in ``images/render_ml.sh``: the matte's PyTorch weights from the ONNX file and DINOv2-L in half
precision, each checked against its pinned sha256.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import subprocess
import sys
import time
import types
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping

OUT = Path("out")
HERE = Path(__file__).resolve().parent
#: The reference skeleton and what the model reads of it (``mocap_human.json``, made by MoCapAnything's custom-rig
#: steps from human.build's game_engine figure moving on a procedural sway, so no footage is in it). Text, so the
#: public export's leak check reads it: each array is its little-endian bytes in hex.
HUMAN = HERE / "mocap_human.json"
#: MoCapAnything was trained at 30 frames a second and reads at most 301 frames a sequence.
FPS, MOST_FRAMES, FEWEST_FRAMES = 30, 301, 8
#: The matte's square side and batch (512 pixels is plenty for a crop DINOv2 reads at 224), and DINOv2's batch.
MATTE_SIDE, MATTE_BATCH, DINO_BATCH, CROP_SIDE = 512, 4, 64, 256
#: MoCapAnything's crop: blobs under this many pixels of a 1080-line frame are dropped, and the box is padded by this.
SMALL_BLOB_PX, PAD = 200, 0.1
MAX_JOINTS = 150
#: The pinned model folders (``images/ml/models.txt``) and the files ``bake`` writes beside them.
MOCAP_DIR, DINO_DIR, MATTE_CODE_DIR = "mocapanything-v2", "dinov2-large", "birefnet-lite-code"
MATTE_ONNX = "rembg/birefnet-general-lite.onnx"
MATTE_WEIGHTS = "birefnet-lite-code/birefnet_lite_from_onnx.safetensors"
DINO_HALF = "dinov2-large/model.fp16.safetensors"
#: What ``bake`` must write, byte for byte (torch 2.14.1 and safetensors 0.8.0 of the ML set's lock).
BAKED_SHA256 = {MATTE_WEIGHTS: "392bd8e39a17da4cb159aa431ddb482a819b041765bed535f84b24ddb0ab23ea",
                DINO_HALF: "8e8d4364c4e2d776c9ee15a7b2cf39b9f8906e68eeec6c7524b3d49e477ec316"}

#: MediaPipe's body landmarks and the skeleton's joints at the same place (a joint is a bone's head).
LANDMARKS = {11: "upperarm_l", 12: "upperarm_r", 13: "lowerarm_l", 14: "lowerarm_r", 15: "hand_l", 16: "hand_r",
             23: "thigh_l", 24: "thigh_r", 25: "calf_l", 26: "calf_r", 27: "foot_l", 28: "foot_r"}
FEET = ("ball_l", "ball_r")
#: The landmarks the root's depth is read from (``leg_scale``): the hips and the ankles, which raised arms, hands,
#: sleeves, hair and a shrug never move. A frame needs one of each pair seen (visibility over 0.5).
LEGS = ((23, 24), (27, 28))
#: The most a joint turns from its rest, in degrees, before it is past a human range (a generous cap per joint; the
#: model's own joints beyond these names are not checked).
LIMITS_DEG = {"spine_01": 60, "spine_02": 45, "spine_03": 45, "neck_01": 70, "head": 80, "clavicle_l": 45,
              "clavicle_r": 45, "upperarm_l": 180, "upperarm_r": 180, "lowerarm_l": 165, "lowerarm_r": 165,
              "hand_l": 100, "hand_r": 100, "thigh_l": 150, "thigh_r": 150, "calf_l": 165, "calf_r": 165,
              "foot_l": 75, "foot_r": 75, "ball_l": 70, "ball_r": 70}
#: The check's limits: the median reprojected landmark error as a share of the body's height in the picture, the
#: feet's mean slide while planted (``measure.motion``'s skate: within 5 cm of the ground and not rising or falling
#: faster than 0.1 m/s; centimetres a second), and the share of checked joint-frames past their range. Calibrated on
#: 10 Dec 2026: a rendered 5 s walk at 1080p (body joints 10 cm from the truth) read 0.078 of body height, 7 cm/s and no
#: joint past its range, and a rendered sway 0.045; these limits refuse only readings well past both.
REPROJECTION_SHARE, SLIDE_CM_S, LIMIT_SHARE = 0.12, 20.0, 0.02
#: The clean-up ``motion.retarget`` runs (``motion_core.cleanup``), on the read motion before it is written and checked:
#: a 3 Hz low-pass for the model's frame-to-frame jitter, the lowest contact put on the ground, and each planted foot
#: held where it plants by two-bone leg IK. A plant here is looser than retarget's default (within 15 cm of the ground,
#: under 2 m/s, eased over 4 frames), because the read feet shake: on the synthetic walk (10 Dec 2026) this took the
#: planted slide from 54 to 7 cm/s against the true walk's 5.3.
CLEANUP = {"jitter_hz": 3.0, "plant_height": 0.15, "plant_speed": 2.0, "lock_blend": 4}
#: The arm bones whose swing comes from the model's own joint positions, each aimed at the joint below it. The model
#: reads the picture into joint positions first and turns those into rotations second, and the second step pulls large
#: swings back towards the reference pose: on a rendered raise of both arms from -72 to +70 degrees (11 Dec 2026) the
#: positions read the arms at 55 and 41 degrees at the top and -74 and -68 at rest, the rotations 28 and 28, and -83
#: and -64. So each of these bones takes the least turn that lays it along its read positions, and keeps the rotations'
#: own twist about it. The legs keep the rotations: on the same clip the read positions bent the straight knees 22 to
#: 29 degrees, the rotations 11, and the feet are planted by leg IK after. Hands, fingers, spine and head keep the
#: rotations too (fingers read 25 cm off on the synthetic walk).
AIMED = {"upperarm_l": "lowerarm_l", "lowerarm_l": "hand_l", "upperarm_r": "lowerarm_r", "lowerarm_r": "hand_r"}
#: The picture check reads every second frame (15 a second is plenty for a body's shape, and halves MediaPipe's time).
CHECK_EVERY = 2
REFUSALS = {
    "MOCAP_NO_SUBJECT": "the matte found no subject in a quarter or more of the frames",
    "MOCAP_CLIP_TOO_SHORT": f"fewer than {FEWEST_FRAMES} frames at {FPS} a second",
    "MOCAP_NO_PERSON": "MediaPipe found no person in half or more of the frames: the human skeleton cannot be checked",
    "MOCAP_REPROJECTION_HIGH": "the skeleton does not land on the person in the picture",
    "MOCAP_FOOT_SLIDE_HIGH": "the feet slide while they are down",
    "MOCAP_JOINT_LIMITS": "joints turn past a human range",
}


class MocapRefusal(Exception):
    """A call refused by name: the worker answers it with ``code`` (``REFUSALS``)."""

    def __init__(self, code: str, reason: str) -> None:
        super().__init__(f"{code}: {reason}")
        self.code = code


def refuse(code: str, detail: str = "") -> None:
    raise MocapRefusal(code, REFUSALS[code] + (f" ({detail})" if detail else ""))


def note_refusal(refusal: MocapRefusal) -> None:
    """The refusal in the op's notes (``refused``, ``message``), which the worker answers with, as ``tool_run.py`` does."""
    folder = os.environ.get("RENDER_OP_RUN")
    if folder and Path(folder).is_dir():
        (Path(folder) / "notes.json").write_text(json.dumps({"refused": refusal.code, "message": str(refusal)[:300]}))


# -- ONNX, read without the onnx package ------------------------------------------------------------------------------
# Only what a weight file needs of the protobuf wire format: ModelProto.graph (7), GraphProto.node (1) and .initializer
# (5), NodeProto.input (1), .output (2), .name (3), .op_type (4), TensorProto.dims (1), .data_type (2), .float_data (4),
# .int64_data (7), .name (8) and .raw_data (9).

def _varint(buf: memoryview, i: int) -> tuple[int, int]:
    shift = value = 0
    while True:
        b = buf[i]
        i += 1
        value |= (b & 0x7F) << shift
        if b < 0x80:
            return value, i
        shift += 7


def wire_fields(buf: memoryview) -> Iterator[tuple[int, int, Any]]:
    """Each field of one protobuf message: ``(number, wire type, int or bytes view)``."""
    i, n = 0, len(buf)
    while i < n:
        key, i = _varint(buf, i)
        number, kind = key >> 3, key & 7
        if kind == 0:
            value, i = _varint(buf, i)
        elif kind == 1:
            value, i = buf[i:i + 8], i + 8
        elif kind == 2:
            size, i = _varint(buf, i)
            value, i = buf[i:i + size], i + size
        elif kind == 5:
            value, i = buf[i:i + 4], i + 4
        else:
            raise ValueError(f"protobuf wire type {kind} is not read here")
        yield number, kind, value


def _packed_ints(kind: int, value: Any) -> list[int]:
    if kind == 0:
        return [value]
    out, i = [], 0
    while i < len(value):
        v, i = _varint(value, i)
        out.append(v)
    return out


#: TensorProto.DataType to numpy's: FLOAT, INT32, INT64, FLOAT16, DOUBLE.
ONNX_TYPES = {1: "<f4", 6: "<i4", 7: "<i8", 10: "<f2", 11: "<f8"}


def onnx_tensor(buf: memoryview) -> tuple[str, Any]:
    import numpy as np  # noqa: PLC0415

    name, dims, dtype, raw, floats, int64s = "", [], 1, None, [], []
    for number, kind, value in wire_fields(buf):
        if number == 1:
            dims += _packed_ints(kind, value)
        elif number == 2:
            dtype = value
        elif number == 4:
            floats.append(bytes(value) if kind == 2 else struct.pack("<f", struct.unpack("<f", value)[0]))
        elif number == 7:
            int64s += _packed_ints(kind, value)
        elif number == 8:
            name = bytes(value).decode()
        elif number == 9:
            raw = value
    if dtype not in ONNX_TYPES:
        raise ValueError(f"{name}: ONNX data type {dtype} is not read here")
    if raw is not None:
        array = np.frombuffer(bytes(raw), ONNX_TYPES[dtype])
    elif dtype == 7:
        array = np.array(int64s, np.int64)
    else:
        array = np.frombuffer(b"".join(floats), "<f4")
    return name, array.reshape(dims).copy() if dims else array.copy().reshape(())


def onnx_graph(data: bytes) -> tuple[dict[str, Any], list[tuple[str, str, list[str], list[str]]]]:
    """An ONNX model's initializers by name and its nodes ``(name, op_type, inputs, outputs)``, in order."""
    view = memoryview(data)
    graph = next((v for n, k, v in wire_fields(view) if n == 7 and k == 2), None)
    if graph is None:
        raise ValueError("no graph in this ONNX file")
    inits, nodes = {}, []
    for number, kind, value in wire_fields(graph):
        if number == 5 and kind == 2:
            name, array = onnx_tensor(value)
            inits[name] = array
        elif number == 1 and kind == 2:
            ins, outs, name, op = [], [], "", ""
            for n, _, v in wire_fields(value):
                if n == 1:
                    ins.append(bytes(v).decode())
                elif n == 2:
                    outs.append(bytes(v).decode())
                elif n == 3:
                    name = bytes(v).decode()
                elif n == 4:
                    op = bytes(v).decode()
            nodes.append((name, op, ins, outs))
    return inits, nodes


def module_path(node_name: str) -> str:
    """An exported node's module: ``/squeeze_module/squeeze_module.0/conv_in/Conv`` is ``squeeze_module.0.conv_in``
    (a container's child repeats its parent's name in the export's scope)."""
    parts: list[str] = []
    for seg in node_name.strip("/").split("/")[:-1]:
        if parts and seg.startswith(parts[-1].rsplit(".", 1)[-1] + "."):
            parts[-1] = parts[-1].rsplit(".", 1)[0] + "." + seg if "." in parts[-1] else seg
        else:
            parts.append(seg)
    return ".".join(parts)


def onnx_state(data: bytes, model: Any) -> dict[str, Any]:
    """BiRefNet's PyTorch ``state_dict`` read back from its ONNX export. Named initializers are taken as they are; a
    Linear's weight is the transpose of its MatMul's; a convolution the export fused with its BatchNorm gets the fused
    weight and bias, and that BatchNorm is made the identity; a Swin block's relative position bias table is recovered
    from the folded ``[heads, N, N]`` constant through the model's own ``relative_position_index``. The heads the network
    uses only in training (multi-scale supervision, gradient attention) have no weights in an export and keep the
    model's own. Raises when any other parameter is missing or misshapen."""
    import re  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    inits, nodes = onnx_graph(data)
    for _, op, ins, outs in nodes:
        if op == "Identity" and ins and ins[0] in inits:
            inits.setdefault(outs[0], inits[ins[0]])
    want = model.state_dict()
    out = {k: inits[k] for k in want if k in inits}
    fused_bias: dict[str, Any] = {}
    for name, op, ins, _ in nodes:
        held = [x for x in ins if x in inits]
        if not held:
            continue
        path = module_path(name)
        if op == "MatMul" and path + ".weight" in want and path + ".weight" not in out:
            out[path + ".weight"] = inits[held[0]].T
        elif op == "Conv" and path + ".weight" in want and path + ".weight" not in out:
            out[path + ".weight"] = inits[ins[1]]
            if len(ins) > 2 and ins[2] in inits:
                if path + ".bias" in want:
                    out[path + ".bias"] = inits[ins[2]]
                else:
                    fused_bias[path] = inits[ins[2]]
        elif op == "Add":
            m = re.match(r"(bb\.layers\.\d+\.blocks\.\d+\.attn)$", path)
            key = m.group(1) + ".relative_position_bias_table" if m else None
            if key and key in want and key not in out and inits[held[0]].ndim >= 3:
                bias = inits[held[0]].reshape(-1, *inits[held[0]].shape[-2:])
                idx = want[m.group(1) + ".relative_position_index"].cpu().numpy().reshape(-1)
                table = np.zeros(tuple(want[key].shape), np.float32)
                table[idx] = bias.reshape(bias.shape[0], -1).T
                out[key] = table
    modules = dict(model.named_modules())
    names = list(modules)
    for i, name in enumerate(names):
        if not isinstance(modules[name], torch.nn.BatchNorm2d) or name + ".weight" in out:
            continue
        conv = next((names[j] for j in range(i - 1, -1, -1) if names[j] + ".weight" in out
                     and names[j].rsplit(".", 1)[0] == name.rsplit(".", 1)[0]), None)
        c = want[name + ".weight"].shape[0]
        out[name + ".weight"] = np.ones(c, np.float32)
        out[name + ".bias"] = fused_bias.pop(conv, np.zeros(c, np.float32)) if conv else np.zeros(c, np.float32)
        out[name + ".running_mean"] = np.zeros(c, np.float32)
        out[name + ".running_var"] = np.full(c, 1.0 - modules[name].eps, np.float32)
    for k, v in want.items():
        if k not in out and k.endswith(("relative_position_index", "num_batches_tracked")):
            out[k] = v.cpu().numpy()
        elif k not in out and re.match(r"decoder\.(conv_ms_spvn_\d|gdt_convs_pred_\d)\.", k):
            out[k] = np.zeros(tuple(v.shape), np.float32)   # used only in training; zero, so the bake is reproducible
    missing = [k for k in want if k not in out]
    bad = [k for k in out if tuple(np.shape(out[k])) != tuple(want[k].shape)]
    if missing or bad or fused_bias:
        raise ValueError(f"the ONNX file does not give every weight: {len(missing)} missing {missing[:4]}, "
                         f"{len(bad)} misshapen {bad[:4]}, {len(fused_bias)} fused biases unplaced")
    return {k: torch.from_numpy(np.ascontiguousarray(v)).to(want[k].dtype) for k, v in out.items()}


# -- the networks -----------------------------------------------------------------------------------------------------

def _shims() -> dict[str, Any]:
    """BiRefNet's code imports three initialisers from timm and a Laplacian from kornia that only training uses; the ML
    set carries neither package, so stand-ins for the absent ones are returned (DropPath is the identity in eval). They
    are put in ``sys.modules`` only while BiRefNet's code is imported (``birefnet_class``), so nothing else, such as
    transformers asking whether timm is installed, ever sees them."""
    import importlib.util  # noqa: PLC0415

    import torch  # noqa: PLC0415

    stand_ins: dict[str, Any] = {}
    if importlib.util.find_spec("timm") is None:
        layers = types.ModuleType("timm.layers")

        class DropPath(torch.nn.Module):
            def __init__(self, p: float = 0.0) -> None:
                super().__init__()

            def forward(self, x: Any) -> Any:
                return x

        layers.DropPath = DropPath
        layers.to_2tuple = lambda x: tuple(x) if isinstance(x, (tuple, list)) else (x, x)
        layers.trunc_normal_ = torch.nn.init.trunc_normal_
        stand_ins.update({"timm": types.ModuleType("timm"), "timm.layers": layers})
    if importlib.util.find_spec("kornia") is None:
        filters = types.ModuleType("kornia.filters")

        def laplacian(*_: Any, **__: Any) -> Any:
            raise RuntimeError("kornia's laplacian is used only in training")

        filters.laplacian = laplacian
        stand_ins.update({"kornia": types.ModuleType("kornia"), "kornia.filters": filters})
    return stand_ins


def birefnet_class(code_dir: Path) -> Any:
    """BiRefNet's model class from its pinned code (``birefnet.py`` and ``BiRefNet_config.py``, MIT), as a package."""
    import importlib.machinery  # noqa: PLC0415
    import importlib.util  # noqa: PLC0415

    if "birefnet_code.birefnet" not in sys.modules:
        import transformers  # noqa: F401, PLC0415 - imported first, so its own look for timm sees none

        stand_ins = _shims()
        for name, stand_in in stand_ins.items():
            stand_in.__spec__ = importlib.machinery.ModuleSpec(name, None)
        package = types.ModuleType("birefnet_code")
        package.__path__ = [str(code_dir)]
        sys.modules["birefnet_code"] = package
        sys.modules.update(stand_ins)
        try:
            for name in ("BiRefNet_config", "birefnet"):
                spec = importlib.util.spec_from_file_location(f"birefnet_code.{name}", code_dir / f"{name}.py")
                module = importlib.util.module_from_spec(spec)
                sys.modules[spec.name] = module
                spec.loader.exec_module(module)
        finally:
            for name in stand_ins:
                sys.modules.pop(name, None)
    module = sys.modules["birefnet_code.birefnet"]
    config = sys.modules["birefnet_code.BiRefNet_config"].BiRefNetConfig(bb_pretrained=False)
    return lambda: module.BiRefNet(bb_pretrained=False, config=config)


def bake(models: str) -> dict[str, str]:
    """The two derived weight files, written once into the image and checked by sha256: BiRefNet lite's PyTorch weights
    from the image's own ONNX export (no second copy is downloaded) and DINOv2-L cast to half precision."""
    from safetensors.torch import load_file, save_file  # noqa: PLC0415

    root = Path(models)
    net = birefnet_class(root / MATTE_CODE_DIR)().eval()
    state = onnx_state((root / MATTE_ONNX).read_bytes(), net)
    net.load_state_dict(state)
    save_file({k: v.contiguous() for k, v in state.items()}, str(root / MATTE_WEIGHTS))
    full = root / DINO_DIR / "model.safetensors"
    save_file({k: (v.half() if v.is_floating_point() else v).contiguous() for k, v in load_file(str(full)).items()},
              str(root / DINO_HALF))
    full.unlink()
    got = {}
    for rel, pinned in BAKED_SHA256.items():
        got[rel] = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        if got[rel] != pinned:
            raise ValueError(f"{rel} came out {got[rel]}, not the pinned {pinned}")
    return got


class Nets:
    """The three networks of a call, loaded once: the matte, DINOv2-L and MoCapAnything."""

    def __init__(self, models: str, mocap: str, dev: str) -> None:
        import torch  # noqa: PLC0415
        from safetensors.torch import load_file  # noqa: PLC0415
        from transformers import Dinov2Config, Dinov2Model  # noqa: PLC0415

        root, half = Path(models), torch.float16 if dev == "cuda" else torch.float32
        self.dev, self.half = dev, half
        matte = birefnet_class(root / MATTE_CODE_DIR)()
        matte.load_state_dict(load_file(str(root / MATTE_WEIGHTS)))
        self.matte = matte.to(dev, half).eval().to(memory_format=torch.channels_last)
        dino = Dinov2Model(Dinov2Config.from_pretrained(str(root / DINO_DIR)))
        dino.load_state_dict(load_file(str(root / DINO_HALF)), strict=False)
        self.dino = dino.to(dev, half).eval()
        code = Path(mocap) / "code"        # render_ml.sh: models/, utils/ and the custom-rig config of the pinned archive
        sys.path.insert(0, str(code))
        from utils.config_utils import instantiate_from_config, load_yaml_config  # noqa: PLC0415
        from utils.transforms3d import rotation_6d_to_matrix  # noqa: PLC0415

        self.rot6d = rotation_6d_to_matrix
        self.cfg = load_yaml_config(str(code / "examples" / "custom_rig" / "inference.yaml"))
        net = instantiate_from_config(self.cfg["model"])
        state = torch.load(str(root / MOCAP_DIR / "video2pos2rot_epoch60.pt"), map_location="cpu", weights_only=False)
        state = state.get("model_state", state.get("model", state)) if isinstance(state, dict) else state
        net.load_state_dict({(k[7:] if k.startswith("module.") else k): v for k, v in state.items()})
        self.model = net.float().to(dev).eval()


MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


def mattes(nets: Nets, frames: Any) -> Any:
    """Each frame's matte (F x MATTE_SIDE x MATTE_SIDE, 0..1) from frames (F x 3 x H x W, 0..1, on the device)."""
    import torch  # noqa: PLC0415
    import torch.nn.functional as F  # noqa: PLC0415

    mean = torch.tensor(MEAN, device=frames.device).view(1, 3, 1, 1)
    std = torch.tensor(STD, device=frames.device).view(1, 3, 1, 1)
    x = F.interpolate(frames, size=(MATTE_SIDE, MATTE_SIDE), mode="bilinear", antialias=True, align_corners=False)
    x = ((x - mean) / std).to(nets.half).contiguous(memory_format=torch.channels_last)
    return torch.cat([nets.matte(x[i:i + MATTE_BATCH])[-1] for i in range(0, len(x), MATTE_BATCH)]).float().sigmoid()[:, 0]


def subject_box(alpha: Any, width: int, height: int) -> tuple[Any, tuple[int, int, int, int] | None]:
    """MoCapAnything's ``load_image`` on one matte: Otsu, blobs under ``SMALL_BLOB_PX`` (of a 1080-line frame) dropped,
    the largest blob's box ``(x, y, w, h)`` in the frame's pixels, and the kept mask (matte-sized, uint8)."""
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    a8 = np.clip(alpha * 255, 0, 255).astype(np.uint8)
    _, a8 = cv2.threshold(a8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(a8, 8)
    least = SMALL_BLOB_PX * (MATTE_SIDE * MATTE_SIDE) / (width * height) * (width * height) / (1920 * 1080)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= max(1.0, least)
    a8 = (keep[lab] * 255).astype(np.uint8)
    blobs, _ = cv2.findContours(a8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not blobs:
        return a8, None
    x, y, w, h = cv2.boundingRect(max(blobs, key=cv2.contourArea))
    sx, sy = width / MATTE_SIDE, height / MATTE_SIDE
    return a8, (int(x * sx), int(y * sy), max(1, int(math.ceil(w * sx))), max(1, int(math.ceil(h * sy))))


def crop(frame: Any, mask: Any, box: tuple[int, int, int, int]) -> Any:
    """The subject on white, its box padded by ``PAD`` to a square, at ``CROP_SIDE`` (3 x 256 x 256, on the device)."""
    import torch  # noqa: PLC0415
    import torch.nn.functional as F  # noqa: PLC0415

    height, width = frame.shape[1:]
    m = F.interpolate(torch.from_numpy(mask).to(frame.device)[None, None].float() / 255, size=(height, width),
                      mode="nearest")[0]
    img = frame * m + (1 - m)
    x, y, w, h = box
    p = [0, 0, 0, 0]
    if w > h:
        p[0] = int(w * PAD); p[2] = int(p[0] + (w - h) / 2)
    else:
        p[2] = int(h * PAD); p[0] = int(p[2] + (h - w) / 2)
    p[1], p[3] = p[0], p[2]
    sq = F.pad(img[:, y:y + h, x:x + w], pad=tuple(p), mode="constant", value=1.0)
    return F.interpolate(sq[None], size=(CROP_SIDE, CROP_SIDE), mode="bicubic", antialias=True, align_corners=False)[0]


def embed(nets: Nets, crops: list[Any]) -> Any:
    """DINOv2-L's tokens of each crop as its image processor reads it (shortest side 256, centre 224, ImageNet's
    normalisation): F x 257 x 1024, float32 on the CPU."""
    import torch  # noqa: PLC0415

    x = torch.stack(crops)[:, :, 16:240, 16:240].clamp(0, 1)
    mean = torch.tensor(MEAN, device=x.device).view(1, 3, 1, 1)
    std = torch.tensor(STD, device=x.device).view(1, 3, 1, 1)
    x = ((x - mean) / std).to(nets.half)
    return torch.cat([nets.dino(pixel_values=x[i:i + DINO_BATCH]).last_hidden_state
                      for i in range(0, len(x), DINO_BATCH)]).float().cpu().numpy()


# -- the model --------------------------------------------------------------------------------------------------------

def inference_batch(ref: Mapping[str, Any], image_embed: Any, dev: str) -> tuple[dict[str, Any], int]:
    """MoCapAnything's ``build_inference_batch`` (wild mode, no memory bank) from the reference held in ``ref``: the
    reference sequence's positions (root-relative over the species' global scale), rotations, its first frame's image
    tokens, the skeleton's topology, T5 joint-name embeddings and static joints, padded to ``MAX_JOINTS``."""
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    gscale = np.float32(ref["global_scale"])
    position = ref["position"].astype(np.float32)[:MOST_FRAMES]
    position = (position - position[:, 0:1]) / gscale
    rot6d = ref["rot6d"].astype(np.float32)[:MOST_FRAMES]
    # MoCapAnything's BVH reader pads the parents (with -2) and the offsets (with zeros) to MAX_JOINTS rows.
    parents = ref["model_parents"].astype(np.int64)
    rest = (ref["model_offsets"] - ref["model_offsets"][0:1]).astype(np.float32) / gscale
    j = position.shape[1]

    def pad(x: Any, fill: float = 0) -> Any:
        out = np.full(x.shape[:-2] + (MAX_JOINTS, x.shape[-1]), fill, x.dtype)
        out[..., :j, :] = x
        return out

    def vec(x: Any, fill: Any) -> Any:
        out = np.full((MAX_JOINTS,), fill, x.dtype)
        out[:j] = x
        return out

    joint_mask = vec(np.ones(j, bool), False)
    ancestor = np.zeros((MAX_JOINTS, MAX_JOINTS), bool)
    for i in range(j):
        ancestor[i, i] = True
        p = parents[i]
        while p != -1:
            ancestor[i, p] = True
            p = parents[p]
    hop = np.full((MAX_JOINTS, MAX_JOINTS), 5, np.int64)
    edge = np.full((MAX_JOINTS, MAX_JOINTS), 4, np.int64)
    hop[:j, :j], edge[:j, :j] = ref["joints_distance"], ref["joint_relation"]
    static_rot, static_pos = np.zeros(j, bool), np.zeros(j, bool)
    static_rot[ref["static_rot_joints"]] = True
    static_pos[ref["static_joints"]] = True
    t = lambda a, kind=torch.float32: torch.from_numpy(np.ascontiguousarray(a)[None]).to(dev, kind)  # noqa: E731
    batch = {
        "position": t(pad(position)), "ref_position": t(pad(position[0])), "joint_mask": t(joint_mask, torch.bool),
        "ancestor_mask": t(ancestor, torch.bool), "J_valid": torch.tensor([j], dtype=torch.int32, device=dev),
        "global_scale": torch.tensor([gscale], dtype=torch.float32, device=dev), "species": ["Human"],
        "graph_hop": t(hop, torch.int64), "graph_edge": t(edge, torch.int64),
        "joint_t5embed": t(pad(ref["t5_embedding"].astype(np.float32))),
        "static_rot_joint_mask": t(vec(static_rot, False), torch.bool),
        "static_pos_joint_mask": t(vec(static_pos, False), torch.bool),
        "memory_pose": t(pad(position[0:1])), "memory_rot6d": t(pad(rot6d[0:1])),
        "rot6d_a": t(pad(rot6d)), "ref_rot6d_a": t(pad(rot6d[0])), "parent_a": t(parents, torch.int64),
        "offset_a": t(rest),
        "image_embed": t(image_embed.astype(np.float32)), "ref_image_embed": t(ref["ref_image_embed"].astype(np.float32)),
    }
    return batch, j


def local_rotations(nets: Nets, ref: Mapping[str, Any], image_embed: Any) -> tuple[Any, Any]:
    """The model on the clip's tokens: each joint's BVH-local rotation every frame (F x J x 3 x 3, the reference BVH's
    Y-up frame) and its root-relative positions over the global scale (F x J x 3)."""
    import copy  # noqa: PLC0415

    import torch  # noqa: PLC0415

    batch, j = inference_batch(ref, image_embed, nets.dev)
    attention = copy.deepcopy(nets.cfg["model"]["attention_kwargs"])
    attention["seq_len"] = int(image_embed.shape[0])
    with torch.inference_mode():
        out = nets.model(batch, attention_kwargs=attention)
        rot = nets.rot6d(out["pred_rot6d"][0, :, :j].float().cpu())
    return rot.numpy().astype("float64"), out["pred_position"][0, :, :j].float().cpu().numpy()


# -- the skeleton's motion ---------------------------------------------------------------------------------------------

def reference(path: Path = HUMAN) -> dict[str, Any]:
    """The reference human (``HUMAN``) as numpy arrays: ``names`` and every packed array at its dtype and shape."""
    import numpy as np  # noqa: PLC0415

    doc = json.loads(Path(path).read_text())
    ref = {name: np.frombuffer(bytes.fromhex("".join(a["hex"])), np.dtype(a["dtype"])).reshape(a["shape"]).copy()
           for name, a in doc["arrays"].items()}
    ref["names"] = np.array(doc["names"])
    return ref


def pose_heights(ref: Mapping[str, Any], local: Any) -> Any:
    """How tall the posed skeleton stands each frame (F, metres), from its lowest joint to its highest point: the joints'
    and end sites' top along the reference's up axis (Y), or the top of the head, which sits ``standing_m`` above the
    lowest joint at rest (past the head joint, the rest pose's highest joint) and moves with it. Raised arms make it
    taller and a crouch shorter, as they make the matte's box."""
    import numpy as np  # noqa: PLC0415

    def heights(rotations: Any) -> Any:
        rot, pos = world(ref, rotations, np.zeros((len(rotations), 3)))
        ends = [pos[:, int(k), 1:2] + np.einsum("fij,j->fi", rot[:, int(k)], np.asarray(e, float))[:, 1:2]
                for k, e in zip(ref["end_joints"], ref["end_offsets"])]
        return pos[:, :, 1], np.concatenate([pos[:, :, 1], *ends], 1)

    joints, points = heights(np.tile(np.eye(3), (1, local.shape[1], 1, 1)))
    crown = int(np.argmax(joints[0]))
    above = float(ref["standing_m"]) - float(points[0].max() - points[0].min())
    joints, points = heights(local)
    return np.maximum(points.max(1), joints[:, crown] + above) - points.min(1)


def leg_scale(pos: Any, names: list[str], marks: Any, seen: Any) -> Any:
    """How many pixels a metre of the legs' height spans in the picture each frame (NaN where a pair of ``LEGS`` was
    not seen): MediaPipe's hips over its ankles (the middle of each pair seen) against the posed skeleton's (``pos``,
    F x J x 3, Y up, any root), both upright heights. A turn from the camera, raised arms or a shrug change neither; a
    crouch or spread legs shorten both. (A 3D weak-perspective fit of six leg landmarks was tried: the legs are nearly
    flat, so two pixels of noise stretched its scale up to 13 per cent.)"""
    import numpy as np  # noqa: PLC0415

    marks, seen, pos = np.asarray(marks, float), np.asarray(seen, float), np.asarray(pos, float)

    def middle(pair: tuple[int, int]) -> tuple[Any, Any]:
        ok = (seen[:, list(pair)] > 0.5) & np.isfinite(marks[:, list(pair), 1])
        y = np.where(ok, marks[:, list(pair), 1], 0.0).sum(1) / np.maximum(ok.sum(1), 1)
        ks = [names.index(LANDMARKS[m]) for m in pair]
        tall = np.where(ok, pos[:, ks, 1], 0.0).sum(1) / np.maximum(ok.sum(1), 1)
        return np.where(ok.any(1), y, np.nan), tall

    (hip_px, hip_m), (ankle_px, ankle_m) = middle(LEGS[0]), middle(LEGS[1])
    span_px, span_m = ankle_px - hip_px, hip_m - ankle_m
    return np.where((span_px > 0) & (span_m > 0.1), span_px / np.where(span_m > 0.1, span_m, 1.0), np.nan)


def legs_read(scale: Any) -> bool:
    """Whether ``scale`` (``leg_scale`` a frame, NaN where unread) has a reading for at least half the frames."""
    import numpy as np  # noqa: PLC0415

    if scale is None:
        return False
    s = np.asarray(scale, float)
    return bool(len(s)) and int((np.isfinite(s) & (s > 0)).sum()) * 2 >= len(s)


def travel(boxes: Any, width: int, height: int, hfov_deg: float, tall_m: Any, fps: float, scale: Any = None) -> Any:
    """The root's travel (F x 3, metres, the BVH's Y-up frame with the camera looking down -Z) in a still camera of
    ``hfov_deg``, across from the subject's box's middle, low-passed at 2 Hz and starting at the origin. Its depth comes
    from ``scale`` (F, pixels a metre of the legs, NaN where unread: ``leg_scale``) when at least half the frames have
    one, the gaps filled between their neighbours: legs a metre long at depth d span f / d pixels whatever the arms do.
    Otherwise from the box's height against how tall the posed skeleton stands that frame (``tall_m``, one number or one
    a frame: ``pose_heights``); the box's top is the hands when they are up, and hands, sleeves or hair the skeleton does
    not reach still read as a step towards the camera (0.16 m on the rendered arm-raise, 12 Dec 2026), which the legs
    do not. A box or legs cut off by the frame still read as a step away."""
    import numpy as np  # noqa: PLC0415

    f = (width / 2) / math.tan(math.radians(hfov_deg) / 2)
    b = np.asarray(boxes, float)
    depth = f * np.broadcast_to(np.asarray(tall_m, float), (len(b),)) / np.maximum(b[:, 3], 1.0)
    if legs_read(scale):
        s = np.asarray(scale, float)
        known = np.flatnonzero(np.isfinite(s) & (s > 0))
        depth = f / np.interp(np.arange(len(b)), known, s[known])
    across = (b[:, 0] + b[:, 2] / 2 - width / 2) * depth / f
    path = np.stack([across, np.zeros_like(across), -depth], 1)
    path = lowpass(path, 2.0, fps)
    return path - path[0]


def lowpass(x: Any, hz: float, fps: float) -> Any:
    """A zero-phase moving average about ``fps / hz`` frames wide (no SciPy needed for a box path)."""
    import numpy as np  # noqa: PLC0415

    width = max(1, int(round(fps / hz)) | 1)
    if len(x) < width:
        return x
    pad = width // 2
    padded = np.concatenate([np.repeat(x[:1], pad, 0), x, np.repeat(x[-1:], pad, 0)])
    kernel = np.ones(width) / width
    return np.stack([np.convolve(padded[:, k], kernel, mode="valid") for k in range(x.shape[1])], 1)


def turns_between(a: Any, b: Any) -> Any:
    """The least rotation taking each direction of ``a`` onto the same row of ``b`` (F x 3 each, any length): F x 3 x 3,
    the identity where either is zero."""
    import numpy as np  # noqa: PLC0415

    a = np.asarray(a, float)
    b = np.asarray(b, float)
    la, lb = np.linalg.norm(a, axis=1, keepdims=True), np.linalg.norm(b, axis=1, keepdims=True)
    ok = (la[:, 0] > 1e-9) & (lb[:, 0] > 1e-9)
    a, b = a / np.maximum(la, 1e-9), b / np.maximum(lb, 1e-9)
    v, c = np.cross(a, b), np.einsum("fi,fi->f", a, b)
    k = np.zeros((len(a), 3, 3))
    k[:, 0, 1], k[:, 0, 2], k[:, 1, 2] = -v[:, 2], v[:, 1], -v[:, 0]
    k[:, 1, 0], k[:, 2, 0], k[:, 2, 1] = v[:, 2], -v[:, 1], v[:, 0]
    out = np.eye(3) + k + k @ k / np.maximum(1 + c, 1e-9)[:, None, None]
    back = c < -1 + 1e-6                     # opposite: half a turn about an axis square to a
    if back.any():
        axis = np.cross(a[back], [1.0, 0.0, 0.0])
        flat = np.linalg.norm(axis, axis=1) < 1e-6
        axis[flat] = np.cross(a[back][flat], [0.0, 1.0, 0.0])
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
        out[back] = 2 * np.einsum("fi,fj->fij", axis, axis) - np.eye(3)
    out[~ok] = np.eye(3)
    return out


def aim_arms(ref: Mapping[str, Any], local: Any, points: Any) -> tuple[Any, dict[str, Any]]:
    """The model's local rotations (F x J x 3 x 3) with each ``AIMED`` bone turned onto the model's own joint positions
    (``points``, F x J x 3 in the reference BVH's frame, any scale): parents first, each bone's world rotation takes the
    least turn that lays its child's offset along the read line from it to its child, so the twist about the bone stays
    the rotations' own and every bone below follows. Returns the new local rotations and how far the bones turned
    (degrees: the median and 95th percentile over frames, and the most, each bone)."""
    import numpy as np  # noqa: PLC0415

    parents, offsets = ref["parents"].astype(int), ref["offsets"].astype(float)
    names = [str(n) for n in ref["names"]]
    aims = {names.index(b): names.index(c) for b, c in AIMED.items() if b in names and c in names}
    out, rot = np.array(local, float), np.zeros(np.shape(local))
    turned = {}
    for k in range(len(names)):
        p = parents[k]
        rot[:, k] = out[:, k] if p < 0 else rot[:, p] @ out[:, k]
        if k not in aims:
            continue
        c = aims[k]
        turn = turns_between(np.einsum("fij,j->fi", rot[:, k], offsets[c]), points[:, c] - points[:, k])
        rot[:, k] = turn @ rot[:, k]
        out[:, k] = rot[:, k] if p < 0 else np.swapaxes(rot[:, p], -1, -2) @ rot[:, k]
        deg = np.degrees(np.arccos(np.clip((np.trace(turn, axis1=-2, axis2=-1) - 1) / 2, -1, 1)))
        turned[names[k]] = {"median": round(float(np.median(deg)), 1), "p95": round(float(np.percentile(deg, 95)), 1),
                            "max": round(float(deg.max()), 1)}
    return out, turned


def world(ref: Mapping[str, Any], local: Any, root: Any) -> tuple[Any, Any]:
    """Forward kinematics on the reference BVH (Y up, metres): each joint's world rotation and position every frame."""
    import numpy as np  # noqa: PLC0415

    parents, offsets = ref["parents"].astype(int), ref["offsets"].astype(float)
    frames, joints = local.shape[:2]
    rot, pos = np.zeros((frames, joints, 3, 3)), np.zeros((frames, joints, 3))
    for k in range(joints):
        p = parents[k]
        if p < 0:
            rot[:, k], pos[:, k] = local[:, k], root + offsets[k]
        else:
            rot[:, k] = rot[:, p] @ local[:, k]
            pos[:, k] = pos[:, p] + np.einsum("fij,j->fi", rot[:, p], offsets[k])
    return rot, pos


def as_motion(mc: Any, ref: Mapping[str, Any], rot: Any, pos: Any) -> Any:
    """The world motion as ``motion_core.Motion`` (Z up, metres), rest rotations the identity as a BVH's are. The rig's
    ``Root`` (a helper bone on the ground under the hips) is left out, so the pelvis is the root and carries the
    travel, as ``motion_core``'s clean-up and every retarget expect."""
    import numpy as np  # noqa: PLC0415

    c = mc.Y_UP_TO_Z_UP
    names, parents = [str(n) for n in ref["names"]], [int(p) for p in ref["parents"]]
    rest = np.zeros((len(names), 3))
    for k, p in enumerate(parents):
        rest[k] = (rest[p] if p >= 0 else 0) + ref["offsets"][k]
    keep = [k for k, n in enumerate(names) if n != "Root"]
    new = {k: i for i, k in enumerate(keep)}
    ends = {new[int(k)]: c @ (rest[int(k)] + e) for k, e in zip(ref["end_joints"], ref["end_offsets"]) if int(k) in new}
    return mc.Motion(names=[names[k] for k in keep], parents=[new.get(parents[k], -1) for k in keep], fps=float(FPS),
                     rest_pos=rest[keep] @ c.T, rest_rot=np.tile(np.eye(3), (len(keep), 1, 1)),
                     rot=c @ rot[:, keep] @ c.T, pos=pos[:, keep] @ c.T, ends=ends)


# -- the check --------------------------------------------------------------------------------------------------------

def body_landmarks(models: str, frames: list[Any], fps: float) -> tuple[Any, Any]:
    """MediaPipe's Pose Landmarker (full, Apache-2.0) on each RGB frame: the 33 landmarks in pixels (F x 33 x 2) and
    their visibility (F x 33), NaN and 0 where nobody was found."""
    import mediapipe as mp  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    vision = mp.tasks.vision
    finder = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(Path(models) / "pose_landmarker_full.task")),
        running_mode=vision.RunningMode.VIDEO, num_poses=1))
    pts, seen = np.full((len(frames), 33, 2), np.nan), np.zeros((len(frames), 33))
    for i, rgb in enumerate(frames):
        h, w = rgb.shape[:2]
        got = finder.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)),
                                      round(i * 1000 / fps))
        if got.pose_landmarks:
            pts[i] = [[m.x * w, m.y * h] for m in got.pose_landmarks[0]]
            seen[i] = [float(m.visibility or 0.0) for m in got.pose_landmarks[0]]
    return pts, seen


def weak_fit(points: Any, marks: Any) -> Any:
    """The best weak-perspective view of 3D ``points`` (N x 3) onto picture ``marks`` (N x 2): any rotation, one scale
    and a shift, by least squares (the 2 x 3 affine fit, its rows then made orthogonal and of one length). Returns
    each point's distance from its mark, in the picture's pixels."""
    import numpy as np  # noqa: PLC0415

    a, b = points - points.mean(0), marks - marks.mean(0)
    m, *_ = np.linalg.lstsq(a, b, rcond=None)                   # 3 x 2: b ≈ a @ m
    u, sv, vt = np.linalg.svd(m.T, full_matrices=False)          # m.T = u diag(sv) vt, vt 2 x 3
    view = sv.mean() * u @ vt
    return np.linalg.norm(a @ view.T - b, axis=1)


def reprojection(pos: Any, names: list[str], marks: Any, seen: Any, boxes: Any) -> dict[str, Any]:
    """The skeleton against the picture: each frame the joints of ``LANDMARKS`` seen by the best weak-perspective
    camera (``weak_fit``) against the landmarks MediaPipe saw with visibility over 0.5 (six at least); the error is
    each landmark's distance from its joint, in pixels and as a share of the subject's box height. The camera is fitted
    afresh each frame, so this measures the body's shape in the picture, not where the skeleton faces."""
    import numpy as np  # noqa: PLC0415

    idx = [(m, names.index(j)) for m, j in LANDMARKS.items() if j in names]
    errs, shares, frames = [], [], 0
    for f in range(len(pos)):
        use = [(m, k) for m, k in idx if seen[f, m] > 0.5 and np.isfinite(marks[f, m]).all()]
        if len(use) < 6:
            continue
        e = weak_fit(np.array([pos[f, k] for _, k in use]), np.array([marks[f, m] for m, _ in use]))
        frames += 1
        errs += list(e)
        shares += list(e / max(float(boxes[f][3]), 1.0))
    if not errs:
        return {"frames_checked": 0}
    return {"frames_checked": frames, "median_px": round(float(np.median(errs)), 2),
            "p95_px": round(float(np.percentile(errs, 95)), 2), "median_share": round(float(np.median(shares)), 4)}


def joint_limits(local: Any, names: list[str]) -> dict[str, Any]:
    """Joints turned from rest past ``LIMITS_DEG``: how many of the checked joint-frames, and which joints most."""
    import numpy as np  # noqa: PLC0415

    over, checked, worst = 0, 0, {}
    for k, name in enumerate(names):
        if name not in LIMITS_DEG:
            continue
        cos = np.clip((np.trace(local[:, k], axis1=-2, axis2=-1) - 1) / 2, -1, 1)
        deg = np.degrees(np.arccos(cos))
        bad = int((deg > LIMITS_DEG[name]).sum())
        checked += len(deg)
        over += bad
        if bad:
            worst[name] = {"frames": bad, "max_deg": round(float(deg.max()), 1), "limit_deg": LIMITS_DEG[name]}
    return {"checked": checked, "over": over, "share": round(over / checked, 4) if checked else None, "joints": worst}


def verdict(rep: Mapping[str, Any], slide: Mapping[str, Any], limits: Mapping[str, Any]) -> list[str]:
    """The refusal codes a checked motion earns (none: it passes)."""
    codes = []
    if rep.get("median_share") is not None and rep["median_share"] > REPROJECTION_SHARE:
        codes.append("MOCAP_REPROJECTION_HIGH")
    if slide.get("cm_per_s") is not None and slide["cm_per_s"] > SLIDE_CM_S:
        codes.append("MOCAP_FOOT_SLIDE_HIGH")
    if limits.get("share") is not None and limits["share"] > LIMIT_SHARE:
        codes.append("MOCAP_JOINT_LIMITS")
    return codes


# -- the call ---------------------------------------------------------------------------------------------------------

def decode(tools: Mapping[str, str], path: str, most: int) -> tuple[Any, int, int, float]:
    """The clip at ``FPS`` frames a second, upright, as RGB uint8 (F x H x W x 3), and its source rate."""
    import numpy as np  # noqa: PLC0415

    local = ("-protocol_whitelist", "file,pipe")
    probe = subprocess.run([tools["ffprobe"], "-v", "error", *local, "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", path],
                           capture_output=True, text=True)
    streams = json.loads(probe.stdout or "{}").get("streams") or []
    if probe.returncode or not streams:
        raise ValueError(f"{path} is not a readable clip")
    s = streams[0]
    turned = [d.get("rotation", 0) for d in s.get("side_data_list") or []]
    width, height = (int(s["height"]), int(s["width"])) if turned and round(float(turned[0])) % 180 else \
        (int(s["width"]), int(s["height"]))
    n, _, d = str(s.get("r_frame_rate", "0/1")).partition("/")
    rate = float(n) / float(d or 1) if float(d or 1) else 0.0
    raw = subprocess.run([tools["ffmpeg"], "-nostdin", "-v", "error", *local, "-i", path, "-map", "0:v:0", "-vf",
                          f"fps={FPS}", "-frames:v", str(most), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True)
    if raw.returncode:
        raise ValueError(f"{path} did not decode: {raw.stderr.decode(errors='replace')[:200]}")
    frames = np.frombuffer(raw.stdout, np.uint8)
    return frames.reshape(-1, height, width, 3), width, height, rate


def run(spec: Mapping[str, Any], mc: Any, retarget: Callable[[Path, Mapping[str, Any]], dict[str, Any]] | None) -> dict[str, Any]:
    """One ``video.mocap`` call: the outputs under ``out/`` and the report's facts, or a ``MocapRefusal``."""
    import numpy as np  # noqa: PLC0415
    import torch  # noqa: PLC0415

    p, tools = spec["params"], spec["tools"]
    name = p.get("name", "mocap")
    clock, phases = time.time(), {}

    def lap(phase: str) -> None:
        nonlocal clock
        phases[phase], clock = round(time.time() - clock, 3), time.time()

    dev = "cuda" if torch.cuda.is_available() else "cpu"
    most = min(MOST_FRAMES, int(round(float(p.get("max_seconds", 10)) * FPS)))
    frames, width, height, rate = decode(tools, p["video"], most)
    if len(frames) < FEWEST_FRAMES:
        refuse("MOCAP_CLIP_TOO_SHORT", f"{len(frames)} frames")
    lap("decode")
    ref = reference()
    nets = Nets(tools["models"], tools["mocap"], dev)
    lap("load")
    boxes, crops, missing = [], [], 0
    with torch.inference_mode():
        for i in range(0, len(frames), MATTE_BATCH):
            g = torch.from_numpy(frames[i:i + MATTE_BATCH]).to(dev).permute(0, 3, 1, 2).float() / 255
            alpha = mattes(nets, g).cpu().numpy()
            for k in range(len(g)):
                mask, box = subject_box(alpha[k], width, height)
                if box is None:
                    missing += 1
                    box = boxes[-1] if boxes else None
                boxes.append(box)
                crops.append(crop(g[k], mask, box) if box else None)
    if missing * 4 >= len(frames) or not any(boxes):
        refuse("MOCAP_NO_SUBJECT", f"{missing} of {len(frames)} frames")
    lap("matte_crop")
    first = next(b for b in boxes if b)
    boxes = [b or first for b in boxes]
    blank = next(c for c in crops if c is not None)
    with torch.inference_mode():
        tokens = embed(nets, [c if c is not None else blank for c in crops])
    lap("dinov2")
    local, points = local_rotations(nets, ref, tokens)
    local, arms = aim_arms(ref, local, points)
    lap("model")
    standing = float(ref["standing_m"])
    hfov = float(p.get("hfov_deg", 60))
    step = CHECK_EVERY
    marks, seen = body_landmarks(tools["models"], list(frames[::step]), FPS / step)
    scale = np.full(len(local), np.nan)
    scale[::step] = leg_scale(world(ref, local, np.zeros((len(local), 3)))[1][::step], [str(n) for n in ref["names"]],
                              marks, seen)
    moving = p.get("travel", "image") == "image"
    depth_from = ("legs" if legs_read(scale) else "box") if moving else None
    root = travel(boxes, width, height, hfov, pose_heights(ref, local), FPS, scale) if moving else \
        np.zeros((len(local), 3))
    lap("landmarks")
    rot, pos = world(ref, local, root)
    raw = as_motion(mc, ref, rot, pos)
    names = list(raw.names)
    posed = mc.retarget(raw, mc.skeleton_of(raw), {n: n for n in names})
    cleaned = mc.cleanup(posed, CLEANUP)
    motion = mc.posed_motion(posed)
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.bvh").write_text(mc.write_bvh(motion))
    (OUT / "motion.json").write_text(json.dumps(mc.source_doc(motion, feet=FEET), separators=(",", ":")) + "\n")
    lap("bvh")
    found = int((seen.max(1) > 0).sum()) * step
    rep = reprojection(motion.pos[::step], names, marks, seen, boxes[::step])
    scores = mc.motion_scores(posed)
    slide = {"cm_per_s": None if scores["skate_mean"] is None else round(scores["skate_mean"] * 100, 2),
             "planted_samples": scores["planted_samples"], "jerk_p99_m_s3": scores["jerk_p99"],
             "penetration_m": scores["penetration"]}
    limits = joint_limits(posed.basis[:, :, :3, :3], names)
    codes = verdict(rep, slide, limits)
    lap("check")
    # The seconds go to the log, never the report (a repeat call stays cacheable).
    print(json.dumps({"mocap_phases_s": phases, "gpu_peak_gib": round(torch.cuda.max_memory_allocated() / 2**30, 2)
                      if dev == "cuda" else None}), flush=True)
    facts = {"frames": len(frames), "fps": FPS, "source_fps": round(rate, 4), "size": [width, height],
             "subject_missing_frames": missing, "person_frames": found, "hfov_deg": hfov,
             "travel": p.get("travel", "image"), "travel_depth_from": depth_from,
             "skeleton": {"joints": len(names), "standing_m": round(standing, 4)},
             "arms_aimed_deg": arms,
             "cleanup": [{"pass": row["pass"], "skate_before_m_s": row["before"]["skate_mean"],
                          "skate_after_m_s": row["after"]["skate_mean"], "detail": row["detail"]}
                         for row in cleaned["passes"]],
             "check": {"reprojection": rep, "foot_slide": slide, "joint_limits": limits,
                       "limits": {"reprojection_median_share": REPROJECTION_SHARE, "slide_cm_per_s": SLIDE_CM_S,
                                  "joint_limit_share": LIMIT_SHARE},
                       "refusals": codes, "passed": not codes},
             "device": dev}
    if found * 2 < len(frames):
        facts["check"].update(refusals=["MOCAP_NO_PERSON"], passed=False)
        (OUT / "report.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
        refuse("MOCAP_NO_PERSON", f"{found} of {len(frames)} frames")
    if codes:
        (OUT / "report.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
        refuse(codes[0], json.dumps({c: facts["check"][k] for c, k in (
            ("MOCAP_REPROJECTION_HIGH", "reprojection"), ("MOCAP_FOOT_SLIDE_HIGH", "foot_slide"),
            ("MOCAP_JOINT_LIMITS", "joint_limits")) if c in codes})[:240])
    if p.get("figure") and retarget is not None:
        facts["retarget"] = retarget(OUT / f"{name}.bvh", p)
    return facts
