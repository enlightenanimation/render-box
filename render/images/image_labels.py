"""The labels a Google render image carries: what its own bake proved, read from the bake's reports.

    python3 image_labels.py KIND TOOL_OPS.json CACHES.json [ARCHES]     prints ",key=value,..." (empty when none)

An op whose models, assets or runners only some images hold names its label on its row (``ops.OpSpec.image_label``);
the gateway judges each op on the image of its first machine and lists it unavailable on an image without that label
(``tiers/gce.py``, ``image_gate``). A KIND image (``cpu`` or ``gpu``) answers for the ops that run on its machines
(``"cpu"`` in the row's ``machines``, or a GPU type of ``ops.MACHINE_TYPES``), and a label is written only when every
one of those ops that names it passed a case in this bake:

- ``TOOL_OPS.json``'s ``tool_ops`` (``live/build_gce_image.sh`` joins them): the CPU recipe's tool smoke
  (``render_cpu.sh``, IMAGE.json's ``versions.tool_ops``) and the ML set's own check (``render_ml.sh``, ML.json): a row
  that exited 0 with every output, neither skipped nor a first run that failed;
- ``CACHES.json``, the GPU cache warm (``gpu_warm.py``): a case of ``gpu_warm.PROVES`` that passed on the architecture
  of every GPU type the op's row names that this bake warmed (``ARCHES``, commas: ``sm_89`` for an L4-only bake; all of
  them when not given). The gateway offers a GPU type only on an image labelled ``gpu-<type>=proved``, so an op proved
  on an L4 never runs on an unproved G4.

So a file's presence never labels an image: an op with no passing case stays unavailable on Google.
"""
from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def _passed(row: Any) -> bool:
    return (isinstance(row, Mapping) and row.get("exit") == 0 and not row.get("missing") and not row.get("skipped")
            and not row.get("first_run_failed") and not row.get("error"))


def _arches(spec: Any, ops: Any) -> set[str]:
    return {ops.MACHINE_TYPES[m].arch for m in spec.machines if m in ops.MACHINE_TYPES and ops.MACHINE_TYPES[m].arch}


def proven_ops(tool_ops: Sequence[Any], caches: Mapping[str, Any], ops: Any, proves: Mapping[str, str],
               warmed: set[str] | None = None) -> set[str]:
    """The ops a passing case of these reports ran (a GPU case on every warmed architecture its row names)."""
    proven = {row["op"] for row in tool_ops if _passed(row)}
    arches = caches.get("arches") if isinstance(caches.get("arches"), Mapping) else {}
    for case, op in proves.items():
        wanted = _arches(ops.OPS[op], ops) if op in ops.OPS else set()
        if warmed is not None:
            wanted &= warmed
        if wanted and all(((arches.get(arch) or {}).get("cases") or {}).get(case, {}).get("ok") is True
                          for arch in wanted):
            proven.add(op)
    return proven


def labels(kind: str, proven: set[str], ops: Any) -> list[str]:
    """``key=value`` for each label that every op a KIND image answers for and that names it is in ``proven``."""
    by_label: dict[tuple[str, str], list[str]] = {}
    for name, spec in ops.OPS.items():
        if spec.image_label and ("cpu" in spec.machines if kind == "cpu" else bool(_arches(spec, ops))):
            by_label.setdefault(tuple(spec.image_label), []).append(name)
    if kind == "gpu":
        # A GPU method on a CPU-compatible row cannot gate the whole row.
        by_label[("character-vc", "v2")] = ["audio.voice_convert.chatterbox"]
    return sorted(f"{key}={value}" for (key, value), names in by_label.items() if set(names) <= proven)


def main(argv: Sequence[str]) -> int:
    if len(argv) not in (3, 4) or argv[0] not in ("cpu", "gpu"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    sys.path.insert(0, str(HERE))
    import bake  # noqa: PLC0415 - the engine's own table, loaded from this tree
    import gpu_warm  # noqa: PLC0415
    ops = bake.engine("ops")
    kind, tool_ops, caches = argv[0], json.loads(Path(argv[1]).read_text()), json.loads(Path(argv[2]).read_text() or "{}")
    warmed = {a for a in argv[3].split(",") if a} if len(argv) == 4 else None
    proven = proven_ops(tool_ops.get("tool_ops") or [], caches, ops, gpu_warm.PROVES, warmed)
    print("".join("," + label for label in labels(kind, proven, ops)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
