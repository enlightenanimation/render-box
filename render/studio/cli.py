"""The kit's one command line: ``studio_main.py <command> <spec.json>`` in a sandbox.

A command is the module of the same name with ``-`` read as ``_`` (``audio-sheet`` runs ``audio_sheet.main``), so a
new module is a new command without editing a table. Each module's ``main(argv) -> int`` reads one spec JSON and
writes under ``out/``. Driver-side modules are never commands: they are not in a sandbox, and refusing them here as
well keeps the keyring out of reach wherever this runs.
"""
from __future__ import annotations

import importlib
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from .canon import DRIVER_SIDE

#: Modules that are part of the command line itself, not commands.
NOT_COMMANDS = frozenset({"__init__", "canon", "cli"})
USAGE = "usage: studio_main.py <command> <spec.json>"


def commands() -> list[str]:
    """The commands this kit offers: every module beside this one that defines a ``main`` and is neither driver side
    nor the CLI's own. A helper module without one is a library, not a command."""
    return sorted(p.stem.replace("_", "-") for p in Path(__file__).parent.glob("*.py")
                  if p.stem not in DRIVER_SIDE | NOT_COMMANDS and "\ndef main(" in p.read_text())


def main(argv: Sequence[str]) -> int:
    """Run one command and return its exit code: 0 done, 1 its own failure, 2 a command that cannot be run."""
    if not argv or argv[0] in ("-h", "--help"):
        print(f"{USAGE}\ncommands: {', '.join(commands()) or 'none'}", file=sys.stdout if argv else sys.stderr)
        return 0 if argv else 2
    command, rest = argv[0], list(argv[1:])
    name = command.replace("-", "_")
    if not re.fullmatch(r"[a-z_]+", name) or name in NOT_COMMANDS:
        print(f"studio: {command!r} is not a command\n{USAGE}", file=sys.stderr)
        return 2
    if name in DRIVER_SIDE:
        print(f"studio: {command} runs only in the orchestrator, never in a sandbox", file=sys.stderr)
        return 2
    try:
        module = importlib.import_module("." + name, __package__)
    except ModuleNotFoundError as missing:
        if missing.name != f"{__package__}.{name}":
            raise
        print(f"studio: no command {command} in this kit (commands: {', '.join(commands()) or 'none'})",
              file=sys.stderr)
        return 2
    if not callable(getattr(module, "main", None)):
        print(f"studio: {command} has no main", file=sys.stderr)
        return 2
    return int(module.main(rest) or 0)
