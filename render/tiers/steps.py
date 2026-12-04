"""The local tier's step runner: the steps of one call or session in turn, the way a shell's ``&&`` chain runs them,
on every OS (no ``/bin/sh``, ``mv`` or ``rm``).

``python steps.py --exit <file> --steps <JSON list of argv lists> [--cleanup <folder>]`` runs each step while the steps
before it exited 0, writes the last step's exit code to ``<file>`` atomically (``<file>.part`` then ``os.replace``), so a
reader sees no code or the whole code, then removes ``<folder>`` when one is named. A step ended by a signal counts as
``128 + signal``, as a shell reports it. The tier starts this file by its path with the engine's own Python and reads
the exit file (``tiers/local.py``). Standard library only, and imports nothing of the engine.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys


def run(steps: list[list[str]], exit_path: str, cleanup: str | None) -> int:
    code = 0
    for step in steps:
        code = subprocess.call(step)
        code = 128 - code if code < 0 else code
        if code != 0:
            break
    part = exit_path + ".part"
    with open(part, "w") as out:
        out.write(f"{code}\n")
    os.replace(part, exit_path)
    if cleanup:
        shutil.rmtree(cleanup, ignore_errors=True)
    return code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="steps.py", description=__doc__.split("\n")[0])
    parser.add_argument("--exit", required=True, help="where the last step's exit code is written")
    parser.add_argument("--steps", required=True, help="a JSON list of argv lists")
    parser.add_argument("--cleanup", default=None, help="a folder removed after the exit code is written")
    args = parser.parse_args(argv)
    steps = json.loads(args.steps)
    if not isinstance(steps, list) or not all(isinstance(s, list) and s and all(isinstance(a, str) for a in s)
                                              for s in steps):
        parser.error("--steps is a JSON list of non-empty lists of strings")
    return run(steps, args.exit, args.cleanup)


if __name__ == "__main__":
    sys.exit(main())
