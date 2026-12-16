#!/usr/bin/env python3
"""Read one verify machine's serial text into the verify object ``live/build_gce_image.sh`` prints.

    python3 verify_report.py <cpu|gpu> <machine type> "<name>|<zone>|<creationTimestamp>" <serial text file>

    python3 verify_report.py --json MARKER <serial text file>   the last whole "MARKER {json}" record, or exit 1

An empty row means no zone had room. The object says the boot seconds (creation to the startup script's first line),
the boot-to-ready seconds (creation to the pool supervisor's health answer), what the machine said, the checks its kind
must pass and ``proved``: every check passed. A CPU machine must render on the CPU, carry no GPU part (``VERIFY_LEAN``)
and answer healthy; a GPU machine must render with OptiX, list its GPU, run the MPS daemon, offer OpenMM's CUDA
platform, load MuJoCo Warp's humanoid from the baked cache in under 5 s and answer healthy.

The serial port has more than one writer: the script's own tee, the startup-script runner's copy of each line and the
journal's console records ("<ISO time>+00:00 <host> kernel: ..."). A record can land inside one of the script's lines
(8 Dec 2026: "device=[BLEN" then "...+00:00 render-verify-cpu-... kernel: fbcon: Taking over console"), so records that
start mid-line are taken out before reading, and a complete VERIFY_DONE line is preferred over a cut one.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from typing import Any

#: A console record that begins inside another line: its time, then optionally the host and the message to the line end.
_MID_LINE_RECORD = re.compile(r"(?<=[^\n])\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d+\+00:00(?: \S+ [^\n]*\n)?")
#: A marker the bake reads; a record carrying one is an answer (the runner's copy of a script line), never noise.
_ANSWER = re.compile(r"\b(?:VERIFY|CANARY|GPU_WARM)_[A-Z_]+\b")
_DONE = re.compile(r"VERIFY_DONE kind=\w+ render_s=([0-9.]+) device=\[((?:(?!VERIFY_)[^\]\n])*)\]")


def clean(text: str) -> str:
    """The serial text with every console record that began inside another line taken out, except a record that carries
    an answer: that one starts its own line (9 Dec: the console's write of VERIFY_READY failed, and the runner's copy, the
    only one, followed the ``login:`` prompt on the same line)."""
    return _MID_LINE_RECORD.sub(lambda m: "\n" + m.group(0) if _ANSWER.search(m.group(0)) else "", text)


def last_json(text: str, marker: str) -> Any:
    """The last ``MARKER {json}`` record in serial text that reads whole, after ``clean``; None when none does. The
    runner's copy of a line follows the script's own, so a copy a console record cut is passed over, not read as the
    answer (the cache warm's GPU_WARM_REPORT and the canary's CANARY_RESULT read this way)."""
    for found in reversed(re.findall(re.escape(marker) + r" (\{.*\})", clean(text))):
        try:
            return json.loads(found)
        except ValueError:
            continue
    return None


def report(kind: str, machine: str, row: str, text: str) -> dict[str, Any]:
    if not row:
        return {"kind": kind, "machine": machine, "answered": False, "why": "no zone had room", "proved": False}
    _name, zone, created = row.split("|")
    made = datetime.fromisoformat(created).timestamp()
    text = clean(text)
    start = re.search(r"VERIFY_START ([0-9.]+)", text)
    ready = re.search(r"VERIFY_READY ([0-9.]+) (.*)", text)
    found = list(_DONE.finditer(text))
    done = next((m for m in found if m.group(2).startswith("BLENDER_DEVICE ")), found[0] if found else None)
    fail = re.search(r"VERIFY_FAIL .*", text)
    info = re.search(r"VERIFY_INFO (.*)", text)
    entry: dict[str, Any] = {"kind": kind, "machine": machine, "zone": zone, "answered": bool(done),
                             "info": info.group(1) if info else None}
    if start:
        entry["create_to_first_line_s"] = round(float(start.group(1)) - made, 1)
    health: dict[str, Any] = {}
    if ready:
        entry["create_to_ready_s"] = round(float(ready.group(1)) - made, 1)
        try:
            health = json.loads(ready.group(2))
        except ValueError:
            health = {"ok": False, "said": ready.group(2)[:300]}
        entry["health"] = health
    checks = {"supervisor_healthy": bool(health.get("ok"))}
    if done:
        entry["render_s"], entry["device"] = float(done.group(1)), done.group(2)
        wanted = "BLENDER_DEVICE OPTIX" if kind == "gpu" else "BLENDER_DEVICE CPU"
        checks["device_as_expected"] = done.group(2).startswith(wanted)
    elif fail:
        entry["why"] = fail.group(0)[:300]
    else:
        entry["why"] = "the script's last line never reached the serial port"
    if kind == "gpu":
        gpu = re.search(r"VERIFY_GPU (.*)", text)
        warm = re.search(r"VERIFY_WARM_MJWARP_S ([0-9.]+)", text)
        first = re.search(r"VERIFY_FIRST_MJWARP_S ([0-9.]+)", text)
        entry["gpu"] = gpu.group(1) if gpu else None
        # The gate is the second load in the same process (a warm call); the first load on a just-booted disk is a fact.
        entry["first_load_s"] = float(first.group(1)) if first else None
        entry["warm_mjwarp_s"] = float(warm.group(1)) if warm else None
        checks["gpu_listed"] = bool(gpu)
        checks["mps_active"] = "VERIFY_MPS active" in text
        checks["openmm_cuda"] = bool(re.search(r"VERIFY_OPENMM .*CUDA", text))
        checks["mjwarp_warm_under_5s"] = entry["warm_mjwarp_s"] is not None and entry["warm_mjwarp_s"] < 5
    else:
        checks["lean"] = "VERIFY_LEAN" in text
    entry["checks"] = checks
    entry["proved"] = bool(done) and all(checks.values())
    return entry


def main(argv: list[str]) -> int:
    if argv[:1] == ["--json"] and len(argv) == 3:
        # verify_report.py --json MARKER SERIAL: the last whole MARKER record as JSON, or exit 1 with nothing.
        found = last_json(open(argv[2], errors="replace").read(), argv[1])
        if found is None:
            return 1
        print(json.dumps(found))
        return 0
    kind, machine, row, serial = argv
    text = open(serial, errors="replace").read() if row else ""
    print(json.dumps(report(kind, machine, row, text)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
