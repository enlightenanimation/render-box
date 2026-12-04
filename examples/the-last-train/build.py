#!/usr/bin/env python3
"""Build The Last Train: a rat on a wet night platform, the last train braking in on the rain, and whether a door
stops in front of it, picture and sound together.

Runs against any engine that is already serving, with a tenant key (the same flags as the other examples):

    python3 examples/the-last-train/build.py --tenants-file <data>/tenants.json --out out
    python3 examples/the-last-train/build.py --plan-only --out out      # the timeline, the edit and the pins; no engine

The film is built twice, as it is and after its one edit (expected.json). The stages, their keys and what is proved
are in examples/common/scanfilm.py; README.md walks through the film. Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from common.scanfilm import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(HERE, "The Last Train"))
