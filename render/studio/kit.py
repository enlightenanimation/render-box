"""The studio kit as ``sandbox.run`` inputs, and its code digest. Driver side only.

Every module in this folder that is not driver side travels as ``studio/<file>``, and ``sandbox_entry.py`` travels as
``studio_main.py`` beside it, so ``sandbox.run {runtime: python, entry: studio_main.py, argv: [<command>, <spec>]}``
can import ``studio.cli``. The list is read from the folder, so a new module joins the kit without editing a list.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .canon import DRIVER_SIDE as _DRIVER_SIDE
from .canon import ENTRY_NAME, code_digest as _code_digest, sha256_file

#: The modules that stay in the orchestrator: they hold or reach the signing keyring.
DRIVER_SIDE = _DRIVER_SIDE
HERE = Path(__file__).parent


def _input(name: str, path: Path) -> dict[str, Any]:
    """One kit file as a sandbox.run input: its sent name, local path, sha256 and size."""
    return {"name": name, "path": str(path), "sha256": sha256_file(path), "bytes": path.stat().st_size}


def kit_inputs(root: Path = HERE) -> list[dict[str, Any]]:
    """``{name, path, sha256, bytes}`` for each kit file, sorted by name: every sandbox-side ``*.py`` as
    ``studio/<file>`` plus the entry as ``studio_main.py``. Upload them once per kit version."""
    found = [_input(f"studio/{p.name}", p) for p in sorted(root.glob("*.py")) if p.stem not in DRIVER_SIDE]
    found.append(_input(ENTRY_NAME, root / "sandbox_entry.py"))
    return sorted(found, key=lambda f: f["name"])


def code_digest(root: Path = HERE) -> str:
    """The kit's digest: sorted ``(name, sha256)`` pairs. A report's ``code_digest`` made by these files equals it."""
    return _code_digest((f["name"], f["sha256"]) for f in kit_inputs(root))
