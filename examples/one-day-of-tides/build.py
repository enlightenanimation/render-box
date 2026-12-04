#!/usr/bin/env python3
"""Build One Day of Tides: a rowing boat on a mud bank, one real day of San Francisco water levels, and a passing ship's
wake that floats it, picture and sound together.

Runs against any engine that is already serving, with a tenant key (the same flags as the other examples):

    python3 examples/one-day-of-tides/build.py --tenants-file <data>/tenants.json --out out
    python3 examples/one-day-of-tides/build.py --plan-only --out out      # the timeline, the edit and the pins; no engine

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
    sys.exit(main(HERE, "One Day of Tides"))
