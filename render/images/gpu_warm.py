#!/usr/bin/env python3
"""Fill the GPU image's kernel caches on a GPU, once, at bake time (``live/build_gce_image.sh --kind gpu``).

Warp, JAX and Triton compile their kernels for the GPU they run on the first time a program uses them: MuJoCo Warp's
humanoid took 13-16 s cold and 0.13-0.21 s from a warm Warp cache, JAX/MJX 6.5-7.8 s cold and 1.2-1.4 s from its
persistent cache (G4 measurement, 8 Dec 2026). A pooled machine must not pay that per session, so the bake boots the
GPU image's candidate disk on each GPU type the image serves, a G4 (sm_120) and then an L4 (sm_89), runs this as root
on each, and images the disk afterwards. Every one of these caches keys its entries by the GPU's architecture (Warp's
per-arch binaries, JAX's device kind, Triton's target, the driver's JIT cache), so the two runs add to one cache and
neither overwrites the other. The image carries no TensorRT engine (Audio2Face runs on ONNX Runtime's CUDA provider).

    python3 gpu_warm.py [--env /etc/render/gpu.env] [--report /opt/render/CACHES.json]

Each case runs twice in fresh processes, cold (compiling into the caches ``render_gpu.sh`` named in ``gpu.env``) and
warm (loading them); a case whose cold run added cache files and whose warm run is not faster, or that fails, fails
the bake (exit 1); a cached case whose cold run added none was already warm from an earlier case and passes, named. The
report, ``{"arches": {"sm_120": {...}, "sm_89": {...}}, "ok"}``, keeps per architecture both times per case, the GPU's
name and compute capability and each cache's size; a later run adds its architecture to the report it finds. The caches are left
root-owned and read-only: the pool supervisor gives each tenant its own copy (``worker/pool_supervisor.py``).

Cases (scripts given to the interpreters ``gpu.env`` names, ``CASES``):
- ``mjwarp_humanoid``: MuJoCo Warp's humanoid, 1,024 worlds, nconmax 96 and njmax 384 (the sizes the measurement found
  no overflow with), one step;
- ``mjwarp_two_link``: the two-link pendulum, 4,096 worlds, one step;
- ``mjx_humanoid``: MJX (JAX) on MuJoCo's own humanoid, 64 environments, a jitted vmapped step;
- ``triton_add``: one Triton kernel on the ML interpreter, which also builds Triton's CUDA helper against Python.h;
- ``openmm_cuda``: an OpenMM CUDA context on a 1,000-particle system and ten steps (NVRTC through its launcher);
- ``a2f_cuda``: the image's own ``face.from_audio`` (``worker/ml_media.py``) on a 1.5 s line, which passes only when it
  reports ``"device": "cuda"``. ONNX Runtime 1.32's CUDA provider loads the CUDA and cuDNN libraries PyTorch's lock pins;
  ``render_ml.sh`` can only list the provider on a builder with no GPU, and the op falls back to the CPU in silence, so
  this is the one check that it really loads on each architecture;
- ``physics_batch``: the image's own ``physics.batch`` (``worker/physics.py batch``) on the humanoid, 1,024 rows x 100
  steps, which must report the ``mujoco_warp`` engine. ``gpu.env``'s ``WARP_CACHE_PATH`` is set here, so the runner
  compiles into the baked cache itself: the op's own kernels (its determinism and sizes, not only the plain step's) are
  what a call then finds warm on each architecture;
- ``hair_batch``: the image's own ``hair.batch`` (``worker/hair.py batch``), 500 strands of 9 particles for 50 steps,
  which must report the ``warp`` engine;
- ``text_match``: the image's own ``measure.text_match`` (``worker/tool_run.py``) on one test-pattern frame, PE-Core in
  the ML interpreter, which must write its metrics;
- ``particles_batch``: the image's own ``particles.batch`` (``worker/particles.py batch``), Newton's implicit MPM, 2
  rows of a 10^3 block for 20 steps, which must report Newton's solver;
- ``chem_mace``: the image's own ``chem.batch`` engine ``mace`` (``worker/chem.py batch``, MACE-MPA-0 medium in the
  MACE interpreter) on 2 rows of 32 copper atoms for 20 steps with cuEquivariance on (the default), so the case runs
  chem.py's own non-fused conversion: on the 9 Dec 2026 L4 warm TorchSim's fused one failed for want of
  OpenEquivariance. It must report ``mace`` on this GPU. It then sizes the op on this GPU without judging it: 8 rows of
  1,008 copper atoms for 50 steps, its seconds and the GPU memory in use at its peak (``nvidia-smi``, less what was in
  use before), or the overflow, said in the report, so ``chem.batch``'s row (``vram_gib``, its machines) rests on a
  reading of each type, with the versions the report names.

A case's last ``OK`` line after the word is kept in the report as ``said``.

``PROVES`` names the op each case runs as a call does: those cases are the bake's proof of the GPU ops' image labels.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

MODELS = "/opt/render/gpu/models"
ML_PYTHON = "/opt/tools/mlg/bin/python"
GPUSIM_PYTHON = "/opt/tools/gpusim/bin/python-gpu"
MACE_PYTHON = "/opt/tools/mace/bin/python-gpu"

_MJWARP = """
import sys, mujoco, warp as wp, mujoco_warp as mjw
path, nworld, nconmax, njmax = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
wp.init()
mjm = mujoco.MjModel.from_xml_path(path)
m = mjw.put_model(mjm)
d = mjw.put_data(mjm, mujoco.MjData(mjm), nworld=nworld, nconmax=nconmax, njmax=njmax)
mjw.step(m, d)
wp.synchronize()
print("OK", wp.config.kernel_cache_dir)
"""
_MJX = """
import os, jax, mujoco
from mujoco import mjx
jax.config.update("jax_compilation_cache_dir", os.environ["JAX_COMPILATION_CACHE_DIR"])
jax.config.update("jax_persistent_cache_min_compile_time_secs", 0.0)
jax.config.update("jax_persistent_cache_min_entry_size_bytes", 0)
assert jax.devices()[0].platform == "gpu", jax.devices()
m = mujoco.MjModel.from_xml_path(os.path.join(os.path.dirname(mjx.__file__), "test_data", "humanoid", "humanoid.xml"))
mx = mjx.put_model(m, impl="jax")
d = jax.vmap(lambda _: mjx.make_data(mx, impl="jax"))(jax.numpy.arange(64))
step = jax.jit(jax.vmap(lambda dd: mjx.step(mx, dd)))
jax.block_until_ready(step(d))
print("OK")
"""
_TRITON = """
import torch, triton, triton.language as tl
@triton.jit
def add(x, y, out, n, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    keep = i < n
    tl.store(out + i, tl.load(x + i, mask=keep) + tl.load(y + i, mask=keep), mask=keep)
x = torch.ones(4096, device="cuda"); y = torch.ones(4096, device="cuda"); out = torch.empty_like(x)
add[(4,)](x, y, out, 4096, BLOCK=1024)
torch.cuda.synchronize()
assert float(out.sum()) == 8192.0
print("OK")
"""
_OPENMM = """
import openmm, openmm.unit as u
system = openmm.System()
force = openmm.NonbondedForce()
for i in range(1000):
    system.addParticle(39.9)
    force.addParticle(0.0, 0.34, 0.996)
system.addForce(force)
positions = [openmm.Vec3((i % 10) * 0.5, (i // 10 % 10) * 0.5, (i // 100) * 0.5) for i in range(1000)]
ctx = openmm.Context(system, openmm.VerletIntegrator(0.001 * u.picoseconds), openmm.Platform.getPlatformByName("CUDA"))
ctx.setPositions(positions)
ctx.getIntegrator().step(10)
print("OK", ctx.getPlatform().getName())
"""

_A2F = """
import json, math, os, struct, subprocess, sys, tempfile, wave
work = tempfile.mkdtemp()
os.makedirs(os.path.join(work, "out"))
with wave.open(os.path.join(work, "line.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
    w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * 180 * i / 48000))) for i in range(72000)))
spec = {"params": {"audio": "line.wav", "identity": "Claire", "fps": 30},
        "tools": {"ffmpeg": "/usr/bin/ffmpeg", "ffprobe": "/usr/bin/ffprobe", "models": "/opt/tools/models"},
        "codec": "h264", "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/ml_media.py", "from_audio", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, done.stderr[-600:]
said = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{") and '"device"' in line]
assert said and said[-1]["device"] == "cuda", f"face.from_audio ran on {said[-1]['device'] if said else 'nothing'}"
assert os.path.getsize(os.path.join(work, "out", "face.json")) > 0
print("OK", said[-1])
"""

_PHYSICS = """
import json, os, shutil, subprocess, sys, tempfile
work = tempfile.mkdtemp()
shutil.copy(sys.argv[1], os.path.join(work, "humanoid.xml"))
spec = {"params": {"model": "humanoid.xml", "steps": 100, "count": 1024}, "inputs": ["humanoid.xml"], "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/physics.py", "batch", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, done.stderr[-600:]
report = json.load(open(os.path.join(work, "out", "report.json")))
assert report.get("engine") == "mujoco_warp", report.get("engine")
print("OK", report.get("state_hash"))
"""

_HAIR = """
import json, os, subprocess, sys, tempfile
work = tempfile.mkdtemp()
spec = {"params": {"steps": 50, "count": 1, "strands": 500, "segments": 8}, "inputs": [], "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/hair.py", "batch", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, done.stderr[-600:]
report = json.load(open(os.path.join(work, "out", "report.json")))
assert report.get("engine") == "warp", report.get("engine")
print("OK", report.get("state_hash"))
"""

_TEXT_MATCH = """
import json, os, subprocess, sys, tempfile
work = tempfile.mkdtemp()
os.makedirs(os.path.join(work, "out"))
subprocess.run(["/usr/bin/ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=384x384", "-frames:v", "1",
                os.path.join(work, "still.png")], check=True)
spec = {"params": {"candidate": ["still.png"], "prompt": ["a test pattern of coloured bars"], "max_frames": 1},
        "inputs": ["still.png"], "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/tool_run.py", "measure_text_match", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, (done.stderr or done.stdout)[-600:]
metrics = json.load(open(os.path.join(work, "out", "metrics.json")))
print("OK", metrics.get("verdict"))
"""

_PARTICLES = """
import json, os, subprocess, sys, tempfile
work = tempfile.mkdtemp()
spec = {"params": {"engine": "mpm", "steps": 20, "count": 2, "block": [10, 10, 10]}, "inputs": [], "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/particles.py", "batch", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, done.stderr[-600:]
report = json.load(open(os.path.join(work, "out", "report.json")))
assert report.get("engine") == "newton.SolverImplicitMPM", report.get("engine")
print("OK", report.get("state_hash"))
"""

_CHEM_MACE = """
import json, os, subprocess, sys, tempfile, threading, time
from ase.build import bulk

def used_mib():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True).stdout.split()
    return int(out[0]) if out and out[0].isdigit() else 0

def call(work, atoms, rows, steps):
    bulk("Cu", "fcc", a=3.61, cubic=True).repeat(atoms).write(os.path.join(work, "cu.extxyz"))
    spec = {"params": {"engine": "mace", "structure": "cu.extxyz", "count": rows, "steps": steps, "seed": 7},
            "inputs": ["cu.extxyz"], "room": 8}
    return subprocess.run([sys.executable, "-I", "/opt/render/render/worker/chem.py", "batch", json.dumps(spec)],
                          cwd=work, capture_output=True, text=True, timeout=900)

work = tempfile.mkdtemp()
done = call(work, (2, 2, 2), 2, 20)
assert done.returncode == 0, done.stderr[-600:]
report = json.load(open(os.path.join(work, "out", "report.json")))
assert report.get("engine") == "mace" and (report.get("device") or {}).get("arch", "").startswith("sm_"), report.get("device")

# Sizing, not judged: the row's vram_gib and machines rest on this reading of each GPU type.
work, base, peak, running = tempfile.mkdtemp(), used_mib(), [0], [True]
def watch():
    while running[0]:
        peak[0] = max(peak[0], used_mib())
        time.sleep(0.2)
watcher = threading.Thread(target=watch, daemon=True)
watcher.start()
began = time.monotonic()
big = call(work, (6, 6, 7), 8, 50)
running[0] = False
watcher.join()
size = {"rows": 8, "atoms": 1008, "steps": 50, "s": round(time.monotonic() - began, 1),
        "peak_mib": max(0, peak[0] - base), "exit": big.returncode,
        "overflow": "PHYSICS_OVERFLOW" in (big.stderr + big.stdout),
        # Why it exited, when it did (10 Dec 2026: an L4 run exited 1 at 22,514 MiB and kept no line to say why).
        **({"stderr_tail": big.stderr[-400:]} if big.returncode else {})}
print("OK", json.dumps({"device": report.get("device"), "versions": report.get("versions"), "sizing": size}))
"""

#: name -> (interpreter env name or path, script, argv)
CASES: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "mjwarp_humanoid": ("RENDER_GPUSIM_PYTHON", _MJWARP, (f"{MODELS}/humanoid.xml", "1024", "96", "384")),
    "mjwarp_two_link": ("RENDER_GPUSIM_PYTHON", _MJWARP, (f"{MODELS}/two_link.xml", "4096", "8", "8")),
    "mjx_humanoid": ("RENDER_GPUSIM_PYTHON", _MJX, ()),
    "triton_add": (ML_PYTHON, _TRITON, ()),
    "openmm_cuda": ("RENDER_OPENMM_PYTHON", _OPENMM, ()),
    "a2f_cuda": (ML_PYTHON, _A2F, ()),
    # The interpreter physics.batch's record names (protocol.ML_TOOLS["python.gpusim"], the python-gpu launcher with
    # gpusim's CUDA libraries on the library path): the warm runs the op exactly as a call does.
    "physics_batch": (GPUSIM_PYTHON, _PHYSICS, (f"{MODELS}/humanoid.xml",)),
    # The image's own hair.batch (Warp, 500 strands x 9 particles, 50 steps) and measure.text_match (PE-Core on one
    # frame in the ML interpreter, on the GPU): the only bake runs of either op, so their image labels rest on them.
    "hair_batch": (GPUSIM_PYTHON, _HAIR, ()),
    "text_match": ("/opt/tools/ml/bin/python", _TEXT_MATCH, ()),
    # Newton's MPM in the simulation interpreter (protocol.ML_TOOLS["python.gpusim"]), and MACE in its own
    # (["python.mace"]), as calls run them: the only bake runs of either op, so their labels rest on them.
    "particles_batch": (GPUSIM_PYTHON, _PARTICLES, ()),
    "chem_mace": (MACE_PYTHON, _CHEM_MACE, ()),
}
#: The op each case runs as a call does: a case that passes on every architecture the op's row names
#: (``ops.OpSpec.machines``) proves that op for the image's labels (``image_labels.py``).
PROVES = {"physics_batch": "physics.batch", "a2f_cuda": "face.from_audio", "hair_batch": "hair.batch",
          "text_match": "measure.text_match", "particles_batch": "particles.batch", "chem_mace": "chem.batch"}
#: Cases whose warm run must be faster than the cold one (OpenMM keeps no compile cache, it proves NVRTC loads; A2F
#: proves ONNX Runtime's CUDA provider loads).
CACHED = ("mjwarp_humanoid", "mjwarp_two_link", "mjx_humanoid", "triton_add", "physics_batch")


def read_env(path: str) -> dict[str, str]:
    """``KEY=VALUE`` lines of ``gpu.env``; comments and blanks skipped."""
    env: dict[str, str] = {}
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            env[key.strip()] = value.strip()
    return env


def run_case(python: str, script: str, argv: tuple[str, ...], env: dict[str, str], timeout_s: float = 1800) -> tuple[float, str]:
    """The case's seconds and what its last ``OK`` line says after the word."""
    # From a file, not -c: Triton's @jit reads its function's source and refuses one defined in a -c string
    # (9 Dec 2026: triton_add failed every L4 warm with "@jit functions should be defined in a Python file").
    with tempfile.NamedTemporaryFile("w", suffix=".py", prefix="gpu_warm_case_", delete=False) as f:
        f.write(script)
    began = time.monotonic()
    try:
        done = subprocess.run([python, f.name, *argv], env=env, capture_output=True, text=True, timeout=timeout_s)
    finally:
        os.unlink(f.name)
    if done.returncode != 0 or "OK" not in done.stdout:
        raise RuntimeError(f"exit {done.returncode}: {(done.stderr or done.stdout)[-600:]}")
    said = [line[2:].strip() for line in done.stdout.splitlines() if line.startswith("OK")]
    return round(time.monotonic() - began, 2), (said[-1] if said else "")[:2000]


CACHE_KEYS = ("WARP_CACHE_PATH", "JAX_COMPILATION_CACHE_DIR", "TRITON_CACHE_DIR", "CUDA_CACHE_PATH")


def cache_files(gpu_env: dict[str, str]) -> set[str]:
    """Every file now in the kernel cache folders gpu.env names."""
    return {str(p) for key in CACHE_KEYS if gpu_env.get(key) and os.path.isdir(gpu_env[key])
            for p in pathlib.Path(gpu_env[key]).rglob("*") if p.is_file()}


def judged(name: str, cold: float, warm: float, added: int, filled_by: str | None) -> dict:
    """A case's result. A cached case passes when its warm run is faster than its cold one, but only when the cold run
    added files to the caches: one whose kernels an earlier case already compiled (physics_batch after
    mjwarp_humanoid) runs warm twice, and its cold and warm times differ by noise alone, so it passes as already warm
    from that case, said in CACHES.json."""
    result = {"cold_s": cold, "warm_s": warm, "cache_files_added": added}
    if name not in CACHED:
        return {**result, "ok": True}
    if added == 0:
        return {**result, "ok": True, "already_warm_from": filled_by or "the image"}
    return {**result, "ok": warm < cold}


def folder_mib(path: str) -> float:
    total = sum(p.stat().st_size for p in pathlib.Path(path).rglob("*") if p.is_file())
    return round(total / 2**20, 1)


def arch_of(compute_cap: str) -> str:
    """``sm_120`` for a compute capability of ``12.0``, ``sm_89`` for ``8.9``."""
    major, _, minor = compute_cap.strip().partition(".")
    if not (major.isdigit() and minor.isdigit()):
        raise ValueError(f"no compute capability in {compute_cap!r}")
    return f"sm_{major}{minor}"


def merged(previous: dict, arch: str, run: dict) -> dict:
    """The report with this architecture's run added (or replaced); ``ok`` only when every architecture's run was."""
    arches = {**(previous.get("arches") or {}), arch: run}
    return {"arches": arches, "ok": all(r.get("ok") for r in arches.values())}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", default="/etc/render/gpu.env")
    parser.add_argument("--report", default="/opt/render/CACHES.json")
    args = parser.parse_args(argv)
    gpu_env = read_env(args.env)
    env = {**os.environ, **gpu_env, "PYTHONUNBUFFERED": "1"}
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,compute_cap,driver_version", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    report: dict = {"gpu": gpu, "cases": {}, "caches": {}, "ok": True}
    arch = arch_of(gpu.split(",")[1]) if gpu.count(",") >= 1 else "unknown"
    filled_by = None   # the last case whose cold run added cache files
    for name, (python, script, case_argv) in CASES.items():
        interpreter = gpu_env.get(python, python)
        try:
            before = cache_files(gpu_env)
            cold, _ = run_case(interpreter, script, case_argv, env)
            added = len(cache_files(gpu_env) - before)
            warm, said = run_case(interpreter, script, case_argv, env)
            report["cases"][name] = {**judged(name, cold, warm, added, filled_by), **({"said": said} if said else {})}
            filled_by = name if added else filled_by
        except Exception as error:  # noqa: BLE001 - the case's failure is the bake's, by name
            report["cases"][name] = {"ok": False, "error": f"{type(error).__name__}: {str(error)[:600]}"}
        report["ok"] = report["ok"] and report["cases"][name]["ok"]
        print(f"gpu_warm: {name} {json.dumps(report['cases'][name])}", file=sys.stderr, flush=True)
    for key in CACHE_KEYS:
        folder = gpu_env.get(key)
        if folder and os.path.isdir(folder):
            report["caches"][key] = {"path": folder, "mib": folder_mib(folder)}
            subprocess.run(["chown", "-R", "root:root", folder], check=False)
            subprocess.run(["chmod", "-R", "a+rX,go-w", folder], check=False)
    path = pathlib.Path(args.report)
    previous = json.loads(path.read_text()) if path.is_file() else {}
    whole = merged(previous, arch, report)
    path.write_text(json.dumps(whole, indent=1) + "\n")
    print(json.dumps(whole))
    return 0 if report["ok"] and arch != "unknown" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
