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
- ``portrait_cuda``: the image's own ``video.portrait_animate`` (``worker/ml_media.py``) on the ML set's check face (human.build's)
  driven by itself for 25 frames, which passes only when it reports ``"device": "cuda"`` (LivePortrait in half
  precision) and ``"landmarks_device": "cuda"``, its landmark model's session on ``CUDAExecutionProvider``: the torch
  device alone passed the 10 Dec 2026 L4 bake while the landmarks ran on the CPU;
- ``physics_batch``: the image's own ``physics.batch`` (``worker/physics.py batch``) on the humanoid, 1,024 rows x 100
  steps, which must report the ``mujoco_warp`` engine. ``gpu.env``'s ``WARP_CACHE_PATH`` is set here, so the runner
  compiles into the baked cache itself: the op's own kernels (its determinism and sizes, not only the plain step's) are
  what a call then finds warm on each architecture;
- ``hair_batch``: the image's own ``hair.batch`` (``worker/hair.py batch``), 500 strands of 9 particles for 50 steps,
  which must report the ``warp`` engine;
- ``text_match``: the image's own ``measure.text_match`` (``worker/tool_run.py``) on one test-pattern frame, PE-Core in
  the ML interpreter, which must write its metrics;
- ``audio_match``: the image's own ``measure.audio_match`` (``worker/tool_run.py``) on a 10 s tone with a prompt and a
  pink-noise reference, CLAP in fp16 in the ML interpreter, which must pass and write its metrics;
- ``particles_batch``: the image's own ``particles.batch`` (``worker/particles.py batch``), Newton's implicit MPM, 2
  rows of a 10^3 block for 20 steps, which must report Newton's solver;
- ``chem_mace``: the image's own ``chem.batch`` engine ``mace`` (``worker/chem.py batch``, MACE-MPA-0 medium in the
  MACE interpreter) on 2 rows of 32 copper atoms for 20 steps with cuEquivariance on (the default), so the case runs
  chem.py's own non-fused conversion: on the 9 Dec 2026 L4 warm TorchSim's fused one failed for want of
  OpenEquivariance. It must report ``mace`` on this GPU. It then sizes the op on this GPU without judging it: 8 rows of
  1,008 copper atoms for 50 steps, its seconds and the GPU memory in use at its peak (``nvidia-smi``, less what was in
  use before), or the overflow, said in the report, so ``chem.batch``'s row (``vram_gib``, its machines) rests on a
  reading of each type, with the versions the report names.
- ``splat_train``: the image's own ``splat.train`` (``worker/splat_train.py train``, Brush on Vulkan) on a scene drawn
  in numpy, 24 views at 192x128 with a start cloud, 1,000 steps, which must pass its held-out floors (14 dB, SSIM 0.5:
  it read 16.7 dB and 0.66 in 8 s on the 12-10 L4), report the GPU (a ``DiscreteGpu`` Vulkan adapter, never a
  software one) and write its splats and preview.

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

_PORTRAIT = """
import json, os, shutil, subprocess, sys, tempfile
work = tempfile.mkdtemp()
os.makedirs(os.path.join(work, "out"))
shutil.copy("/opt/tools/liveportrait/check_face.png", os.path.join(work, "face.png"))
subprocess.run(["/usr/bin/ffmpeg", "-nostdin", "-v", "error", "-loop", "1", "-i", "face.png", "-vf",
                "crop=288:288:'16+12*sin(n/2)':16", "-t", "1", "-r", "25", "-c:v", "libx264", "-pix_fmt",
                "yuv420p", "drive.mp4"], cwd=work, check=True)
# video.portrait_animate reads a render.consent.v1 record bound by hash to both inputs before any model loads
# (worker/consent_record.py, PERFORMANCE). The check face is human.build's synthetic figure, no person's.
import hashlib
digest = lambda name: hashlib.sha256(open(os.path.join(work, name), "rb").read()).hexdigest()
with open(os.path.join(work, "consent.json"), "w") as fh:
    json.dump({"schema": "render.consent.v1", "project": "render bake GPU warm",
               "document": "none needed: the check face is human.build's synthetic figure, no person's",
               "disclosure": True, "face_rights": True, "performance_rights": True, "non_deceptive": True,
               "inputs": {"source": digest("face.png"), "driving": digest("drive.mp4")}}, fh)
spec = {"params": {"source": "face.png", "driving": "drive.mp4", "consent": "consent.json"},
        "tools": {"ffmpeg": "/usr/bin/ffmpeg", "ffprobe": "/usr/bin/ffprobe", "models": "/opt/tools/models",
                  "liveportrait": "/opt/tools/liveportrait"}, "codec": "h264", "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/ml_media.py", "portrait_animate", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, done.stderr[-600:]
said = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{") and '"device"' in line]
assert said and said[-1]["device"] == "cuda", f"video.portrait_animate ran on {said[-1]['device'] if said else 'nothing'}"
marks = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{") and '"landmarks_device"' in line]
assert marks and marks[-1]["landmarks_device"] == "cuda", \
    f"video.portrait_animate's landmark model ran on {marks[-1]['landmarks_device'] if marks else 'nothing'}, not CUDAExecutionProvider"
assert os.path.getsize(os.path.join(work, "out", "animated.mp4")) > 0
print("OK", said[-1], marks[-1])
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

_AUDIO_MATCH = """
import json, os, subprocess, sys, tempfile
work = tempfile.mkdtemp()
os.makedirs(os.path.join(work, "out"))
for name, src in (("tone.wav", "sine=frequency=440:duration=10"), ("noise.wav", "anoisesrc=color=pink:seed=3:duration=10")):
    subprocess.run(["/usr/bin/ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", src, "-ac", "1", "-ar", "48000",
                    os.path.join(work, name)], check=True)
spec = {"params": {"candidate": ["tone.wav"], "prompt": ["a pure sine tone"], "reference": ["noise.wav"]},
        "inputs": ["tone.wav", "noise.wav"], "room": 8}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/tool_run.py", "measure_audio_match", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, (done.stderr or done.stdout)[-600:]
metrics = json.load(open(os.path.join(work, "out", "metrics.json")))
assert metrics.get("verdict") == "pass" and "A03_similarity" in [c["id"] for c in metrics["checks"]], metrics.get("checks")
print("OK", json.dumps({"score": metrics.get("score"), "model": metrics["audio_match"]["model"]}))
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

_SPLAT_TRAIN = """
import json, os, struct, subprocess, sys, tempfile
import cv2, numpy as np
# A tiny scene drawn here, no Blender: three coloured spheres on a 5 m checker floor under a sky, seen by 24 cameras on
# a ring at 192x128 (Blender's camera frame: looking down -z, y up), with the solve's cameras.json and a start cloud.
work = tempfile.mkdtemp()
W, H, F = 192, 128, 150.0
balls = [((0.0, 0.0, 0.5), 0.5, (220, 60, 50)), ((1.0, 0.4, 0.35), 0.35, (40, 160, 230)), ((-0.8, 0.6, 0.3), 0.3, (90, 200, 70))]
def look(eye, target=(0.0, 0.0, 0.3)):
    eye = np.array(eye); f = np.array(target) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, u, -f, eye
    return m
@np.errstate(invalid="ignore")
def draw(m):
    v, u = np.mgrid[0:H, 0:W] + 0.5
    d = np.stack([(u - W / 2) / F, -(v - H / 2) / F, -np.ones_like(u)], -1) @ m[:3, :3].T
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    o = m[:3, 3]; best = np.full((H, W), np.inf); img = np.zeros((H, W, 3))
    sky = 0.5 + 0.5 * d[..., 2:3]; img[:] = (1 - sky) * np.array([235, 225, 200]) + sky * np.array([110, 160, 230])
    t = np.where(d[..., 2] < -1e-6, -o[2] / np.minimum(d[..., 2], -1e-6), np.inf)
    hit = o + t[..., None] * d; floor = np.isfinite(t) & (np.abs(hit[..., 0]) < 2.5) & (np.abs(hit[..., 1]) < 2.5)
    check = ((np.floor(hit[..., 0] * 2) + np.floor(hit[..., 1] * 2)) % 2 == 0)
    img[floor] = np.where(check[floor, None], [200, 200, 200], [60, 60, 70]); best[floor] = t[floor]
    for c, r, col in balls:
        oc = o - np.array(c); b = (d * oc).sum(-1); disc = b * b - (oc @ oc - r * r)
        tt = np.where(disc > 0, -b - np.sqrt(np.maximum(disc, 0)), np.inf); near = (tt > 0) & (tt < best)
        n = (o + tt[..., None] * d - np.array(c)) / r; shade = 0.35 + 0.65 * np.clip(n @ np.array([0.4, -0.3, 0.87]), 0, 1)
        img[near] = np.array(col) * shade[near, None]; best[near] = tt[near]
    return np.clip(img, 0, 255).astype(np.uint8)
frames, names = [], []
for k in range(24):
    a = 2 * np.pi * k / 24; m = look((3.2 * np.cos(a), 3.2 * np.sin(a), 1.4 + 0.3 * np.sin(3 * a)))
    names.append(f"{k:04d}.png"); cv2.imwrite(os.path.join(work, names[-1]), draw(m)[..., ::-1])
    frames.append({"index": k, "source_frame": k, "time_s": k / 24, "solved": True, "matrix_world": m.tolist(),
                   "w2c": np.linalg.inv(m).tolist()})
json.dump({"schema": "render.camera_solve.v1", "lens": {"width": W, "height": H, "fx": F, "fy": F, "cx": W / 2,
           "cy": H / 2, "k1": 0.0}, "frames": frames}, open(os.path.join(work, "cameras.json"), "w"))
rng = np.random.default_rng(7); pts = []
for c, r, col in balls:
    n = rng.normal(size=(400, 3)); n /= np.linalg.norm(n, axis=1, keepdims=True); pts += [(*(np.array(c) + r * q), *col) for q in n]
pts += [(x, y, 0.0, 130, 130, 135) for x, y in rng.uniform(-2.5, 2.5, size=(800, 2))]
with open(os.path.join(work, "points.ply"), "wb") as f:   # binary, as video.camera_solve writes it (Brush reads no ASCII)
    f.write(f"ply\\nformat binary_little_endian 1.0\\nelement vertex {len(pts)}\\nproperty float x\\nproperty float y\\n"
            "property float z\\nproperty uchar red\\nproperty uchar green\\nproperty uchar blue\\nend_header\\n".encode())
    f.writelines(struct.pack("<fffBBB", x, y, z, int(r), int(g), int(b)) for x, y, z, r, g, b in pts)
spec = {"params": {"frames": names, "cameras": "cameras.json", "points": "points.ply", "steps": 1000, "holdout_every": 8,
                   "min_psnr": 14.0, "min_ssim": 0.5},
        "inputs": names + ["cameras.json", "points.ply"], "room": 8,
        "tools": {"brush": "/opt/tools/brush/brush_app", "ffmpeg": "/usr/bin/ffmpeg"}}
done = subprocess.run([sys.executable, "-I", "/opt/render/render/worker/splat_train.py", "train", json.dumps(spec)],
                      cwd=work, capture_output=True, text=True, timeout=600)
assert done.returncode == 0, (done.stderr or done.stdout)[-800:]
facts = json.load(open(os.path.join(work, "out", "metrics.json")))["facts"]
adapter = facts.get("adapter") or {}
assert adapter.get("type") == "DiscreteGpu" and adapter.get("backend") == "Vulkan", adapter
assert os.path.getsize(os.path.join(work, "out", "splats.ply")) > 0 and os.path.isfile(os.path.join(work, "out", "preview.png"))
print("OK", json.dumps({k: facts.get(k) for k in ("splats", "heldout_psnr_db", "heldout_ssim", "seconds", "adapter")}))
"""

_WEBGL = """
import os, re, subprocess, tempfile
# web.capture.gpu's first act, as a call does it (tool_run.webgl_renderer): the image's headless Chrome with HyperFrames'
# hardware flags (ANGLE over the driver's EGL) asked for its WebGL 2 renderer; a software one (SwiftShader, llvmpipe)
# fails the case, so the label never rests on a Chrome that would capture at CPU speed.
# The hosted image's Chrome is HyperFrames' own, at the path /opt/tools/env.sh exports (the worker's CHROME); the open
# image's is the staged one (15 Dec 2026: the warm has no worker environment, and the staged path is not on the hosted image).
envsh = open("/opt/tools/env.sh").read() if os.path.isfile("/opt/tools/env.sh") else ""
exported = re.search(r"^export CHROME=(\\S+)$", envsh, re.M)
chrome = os.environ.get("CHROME") or (exported.group(1) if exported else "/opt/tools/chromium/chrome-headless-shell")
work = tempfile.mkdtemp()
page = os.path.join(work, "probe.html")
open(page, "w").write("<!doctype html><pre id=r></pre><script>let r='';try{const g=document.createElement('canvas')"
                      ".getContext('webgl2');const e=g&&g.getExtension('WEBGL_debug_renderer_info');r=g?(e?g.getParameter("
                      "e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER)):'no webgl2'}catch(x){r='error '+x}"
                      "document.getElementById('r').textContent='RENDERER '+r+' END'</script>")
done = subprocess.run([chrome, "--headless", "--use-gl=angle", "--use-angle=gl-egl", "--ignore-gpu-blocklist",
                       "--enable-gpu-rasterization", "--no-sandbox", "--user-data-dir=" + os.path.join(work, "profile"),
                       "--dump-dom", "file://" + page], capture_output=True, text=True, timeout=120)
found = re.search(r"RENDERER (.*?) END", done.stdout)
renderer = found.group(1).strip() if found else "no answer: " + done.stderr[-300:]
low = renderer.lower()
assert found and not low.startswith(("no webgl", "error")), renderer
assert not any(s in low for s in ("swiftshader", "llvmpipe", "softpipe", "lavapipe", "software")), renderer
print("OK", renderer)
"""

#: name -> (interpreter env name or path, script, argv)
CASES: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "mjwarp_humanoid": ("RENDER_GPUSIM_PYTHON", _MJWARP, (f"{MODELS}/humanoid.xml", "1024", "96", "384")),
    "mjwarp_two_link": ("RENDER_GPUSIM_PYTHON", _MJWARP, (f"{MODELS}/two_link.xml", "4096", "8", "8")),
    "mjx_humanoid": ("RENDER_GPUSIM_PYTHON", _MJX, ()),
    "triton_add": (ML_PYTHON, _TRITON, ()),
    "openmm_cuda": ("RENDER_OPENMM_PYTHON", _OPENMM, ()),
    "a2f_cuda": (ML_PYTHON, _A2F, ()),
    "portrait_cuda": (ML_PYTHON, _PORTRAIT, ()),
    # The interpreter physics.batch's record names (protocol.ML_TOOLS["python.gpusim"], the python-gpu launcher with
    # gpusim's CUDA libraries on the library path): the warm runs the op exactly as a call does.
    "physics_batch": (GPUSIM_PYTHON, _PHYSICS, (f"{MODELS}/humanoid.xml",)),
    # The image's own hair.batch (Warp, 500 strands x 9 particles, 50 steps) and measure.text_match (PE-Core on one
    # frame in the ML interpreter, on the GPU): the only bake runs of either op, so their image labels rest on them.
    "hair_batch": (GPUSIM_PYTHON, _HAIR, ()),
    "text_match": ("/opt/tools/ml/bin/python", _TEXT_MATCH, ()),
    # measure.audio_match: CLAP (fp16) on a 10 s tone against a prompt and a pink-noise reference, in the ML interpreter
    # on the GPU: the only bake run of the op, so its clap label rests on it.
    "audio_match": ("/opt/tools/ml/bin/python", _AUDIO_MATCH, ()),
    # Newton's MPM in the simulation interpreter (protocol.ML_TOOLS["python.gpusim"]), and MACE in its own
    # (["python.mace"]), as calls run them: the only bake runs of either op, so their labels rest on them.
    "particles_batch": (GPUSIM_PYTHON, _PARTICLES, ()),
    "chem_mace": (MACE_PYTHON, _CHEM_MACE, ()),
    # Brush on the image's Vulkan driver, run by the ML interpreter as splat.train's calls run it: the only bake run
    # of the op, so its label rests on it. Brush keeps no kernel cache of its own here; it proves Vulkan loads.
    "splat_train": (ML_PYTHON, _SPLAT_TRAIN, ()),
    # web.capture.gpu's GPU proof: Chrome gets a hardware WebGL renderer on the image's driver (the only bake run of the
    # op, so its webgl label rests on it). The image's own Python runs it; it imports nothing beyond the library.
    "webgl_capture": ("/usr/bin/python3", _WEBGL, ()),
}
#: The op each case runs as a call does: a case that passes on every architecture the op's row names
#: (``ops.OpSpec.machines``) proves that op for the image's labels (``image_labels.py``).
PROVES = {"physics_batch": "physics.batch", "a2f_cuda": "face.from_audio", "portrait_cuda": "video.portrait_animate",
          "hair_batch": "hair.batch", "text_match": "measure.text_match", "audio_match": "measure.audio_match",
          "particles_batch": "particles.batch", "chem_mace": "chem.batch", "splat_train": "splat.train",
          "webgl_capture": "web.capture.gpu"}
#: Cases whose warm run must be faster than the cold one (OpenMM keeps no compile cache, it proves NVRTC loads; A2F
#: and the portrait prove ONNX Runtime's CUDA provider and PyTorch's load).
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
