"""``fmu.run``: simulates a Functional Mock-up Unit (FMI 2 or 3, co-simulation or model exchange) with FMPy, the open
runner (BSD-2-Clause), so a plant model exported from Modelica, Simulink or another tool can sit beside a MuJoCo run or
a digital twin's log. Inputs come from a CSV whose first column is time and whose other columns name the FMU's inputs;
start values set parameters. out/rows.csv holds every recorded output at every output step; out/fmu.json holds the
model's description (FMI version, kinds, variables with causality and units), the run's settings and each output's
final, minimum and maximum. An FMU without a binary for this machine's platform refuses by name."""
from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
STEPS_MAX = 2_000_000


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The FMU gave no result worth using."""


def _fmpy():
    try:
        import fmpy  # noqa: PLC0415 - in the image's graphics Python only
        from fmpy import read_model_description, simulate_fmu  # noqa: PLC0415
        from fmpy.util import fmu_info  # noqa: F401, PLC0415
    except ImportError as error:
        raise Absent(f"FMPy is not in this Python: {error}") from None
    return fmpy, read_model_description, simulate_fmu


def simulate(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    unknown = set(params) - {"fmu", "inputs", "start_time", "stop_time", "step", "start_values", "outputs"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    start, stop = float(params.get("start_time", 0.0)), float(params["stop_time"])
    if not stop > start:
        raise Refusal(f"stop_time is after start_time and the run has at most {STEPS_MAX} output steps")
    fmpy, read_model_description, simulate_fmu = _fmpy()
    path = str(params["fmu"])
    try:
        description = read_model_description(path)
    except Exception as error:  # noqa: BLE001 - FMPy raises many kinds for a bad archive
        raise Refusal(f"{path} is not an FMU FMPy can read: {error}") from None
    step = float(params["step"]) if "step" in params else _default_step(description, stop - start)
    if step <= 0 or (stop - start) / step > STEPS_MAX:
        raise Refusal(f"stop_time is after start_time and the run has at most {STEPS_MAX} output steps")
    platform = fmpy.platform
    platforms = fmpy.supported_platforms(path)
    if platform not in platforms and "c-code" not in platforms:
        raise Refusal(f"the FMU has binaries for {', '.join(platforms) or 'no platform'}, not {platform}")
    if platform not in platforms:
        # A source FMU (export.fmu writes one): the image's gcc compiles the C files its model description lists into
        # a copy beside the call, and that copy runs; the input is left as it came. (FMPy 0.3.32 has no
        # util.compile_platform_binary, and its own builder needs the cmake wheel the image leaves out.)
        compiled = os.path.abspath("compiled.fmu")
        try:
            _compile_source_fmu(path, description, platform, compiled)
        except Exception as error:  # noqa: BLE001 - the compiler's own failures
            raise Failure(f"the FMU's C sources did not compile for {platform}: {str(error)[:300]}") from None
        path = compiled
    names = {v.name: v for v in description.modelVariables}
    starts = dict(params.get("start_values") or {})
    bad = [n for n in starts if n not in names]
    if bad:
        raise Refusal(f"start_values names {', '.join(bad)}, which the FMU does not hold")
    outputs = list(params.get("outputs") or [v.name for v in description.modelVariables if v.causality == "output"])
    bad = [n for n in outputs if n not in names]
    if bad or not outputs:
        raise Refusal(f"outputs names {', '.join(bad) or 'nothing'}; the FMU's variables are listed in its description")
    signals = None
    if params.get("inputs"):
        import numpy as np  # noqa: PLC0415
        with open(str(params["inputs"]), newline="") as handle:
            rows = list(csv.reader(handle))
        header, body = rows[0], rows[1:]
        bad = [n for n in header[1:] if n not in names or names[n].causality != "input"]
        if bad:
            raise Refusal(f"the inputs CSV names {', '.join(bad)}, which are not inputs of the FMU")
        signals = np.array([tuple(float(x) for x in r) for r in body],
                           dtype=[("time", float)] + [(n, float) for n in header[1:]])
    try:
        result = simulate_fmu(path, start_time=start, stop_time=stop, output_interval=step, start_values=starts,
                              input=signals, output=outputs)
    except Exception as error:  # noqa: BLE001 - the model's own solver failures
        raise Failure(f"the FMU stopped: {error}") from None
    OUT.mkdir(parents=True, exist_ok=True)
    columns = list(result.dtype.names)
    with open(OUT / "rows.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(result.tolist())
    summary = {n: {"final": float(result[n][-1]), "min": float(result[n].min()), "max": float(result[n].max())}
               for n in columns if n != "time"}
    report = {"op": "fmu.run", "fmi_version": description.fmiVersion, "model": description.modelName,
              "kinds": [k for k in ("coSimulation", "modelExchange") if getattr(description, k, None)],
              "platform": platform, "variables": [{"name": v.name, "causality": v.causality, "unit": v.unit}
                                                  for v in description.modelVariables][:500],
              "settings": {"start_time": start, "stop_time": stop, "step": step, "start_values": starts},
              "rows": len(result), "outputs": summary}
    (OUT / "fmu.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"rows": len(result), "outputs": len(summary), "fmi_version": description.fmiVersion}


def _default_step(description: Any, span: float) -> float:
    """The FMU's own step size (its DefaultExperiment), times the least whole number that keeps the run to 500 output
    rows: a fixed-step FMU discards a communication step that is not a whole number of its own (14 Dec 2026, farm:
    export.fmu's plant refused 1/500 of a one-second run). Without one, 1/500 of the run."""
    own = getattr(getattr(description, "defaultExperiment", None), "stepSize", None)
    try:
        own = float(own) if own is not None else 0.0
    except (TypeError, ValueError):
        own = 0.0
    if not own > 0:
        return span / 500
    return own * max(1, math.ceil(span / (500 * own) - 1e-9))


def _compile_source_fmu(path: str, description, platform: str, out: str) -> None:
    """Compile a source FMU's listed C files into binaries/<platform>/<modelIdentifier>.so in a copy at out."""
    import shutil  # noqa: PLC0415
    import subprocess  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    import zipfile  # noqa: PLC0415
    kind = description.coSimulation or description.modelExchange
    if kind is None:
        raise ValueError("the model description names neither co-simulation nor model exchange")
    work = tempfile.mkdtemp(prefix="fmu-src-", dir=os.path.dirname(out) or ".")
    try:
        with zipfile.ZipFile(path) as archive:
            archive.extractall(work)
        # FMPy 0.3.32's CoSimulation holds no sourceFiles (FMI 2 lists them there, FMI 3 in buildDescription.xml):
        # take the listed files where FMPy kept them, else every C file in sources/.
        listed = getattr(kind, "sourceFiles", None) or []
        sources = [os.path.join(work, "sources", f) for f in listed]
        if not sources:
            sources = sorted(os.path.join(work, "sources", f) for f in os.listdir(os.path.join(work, "sources"))
                             if f.endswith(".c"))
        binary_dir = os.path.join(work, "binaries", platform)
        os.makedirs(binary_dir, exist_ok=True)
        library = os.path.join(binary_dir, kind.modelIdentifier + ".so")
        run = subprocess.run(["gcc", "-shared", "-fPIC", "-O2", "-I", os.path.join(work, "sources"), "-o", library,
                              *sources, "-lm"], capture_output=True, text=True, timeout=300, check=False)
        if run.returncode != 0:
            raise RuntimeError((run.stderr or run.stdout).strip()[-300:] or f"gcc exited {run.returncode}")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
            for root, _dirs, files in os.walk(work):
                for name in files:
                    full = os.path.join(root, name)
                    archive.write(full, os.path.relpath(full, work))
    finally:
        shutil.rmtree(work, ignore_errors=True)
