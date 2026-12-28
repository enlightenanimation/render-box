"""Cold-start layer optimizer for render images, weights, and binaries.

Advisory-only, standard-library only, zero live cloud or network calls, and OFF unless explicitly opted in via
``ColdStartPlanner`` instantiation or ``COLDSTART_ENV_VAR``. Reads an image manifest (``MANIFEST.json`` schema) plus
optional on-demand weight specs (``weights/*.json`` schema) and an op frequency histogram to classify artifacts into:

- ``hot_baked``: baked directly into the slimmed container base layer (always-needed core runtime or high-frequency ops).
- ``warm_prepull``: kept in a node-local persistent cache / DaemonSet pre-pull volume (medium-frequency ops or large
  frequently used weights that should not inflate base container image pulls).
- ``on_demand_lazy``: fetched on first invocation from content-addressed blob/mirror storage (rare or giant specialist
  weights such as multi-GB generation/restoration models).

To avoid double-counting or negative image sizes, the planner explicitly separates:
- base image weights (installed into the base image layer),
- ML-set weights (marked with ``render_ml.sh`` in manifest notes), and
- on-demand weight specs (loaded from ``weights/*.json``, deduplicated by artifact name).

Boot-time outputs align with fleet warm-pool planning via top-level ``boot_s`` (dict with ``baseline_boot_s``,
``hot_baked_boot_s``, ``warm_prepull_boot_s``, ``optimized_boot_s``, ``cold_boot_reduction_s``,
``cold_boot_reduction_pct``), top-level ``optimized_boot_s`` and ``baseline_boot_s`` floats, ``boot_s_by_tier``, and
``boot_s_by_image``.
"""

from __future__ import annotations

import json
import os
import re
import shlex
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

COLDSTART_ENV_VAR = "RENDER_COLDSTART_OPTIMIZER_ENABLED"
PLAN_SCHEMA = "render.coldstart_plan.v1"

TIER_HOT = "hot_baked"
TIER_WARM = "warm_prepull"
TIER_LAZY = "on_demand_lazy"
TIERS = (TIER_HOT, TIER_WARM, TIER_LAZY)

_MB = 1_000_000.0
_GB = 1_000_000_000.0
_TRUTHY = frozenset({"1", "true", "yes", "on"})

_OP_TOKEN_RE = re.compile(r"\b([a-z][a-z0-9_]*\.[a-z][a-z0-9_.]*)\b")
_IGNORED_OP_SUFFIXES = (
    ".bin",
    ".cfg",
    ".ckpt",
    ".csv",
    ".gz",
    ".json",
    ".jsonl",
    ".md",
    ".npz",
    ".onnx",
    ".pt",
    ".pth",
    ".py",
    ".safetensors",
    ".sh",
    ".task",
    ".tgz",
    ".txt",
    ".whl",
    ".xml",
    ".xz",
    ".yaml",
    ".yml",
    ".zip",
)
_IGNORED_OP_PREFIXES = (
    "apache",
    "creativecommons",
    "download.",
    "github.",
    "huggingface.",
    "litert",
    "nvidia.",
    "storage.",
    "torchvision.",
    "www.",
)

# Core runtime binaries/packages always required on worker boot regardless of op histogram.
DEFAULT_CORE_BINARIES: frozenset[str] = frozenset({
    "ffmpeg",
    "ffmpeg-apt",
    "ffprobe",
    "python",
    "uv",
    "util-linux-setpriv",
    "numpy",
    "pillow",
    "httpx",
    "node",
})

# Explicit fallback mapping for manifest entries whose notes omit dotted op names.
DEFAULT_ARTIFACT_OPS: dict[str, tuple[str, ...]] = {
    "ffmpeg": ("media.transcode", "video.frames", "audio.process"),
    "ffmpeg-apt": ("media.transcode", "video.frames", "audio.process"),
    "blender": ("blender.render", "blender.preview"),
    "whisper.cpp": ("audio.transcribe",),
    "whisper.cpp-server": ("audio.transcribe",),
    "ggml-small.bin": ("audio.transcribe",),
    "tesseract-ocr": ("image.ocr",),
    "mediapipe": ("video.pose", "video.face_landmarks"),
    "face_landmarker.task": ("video.face_landmarks",),
    "pose_landmarker_lite.task": ("video.pose",),
    "pose_landmarker_full.task": ("video.pose",),
    "hand_landmarker.task": ("video.hand_landmarks",),
    "rembg-u2net": ("image.remove_bg",),
    "rembg-isnet-general-use": ("image.remove_bg",),
    "birefnet-general": ("image.remove_bg", "video.matte"),
    "birefnet-general-lite": ("image.remove_bg", "video.matte"),
    "birefnet-lite-code": ("image.remove_bg", "video.matte"),
    "sam2.1-hiera-small": ("video.segment", "image.segment"),
    "grounding-dino-tiny": ("image.detect", "video.detect"),
    "rf-detr-small": ("image.detect", "video.detect"),
    "rf-detr-seg-small": ("image.segment", "video.segment"),
    "depth-anything-v2-small": ("image.depth",),
    "video-depth-anything-small": ("video.depth",),
    "yunet-2023mar": ("video.face_detect",),
    "sface-2021dec": ("video.face_match",),
    "beat_this-final0": ("audio.beats",),
    "beat_this-small0": ("audio.beats",),
    "vittrack-2023sep": ("video.track",),
    "lama-fp32": ("image.inpaint",),
    "ch_PP-OCRv5_det_mobile": ("image.ocr",),
    "ch_PP-OCRv5_rec_mobile": ("image.ocr",),
    "en_PP-OCRv5_rec_mobile": ("image.ocr",),
    "doctr-fast_base": ("image.ocr",),
    "doctr-db_mobilenet_v3_large": ("image.ocr",),
    "doctr-crnn_vgg16_bn": ("image.ocr",),
    "doctr-crnn_mobilenet_v3_small_pt": ("image.ocr",),
    "spkrec-ecapa-voxceleb": ("audio.speaker_embed",),
    "parakeet-tdt-0.6b-v3-int8": ("audio.transcribe",),
    "graphviz": ("graphviz.render",),
    "gifsicle": ("video.gif",),
    "librsvg": ("svg.render",),
    "libvips": ("image.convert",),
    "glslang": ("glsl.render",),
    "texlive": ("manim.render",),
    "resvg": ("svg.render",),
    "msdfgen": ("font.msdf",),
    "typst": ("typst.compile",),
    "d2": ("d2.render",),
    "hyperframes": ("web.capture", "web.snapshot"),
    "chrome-headless-shell": ("web.capture", "web.snapshot"),
    "lottie-web": ("lottie.render",),
    "lavasr-v2-enhancer": ("audio.enhance",),
    "lavasr-denoiser": ("audio.enhance",),
}


@dataclass(frozen=True)
class ColdStartPolicy:
    """Thresholds and cost/throughput parameters for layer classification and savings estimates."""

    hot_min_share: float = 0.20
    warm_min_share: float = 0.03
    hot_max_artifact_bytes: int = 750 * 1024 * 1024
    warm_max_artifact_bytes: int = 5 * 1024**3
    hot_pins: frozenset[str] = field(default_factory=frozenset)
    warm_pins: frozenset[str] = field(default_factory=frozenset)
    lazy_pins: frozenset[str] = field(default_factory=frozenset)
    core_binaries: frozenset[str] = DEFAULT_CORE_BINARIES

    # Throughput and boot model (transparent estimates, fully caller-overridable).
    image_pull_mbps: float = 1200.0
    warm_local_mbps: float = 8000.0
    lazy_pull_mbps: float = 1600.0
    base_boot_overhead_s: float = 4.0
    layer_unpack_s_per_gb: float = 2.0
    warm_mount_overhead_s: float = 0.25
    registry_egress_usd_per_gb: float = 0.087
    storage_usd_per_gb_month: float = 0.02
    cold_boots_per_1000_jobs: int = 300
    jobs_scale: int = 1000
    fallback_binary_bytes: int = 0
    fallback_weight_bytes: int = 0
    prepull_cache_root: str = "/var/cache/render-layers"

    def __post_init__(self) -> None:
        if not (0.0 <= self.warm_min_share <= self.hot_min_share <= 1.0):
            raise ValueError("require 0 <= warm_min_share <= hot_min_share <= 1")
        for name in ("image_pull_mbps", "warm_local_mbps", "lazy_pull_mbps"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be > 0")
        if self.cold_boots_per_1000_jobs < 0 or self.jobs_scale <= 0:
            raise ValueError("cold_boots_per_1000_jobs must be >= 0 and jobs_scale > 0")


@dataclass(frozen=True)
class ArtifactPlan:
    """Classification decision for one manifest binary or weight artifact."""

    name: str
    kind: str  # "binary" | "weight" | "weight_spec"
    tier: str
    size_bytes: int
    size_source: str  # "manifest" | "weight_spec" | "estimated" | "unknown"
    images: tuple[str, ...]
    ops: tuple[str, ...]
    call_share: float
    ml_set: bool
    already_external: bool
    sha256: str | None
    source: str | None
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _extract_ops(note: str, name: str, custom_map: Mapping[str, Sequence[str]]) -> tuple[str, ...]:
    found: list[str] = []
    for key in (custom_map.get(name), DEFAULT_ARTIFACT_OPS.get(name)):
        if key:
            for op in key:
                if op not in found:
                    found.append(op)
    if note:
        for match in _OP_TOKEN_RE.findall(note):
            if match.endswith(_IGNORED_OP_SUFFIXES) or match.startswith(_IGNORED_OP_PREFIXES):
                continue
            if all(part.isdigit() for part in match.split(".")):
                continue
            if match.startswith("v") and len(match) <= 6 and match[1:2].isdigit():
                continue
            if "." in match and len(match) >= 5 and match not in found:
                # Filter out short filename/module tokens that look like versions or scripts (e.g. "models.txt").
                head, tail = match.split(".", 1)
                if head in ("e", "i", "v", "lib", "op", "os", "sys"):
                    continue
                if tail in ("co", "com", "io", "net", "org", "edu", "gov", "ai"):
                    continue
                found.append(match)
    return tuple(found)


def _transfer_s(size_bytes: int, mbps: float, *, unpack_s_per_gb: float = 0.0) -> float:
    if size_bytes <= 0:
        return 0.0
    bytes_per_s = (mbps * 1_000_000.0) / 8.0
    return (size_bytes / bytes_per_s) + (size_bytes / _GB) * unpack_s_per_gb


def _boot_row(
    *,
    baseline_s: float,
    hot_baked_s: float,
    warm_prepull_s: float,
    optimized_s: float,
) -> dict[str, float]:
    reduction_s = max(0.0, baseline_s - optimized_s)
    reduction_pct = (reduction_s / baseline_s * 100.0) if baseline_s > 0 else 0.0
    return {
        "baseline_boot_s": round(baseline_s, 3),
        "hot_baked_boot_s": round(hot_baked_s, 3),
        "warm_prepull_boot_s": round(warm_prepull_s, 3),
        "optimized_boot_s": round(optimized_s, 3),
        "cold_boot_reduction_s": round(reduction_s, 3),
        "cold_boot_reduction_pct": round(reduction_pct, 2),
    }


class ColdStartPlanner:
    """Pure, offline planner classifying manifest binaries and weights into hot/warm/lazy layers."""

    def __init__(
        self,
        manifest: Mapping[str, Any],
        *,
        weight_specs: Sequence[Mapping[str, Any]] = (),
        policy: ColdStartPolicy | None = None,
        artifact_ops: Mapping[str, Sequence[str]] | None = None,
    ) -> None:
        self.manifest = manifest
        self.weight_specs = list(weight_specs)
        self.policy = policy if policy is not None else ColdStartPolicy()
        self.artifact_ops: dict[str, Sequence[str]] = dict(artifact_ops or {})

    @classmethod
    def from_paths(
        cls,
        manifest_path: str | os.PathLike[str],
        *,
        weights_dir: str | os.PathLike[str] | None = None,
        policy: ColdStartPolicy | None = None,
        artifact_ops: Mapping[str, Sequence[str]] | None = None,
    ) -> "ColdStartPlanner":
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        specs: list[Mapping[str, Any]] = []
        if weights_dir is not None:
            wdir = Path(weights_dir)
            if wdir.is_dir():
                for path in sorted(wdir.glob("*.json")):
                    specs.append(json.loads(path.read_text(encoding="utf-8")))
        return cls(manifest, weight_specs=specs, policy=policy, artifact_ops=artifact_ops)

    def _call_share_map(self, op_frequencies: Mapping[str, float]) -> dict[str, float]:
        cleaned = {str(k): max(0.0, float(v)) for k, v in op_frequencies.items() if float(v) > 0}
        total = sum(cleaned.values())
        if total <= 0:
            return {}
        return {k: v / total for k, v in cleaned.items()}

    def _classify(
        self,
        *,
        name: str,
        kind: str,
        size_bytes: int,
        images: tuple[str, ...],
        ops: tuple[str, ...],
        call_share: float,
    ) -> tuple[str, str]:
        pol = self.policy
        if name in pol.hot_pins:
            return TIER_HOT, "pinned_hot"
        if name in pol.warm_pins:
            return TIER_WARM, "pinned_warm"
        if name in pol.lazy_pins:
            return TIER_LAZY, "pinned_lazy"
        if kind == "binary" and name in pol.core_binaries:
            return TIER_HOT, "core_runtime"
        if kind == "weight_spec":
            if call_share >= pol.hot_min_share and size_bytes <= pol.hot_max_artifact_bytes:
                return TIER_HOT, "high_frequency_spec"
            if call_share >= pol.warm_min_share and size_bytes <= pol.warm_max_artifact_bytes:
                return TIER_WARM, "medium_frequency_spec"
            return TIER_LAZY, "on_demand_weight_spec"
        if kind == "binary" and "agent-harness" in images and len(images) >= 2:
            return TIER_HOT, "shared_multi_image_binary"
        if call_share >= pol.hot_min_share:
            if size_bytes > pol.hot_max_artifact_bytes:
                return TIER_WARM, "frequent_but_oversized_for_base_layer"
            return TIER_HOT, "high_frequency_op"
        if call_share >= pol.warm_min_share:
            if size_bytes > pol.warm_max_artifact_bytes:
                return TIER_LAZY, "oversized_for_node_cache"
            return TIER_WARM, "medium_frequency_op"
        if not ops and kind == "binary":
            return TIER_WARM, "unmapped_binary_node_cache"
        if call_share <= 0.0:
            return TIER_LAZY, "zero_observed_calls"
        return TIER_LAZY, "low_frequency_op"

    def _collect_artifacts(self, shares: Mapping[str, float]) -> list[ArtifactPlan]:
        pol = self.policy
        seen_names: set[str] = set()
        items: list[ArtifactPlan] = []

        for binary in sorted(self.manifest.get("binaries") or [], key=lambda x: str(x.get("name", ""))):
            name = str(binary.get("name", ""))
            if not name:
                continue
            seen_names.add(name)
            note = str(binary.get("note") or "")
            raw_size = binary.get("size_bytes")
            if isinstance(raw_size, int) and raw_size >= 0:
                size_bytes, size_source = raw_size, "manifest"
            elif pol.fallback_binary_bytes > 0:
                size_bytes, size_source = pol.fallback_binary_bytes, "estimated"
            else:
                size_bytes, size_source = 0, "unknown"
            images = tuple(sorted(str(i) for i in (binary.get("images") or [])))
            ops = _extract_ops(note, name, self.artifact_ops)
            share = min(1.0, sum(shares.get(op, 0.0) for op in ops))
            ml_set = False
            already_external = "never baked" in note.lower()
            if already_external:
                tier, reason = TIER_WARM, "already_external_node_install"
            else:
                tier, reason = self._classify(
                    name=name,
                    kind="binary",
                    size_bytes=size_bytes,
                    images=images,
                    ops=ops,
                    call_share=share,
                )
            items.append(
                ArtifactPlan(
                    name=name,
                    kind="binary",
                    tier=tier,
                    size_bytes=size_bytes,
                    size_source=size_source,
                    images=images,
                    ops=ops,
                    call_share=round(share, 6),
                    ml_set=ml_set,
                    already_external=already_external,
                    sha256=str(binary["sha256"]) if binary.get("sha256") else None,
                    source=str(binary["source"]) if binary.get("source") else None,
                    reason=reason,
                )
            )

        for weight in sorted(self.manifest.get("weights") or [], key=lambda x: str(x.get("name", ""))):
            name = str(weight.get("name", ""))
            if not name:
                continue
            seen_names.add(name)
            note = str(weight.get("note") or "")
            raw_size = weight.get("size_bytes")
            if isinstance(raw_size, int) and raw_size >= 0:
                size_bytes, size_source = raw_size, "manifest"
            elif pol.fallback_weight_bytes > 0:
                size_bytes, size_source = pol.fallback_weight_bytes, "estimated"
            else:
                size_bytes, size_source = 0, "unknown"
            images = tuple(sorted(str(i) for i in (weight.get("images") or [])))
            ops = _extract_ops(note, name, self.artifact_ops)
            share = min(1.0, sum(shares.get(op, 0.0) for op in ops))
            ml_set = "render_ml.sh" in note
            already_external = "never baked" in note.lower()
            tier, reason = self._classify(
                name=name,
                kind="weight",
                size_bytes=size_bytes,
                images=images,
                ops=ops,
                call_share=share,
            )
            items.append(
                ArtifactPlan(
                    name=name,
                    kind="weight",
                    tier=tier,
                    size_bytes=size_bytes,
                    size_source=size_source,
                    images=images,
                    ops=ops,
                    call_share=round(share, 6),
                    ml_set=ml_set,
                    already_external=already_external,
                    sha256=str(weight["sha256"]) if weight.get("sha256") else None,
                    source=str(weight["source"]) if weight.get("source") else None,
                    reason=reason,
                )
            )

        for spec in sorted(self.weight_specs, key=lambda x: str(x.get("name", ""))):
            name = str(spec.get("name", ""))
            if not name or name in seen_names:
                continue
            seen_names.add(name)
            raw_size = spec.get("total_bytes")
            if isinstance(raw_size, int) and raw_size >= 0:
                size_bytes, size_source = raw_size, "weight_spec"
            else:
                size_bytes, size_source = 0, "unknown"
            ops = tuple(sorted(str(o) for o in (spec.get("operations") or [])))
            share = min(1.0, sum(shares.get(op, 0.0) for op in ops))
            tier, reason = self._classify(
                name=name,
                kind="weight_spec",
                size_bytes=size_bytes,
                images=(),
                ops=ops,
                call_share=share,
            )
            files = spec.get("files") or []
            primary_source = str(files[0]["url"]) if files and isinstance(files[0], Mapping) and files[0].get("url") else None
            primary_sha = str(files[0]["sha256"]) if files and isinstance(files[0], Mapping) and files[0].get("sha256") else None
            items.append(
                ArtifactPlan(
                    name=name,
                    kind="weight_spec",
                    tier=tier,
                    size_bytes=size_bytes,
                    size_source=size_source,
                    images=(),
                    ops=ops,
                    call_share=round(share, 6),
                    ml_set=False,
                    already_external=True,
                    sha256=primary_sha,
                    source=primary_source,
                    reason=reason,
                )
            )

        return items

    def plan(self, op_frequencies: Mapping[str, float] | None = None) -> dict[str, Any]:
        """Compute deterministic layer classifications, boot-time estimates, and per-1,000-job savings."""
        pol = self.policy
        shares = self._call_share_map(op_frequencies or {})
        artifacts = self._collect_artifacts(shares)

        tiers: dict[str, list[ArtifactPlan]] = {tier: [] for tier in TIERS}
        for item in artifacts:
            tiers[item.tier].append(item)

        tier_bytes = {tier: sum(a.size_bytes for a in tiers[tier]) for tier in TIERS}
        tier_counts = {tier: len(tiers[tier]) for tier in TIERS}

        # Separate catalog totals from base-image totals (never double-count ML-set weights or weight_specs).
        catalog_manifest_bytes = sum(a.size_bytes for a in artifacts if a.kind in ("binary", "weight"))
        ml_set_bytes = sum(a.size_bytes for a in artifacts if a.ml_set)
        non_ml_weight_bytes = sum(a.size_bytes for a in artifacts if a.kind == "weight" and not a.ml_set)
        weight_spec_bytes = sum(a.size_bytes for a in artifacts if a.kind == "weight_spec")

        removed_manifest_bytes = sum(
            a.size_bytes
            for a in artifacts
            if a.kind in ("binary", "weight") and not a.already_external and a.tier in (TIER_WARM, TIER_LAZY)
        )
        # Image-level summary grounded in each image's manifest size_bytes.
        boot_s_by_image: dict[str, dict[str, float]] = {}
        image_summary: dict[str, dict[str, Any]] = {}
        primary_boot: dict[str, float] | None = None
        primary_image_name = ""

        for img in sorted(self.manifest.get("images") or [], key=lambda x: str(x.get("name", ""))):
            img_name = str(img.get("name", ""))
            img_bytes = int(img.get("size_bytes") or 0)
            img_artifacts = [
                a
                for a in artifacts
                if img_name in a.images and a.kind in ("binary", "weight") and not a.ml_set and not a.already_external
            ]
            img_warm_bytes = sum(a.size_bytes for a in img_artifacts if a.tier == TIER_WARM)
            img_lazy_bytes = sum(a.size_bytes for a in img_artifacts if a.tier == TIER_LAZY)
            removable_bytes = min(img_bytes, img_warm_bytes + img_lazy_bytes)
            slim_base_bytes = max(0, img_bytes - removable_bytes)
            expected_lazy_bytes = sum(a.size_bytes * a.call_share for a in img_artifacts if a.tier == TIER_LAZY)

            baseline_s = pol.base_boot_overhead_s + _transfer_s(
                img_bytes, pol.image_pull_mbps, unpack_s_per_gb=pol.layer_unpack_s_per_gb
            )
            hot_s = pol.base_boot_overhead_s + _transfer_s(
                slim_base_bytes, pol.image_pull_mbps, unpack_s_per_gb=pol.layer_unpack_s_per_gb
            )
            warm_s = (
                hot_s
                + (pol.warm_mount_overhead_s if img_warm_bytes > 0 else 0.0)
                + _transfer_s(img_warm_bytes, pol.warm_local_mbps)
            )
            opt_s = warm_s + _transfer_s(int(expected_lazy_bytes), pol.lazy_pull_mbps)
            row = _boot_row(baseline_s=baseline_s, hot_baked_s=hot_s, warm_prepull_s=warm_s, optimized_s=opt_s)
            boot_s_by_image[img_name] = row
            image_summary[img_name] = {
                "manifest_size_bytes": img_bytes,
                "manifest_size_mb": round(img_bytes / _MB, 2),
                "slim_base_bytes": slim_base_bytes,
                "slim_base_mb": round(slim_base_bytes / _MB, 2),
                "image_reduction_bytes": removable_bytes,
                "image_reduction_mb": round(removable_bytes / _MB, 2),
                "image_reduction_pct": round((removable_bytes / img_bytes * 100.0) if img_bytes > 0 else 0.0, 2),
                "warm_prepull_bytes": img_warm_bytes,
                "lazy_on_demand_bytes": img_lazy_bytes,
                "ml_set_excluded_bytes": sum(a.size_bytes for a in artifacts if img_name in a.images and a.ml_set),
                "already_external_bytes": sum(
                    a.size_bytes for a in artifacts if img_name in a.images and a.already_external
                ),
                **row,
            }
            if img_name == "render-cpu-film":
                primary_boot = row
                primary_image_name = img_name

        if primary_boot is None:
            if boot_s_by_image:
                largest = max(image_summary.items(), key=lambda kv: kv[1]["manifest_size_bytes"])[0]
                primary_boot = boot_s_by_image[largest]
                primary_image_name = largest
            else:
                baseline_s = pol.base_boot_overhead_s + _transfer_s(
                    catalog_manifest_bytes, pol.image_pull_mbps, unpack_s_per_gb=pol.layer_unpack_s_per_gb
                )
                hot_s = pol.base_boot_overhead_s + _transfer_s(
                    tier_bytes[TIER_HOT], pol.image_pull_mbps, unpack_s_per_gb=pol.layer_unpack_s_per_gb
                )
                warm_s = (
                    hot_s
                    + (pol.warm_mount_overhead_s if tier_bytes[TIER_WARM] > 0 else 0.0)
                    + _transfer_s(tier_bytes[TIER_WARM], pol.warm_local_mbps)
                )
                exp_lazy = sum(a.size_bytes * a.call_share for a in tiers[TIER_LAZY])
                opt_s = warm_s + _transfer_s(int(exp_lazy), pol.lazy_pull_mbps)
                primary_boot = _boot_row(
                    baseline_s=baseline_s, hot_baked_s=hot_s, warm_prepull_s=warm_s, optimized_s=opt_s
                )
                primary_image_name = "catalog"

        # Per-tier marginal boot/attach seconds across catalog artifacts.
        boot_s_by_tier = {
            TIER_HOT: round(
                _transfer_s(tier_bytes[TIER_HOT], pol.image_pull_mbps, unpack_s_per_gb=pol.layer_unpack_s_per_gb), 3
            ),
            TIER_WARM: round(
                (pol.warm_mount_overhead_s if tier_bytes[TIER_WARM] > 0 else 0.0)
                + _transfer_s(tier_bytes[TIER_WARM], pol.warm_local_mbps),
                3,
            ),
            TIER_LAZY: round(_transfer_s(tier_bytes[TIER_LAZY], pol.lazy_pull_mbps), 3),
        }

        # Savings per `jobs_scale` (default 1,000) jobs.
        boots = pol.cold_boots_per_1000_jobs * (pol.jobs_scale / 1000.0)
        primary_summary = image_summary.get(primary_image_name) or {}
        base_img_bytes = int(primary_summary.get("manifest_size_bytes", catalog_manifest_bytes))
        slim_img_bytes = int(primary_summary.get("slim_base_bytes", tier_bytes[TIER_HOT]))
        img_reduction_bytes = max(0, base_img_bytes - slim_img_bytes)

        # Apples-to-apples primary image egress: baseline pulls full image; optimized pulls slim base + expected lazy
        # pulls from that same image's non-ML artifacts. ML-set and external weight_spec pulls are reported separately.
        baseline_egress_bytes = boots * base_img_bytes
        if primary_image_name in image_summary:
            primary_lazy_per_job = sum(
                a.size_bytes * a.call_share
                for a in tiers[TIER_LAZY]
                if primary_image_name in a.images and not a.ml_set and not a.already_external
            )
        else:
            primary_lazy_per_job = sum(a.size_bytes * a.call_share for a in tiers[TIER_LAZY] if not a.already_external)
        ml_lazy_per_1000 = pol.jobs_scale * sum(a.size_bytes * a.call_share for a in tiers[TIER_LAZY] if a.ml_set)
        spec_lazy_per_1000 = pol.jobs_scale * sum(
            a.size_bytes * a.call_share for a in tiers[TIER_LAZY] if a.kind == "weight_spec"
        )
        optimized_egress_bytes = boots * slim_img_bytes + pol.jobs_scale * primary_lazy_per_job
        egress_saved_bytes = max(0.0, baseline_egress_bytes - optimized_egress_bytes)
        egress_saved_usd = (egress_saved_bytes / _GB) * pol.registry_egress_usd_per_gb

        # Monthly registry storage delta (slim image vs full image) + catalog ML-set offloading.
        storage_saved_bytes = img_reduction_bytes + sum(a.size_bytes for a in tiers[TIER_LAZY] if a.ml_set)
        storage_saved_usd_per_month = (storage_saved_bytes / _GB) * pol.storage_usd_per_gb_month

        return {
            "schema": PLAN_SCHEMA,
            "primary_image": primary_image_name,
            "policy": {
                "hot_min_share": pol.hot_min_share,
                "warm_min_share": pol.warm_min_share,
                "hot_max_artifact_bytes": pol.hot_max_artifact_bytes,
                "warm_max_artifact_bytes": pol.warm_max_artifact_bytes,
                "image_pull_mbps": pol.image_pull_mbps,
                "warm_local_mbps": pol.warm_local_mbps,
                "lazy_pull_mbps": pol.lazy_pull_mbps,
                "base_boot_overhead_s": pol.base_boot_overhead_s,
                "layer_unpack_s_per_gb": pol.layer_unpack_s_per_gb,
                "cold_boots_per_1000_jobs": pol.cold_boots_per_1000_jobs,
                "jobs_scale": pol.jobs_scale,
                "registry_egress_usd_per_gb": pol.registry_egress_usd_per_gb,
                "storage_usd_per_gb_month": pol.storage_usd_per_gb_month,
            },
            # Exact boot_s handoff contract aligned with fleet_optimizer.plan_warm_pool().
            "baseline_boot_s": primary_boot["baseline_boot_s"],
            "optimized_boot_s": primary_boot["optimized_boot_s"],
            "boot_s": dict(primary_boot),
            "boot_s_by_tier": boot_s_by_tier,
            "boot_s_by_image": boot_s_by_image,
            "summary": {
                "total_artifacts": len(artifacts),
                "tier_counts": tier_counts,
                "tier_bytes": tier_bytes,
                "tier_mb": {tier: round(size / _MB, 2) for tier, size in tier_bytes.items()},
                "catalog_manifest_bytes": catalog_manifest_bytes,
                "catalog_manifest_mb": round(catalog_manifest_bytes / _MB, 2),
                "non_ml_weight_bytes": non_ml_weight_bytes,
                "non_ml_weight_mb": round(non_ml_weight_bytes / _MB, 2),
                "ml_set_bytes": ml_set_bytes,
                "ml_set_mb": round(ml_set_bytes / _MB, 2),
                "weight_spec_bytes": weight_spec_bytes,
                "weight_spec_mb": round(weight_spec_bytes / _MB, 2),
                "removed_manifest_bytes": removed_manifest_bytes,
                "removed_manifest_mb": round(removed_manifest_bytes / _MB, 2),
                "image_size_reduction_bytes": img_reduction_bytes,
                "image_size_reduction_mb": round(img_reduction_bytes / _MB, 2),
                "unmeasured_count": sum(1 for a in artifacts if a.size_source == "unknown"),
                "estimated_count": sum(1 for a in artifacts if a.size_source == "estimated"),
                "savings_per_1000_jobs": {
                    "jobs": pol.jobs_scale,
                    "cold_boots_assumed": round(boots, 1),
                    "baseline_egress_gb": round(baseline_egress_bytes / _GB, 2),
                    "optimized_egress_gb": round(optimized_egress_bytes / _GB, 2),
                    "egress_saved_gb": round(egress_saved_bytes / _GB, 2),
                    "egress_saved_usd": round(egress_saved_usd, 2),
                    "ml_set_lazy_egress_gb": round(ml_lazy_per_1000 / _GB, 2),
                    "weight_spec_lazy_egress_gb": round(spec_lazy_per_1000 / _GB, 2),
                    "cold_boot_time_saved_s_total": round(boots * primary_boot["cold_boot_reduction_s"], 1),
                    "storage_offload_gb": round(storage_saved_bytes / _GB, 2),
                    "storage_saved_usd_per_month": round(storage_saved_usd_per_month, 2),
                },
            },
            "images": image_summary,
            "tiers": {tier: [a.to_dict() for a in tiers[tier]] for tier in TIERS},
        }

    def render_json_manifest(self, op_frequencies: Mapping[str, float] | None = None) -> str:
        """Return deterministic formatted JSON for the computed cold-start layer plan."""
        return json.dumps(self.plan(op_frequencies), indent=2, sort_keys=True) + "\n"

    def render_prepull_script(
        self,
        op_frequencies: Mapping[str, float] | None = None,
        *,
        tiers: Sequence[str] = (TIER_WARM,),
        cache_root: str | None = None,
    ) -> str:
        """Emit a deterministic POSIX shell pre-pull manifest for the requested layer tiers.

        The script only prints/verifies pinned commands when invoked directly by an operator; this module performs
        zero network calls itself.
        """
        for tier in tiers:
            if tier not in TIERS:
                raise ValueError(f"unknown tier {tier!r}; expected one of {TIERS}")
        plan = self.plan(op_frequencies)
        root = cache_root or self.policy.prepull_cache_root
        lines = [
            "#!/usr/bin/env bash",
            "set -euo pipefail",
            f"CACHE_ROOT={shlex.quote(root)}",
            'mkdir -p "$CACHE_ROOT"',
            "",
            "# Deterministic pre-pull manifest generated by coldstart_optimizer.py",
            f"# Primary image: {plan['primary_image']}",
            f"# Baseline boot: {plan['boot_s']['baseline_boot_s']}s -> Optimized: {plan['boot_s']['optimized_boot_s']}s",
            "",
        ]
        selected: list[dict[str, Any]] = []
        for tier in tiers:
            selected.extend(plan["tiers"][tier])
        selected.sort(key=lambda item: (item["tier"], item["name"]))
        for item in selected:
            name = item["name"]
            tier = item["tier"]
            source = item.get("source") or ""
            sha256 = item.get("sha256")
            dest = f"{root}/{tier}/{name}"
            if not source.startswith(("https://", "http://")):
                lines.append(f"# skip {name} ({tier}): non-http source {shlex.quote(source)}")
                continue
            lines.append(f"# {tier}: {name} ({item['size_bytes']} bytes, reason={item['reason']})")
            lines.append(f"mkdir -p {shlex.quote(f'{root}/{tier}')}")
            lines.append(f"DEST={shlex.quote(dest)}")
            lines.append('if [ ! -f "$DEST" ]; then')
            lines.append(f'  curl -fsSL --retry 3 -o "$DEST.tmp" {shlex.quote(source)}')
            if sha256:
                lines.append(f'  printf "%s  %s\\n" {shlex.quote(sha256)} "$DEST.tmp" | sha256sum -c --strict --quiet -')
            lines.append('  mv -f "$DEST.tmp" "$DEST"')
            lines.append("fi")
            lines.append("")
        return "\n".join(lines).rstrip() + "\n"


def from_env(
    env: Mapping[str, str] | None = None,
    *,
    manifest_path: str | os.PathLike[str] | None = None,
    weights_dir: str | os.PathLike[str] | None = None,
) -> ColdStartPlanner | None:
    """Opt-in helper returning ``None`` unless ``RENDER_COLDSTART_OPTIMIZER_ENABLED`` is truthy and a manifest is given."""
    source = os.environ if env is None else env
    if str(source.get(COLDSTART_ENV_VAR, "")).strip().lower() not in _TRUTHY:
        return None
    if manifest_path is None:
        return None
    return ColdStartPlanner.from_paths(manifest_path, weights_dir=weights_dir)
