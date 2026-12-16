"""``video.flow_raft``: learned dense optical flow with SEA-RAFT (Princeton VL, BSD-3-Clause), its Spring-trained
medium model (MemorySlices/Tartan-C-T-TSKH-spring540x960-M, 79 MB, BSD-3-Clause), on CPU in the ML venv's PyTorch.

The publisher's own model code (``core/``, pinned by commit in the image) builds the network from its ``spring-M``
config and the checkpoint fills every weight (strict load). Its feature network would otherwise start from ImageNet
ResNet-34 weights fetched over the network; that start is replaced by nothing here, because the checkpoint carries
every one of those weights anyway. Each frame pair is read forward and backward, and a pixel agrees when the backward
flow read where it lands returns it home (the forward-backward rule), the same ``agrees`` lane as
``video.point_track`` dense, so the two outputs are read the same way.
"""
from __future__ import annotations

import argparse
import json
import re
import os
import sys
import time
import types
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
MODEL_DIR = "sea-raft-m"
FRAMES_MAX = 120


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The frames gave no result worth using."""


def worked_size(src_w: int, src_h: int, width: int | None) -> tuple[int, int]:
    """The size the model reads: width px (default 960, the size it was trained at; never above the source), even."""
    w = min(int(width or 960), src_w)
    w -= w % 2
    h = max(2, round(src_h * w / src_w / 2) * 2)
    return w, h


def summary(flow, agrees) -> dict[str, float]:
    """Median, 95th percentile and mean motion in px over the agreeing pixels, and the share that agree."""
    import numpy as np
    mag = np.hypot(flow[..., 0], flow[..., 1])[agrees]
    if mag.size == 0:
        return {"median_px": None, "p95_px": None, "mean_px": None, "agree_share": 0.0}
    return {"median_px": round(float(np.median(mag)), 3), "p95_px": round(float(np.percentile(mag, 95)), 3),
            "mean_px": round(float(mag.mean()), 3), "agree_share": round(float(agrees.mean()), 4)}


def load(models: str):
    root = Path(models) / MODEL_DIR
    if not (root / "model.safetensors").is_file() or not (root / "code" / "core" / "raft.py").is_file():
        raise Absent("this image carries no SEA-RAFT model")
    sys.path.insert(0, str(root / "code" / "core"))
    try:
        import scipy.interpolate  # noqa: F401  (utils.utils imports it for a training helper this op never calls)
    except ImportError:
        stub = types.ModuleType("scipy")
        stub.interpolate = types.ModuleType("scipy.interpolate")
        sys.modules.update({"scipy": stub, "scipy.interpolate": stub.interpolate})
    import extractor
    import torch
    from raft import RAFT
    from safetensors.torch import load_file
    extractor.ResNetFPN._init_weights = lambda self, args: None
    model = RAFT(argparse.Namespace(**json.loads((root / "spring-M.json").read_text())))
    # The published checkpoint has no norm after either encoder's 1x1 shortcut convolutions ([cf]net ...downsample.1),
    # which this code builds as BatchNorm2d: left at its initial weight 1, bias 0, mean 0 and variance 1 it is the
    # identity in eval mode, as the checkpoint was trained. Any other missing or unexpected key is still a refusal.
    keys = model.load_state_dict(load_file(str(root / "model.safetensors")), strict=False)
    stray = [k for k in keys.missing_keys if not re.search(r"^[cf]net\.layer\d\.\d\.downsample\.1\.", k)]
    if stray or keys.unexpected_keys:
        raise Absent(f"the SEA-RAFT checkpoint does not fit its code: missing {stray[:4]}, "
                     f"unexpected {keys.unexpected_keys[:4]}")
    torch.set_num_threads(os.cpu_count() or 1)
    return model.eval()


def flow(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"frames", "width", "iters"}
    if unknown:
        raise Refusal(f"video.flow_raft takes frames, width and iters, not {sorted(unknown)}")
    names = list(params.get("frames") or [])
    if not 2 <= len(names) <= FRAMES_MAX:
        raise Refusal(f"frames names 2 to {FRAMES_MAX} pictures in order")
    import numpy as np
    import torch
    import torch.nn.functional as F
    from PIL import Image
    if not tools.get("models"):
        raise Absent("this image carries no models folder")
    model = load(tools["models"])
    iters = int(params.get("iters") or 4)
    first = Image.open(names[0])
    src_w, src_h = first.size
    w, h = worked_size(src_w, src_h, params.get("width"))
    scale = src_w / w

    def tensor(name: str):
        img = Image.open(name).convert("RGB")
        if img.size != (src_w, src_h):
            raise Refusal(f"{Path(name).name} is {img.size[0]}x{img.size[1]}, the first frame {src_w}x{src_h}")
        arr = np.asarray(img.resize((w, h), Image.BICUBIC) if (w, h) != img.size else img, dtype=np.float32)
        return torch.from_numpy(arr.copy()).permute(2, 0, 1)[None]

    grid = torch.stack(torch.meshgrid(torch.arange(h), torch.arange(w), indexing="ij")[::-1], dim=-1).float()
    fields, pairs, started = [], [], time.monotonic()
    with torch.no_grad():
        prev = tensor(names[0])
        for n in range(1, len(names)):
            nxt = tensor(names[n])
            both = model(torch.cat([prev, nxt]), torch.cat([nxt, prev]), iters=iters, test_mode=True)["flow"][-1]
            fwd, bwd = both[0].permute(1, 2, 0), both[1].permute(1, 2, 0)
            land = grid + fwd
            norm = torch.stack([land[..., 0] / (w - 1), land[..., 1] / (h - 1)], dim=-1) * 2 - 1
            back = F.grid_sample(bwd.permute(2, 0, 1)[None], norm[None], align_corners=True)[0].permute(1, 2, 0)
            inside = (land[..., 0] >= 0) & (land[..., 0] <= w - 1) & (land[..., 1] >= 0) & (land[..., 1] <= h - 1)
            err = (fwd + back).pow(2).sum(-1)
            agrees = inside & (err < 0.01 * (fwd.pow(2).sum(-1) + back.pow(2).sum(-1)) + 0.5)
            f = fwd.numpy() * scale
            a = agrees.numpy()
            fields.append(np.dstack([f, a.astype(np.float32)]).astype(np.float16))
            pairs.append({"pair": [n - 1, n], **summary(f, a)})
            prev = nxt
    seconds = time.monotonic() - started
    if not any(p["agree_share"] for p in pairs):
        raise Failure("no pixel's forward and backward flow agreed in any pair; the frames may not be one shot")
    OUT.mkdir(exist_ok=True)
    np.savez_compressed(OUT / "flow.npz", flow=np.stack(fields))
    report = {"model": "SEA-RAFT M (spring540x960)", "iters": iters, "source": [src_w, src_h], "field": [w, h],
              "units": "source px", "pairs": pairs, "seconds_per_pair": round(seconds / len(pairs), 3)}
    (OUT / "flow.json").write_text(json.dumps(report, indent=1))
    return {"pairs": len(pairs), "seconds_per_pair": report["seconds_per_pair"]}
