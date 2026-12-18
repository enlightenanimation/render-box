#!/usr/bin/env bash
# The GPU image's own set, on top of render_cpu.sh and render_ml.sh: the GPU simulation stack the G4 measurement ran
# (8 Dec 2026, render-engine.md "Machine images"), the environment that makes it load, the MPS daemon a pooled GPU
# machine runs, and the folders its kernel caches live in.
#
#   sudo bash render_gpu.sh <folder with sim.txt, openmm.txt, mace.txt, weights.txt, gpu_warm.py and models/>
#
# Runs once, as root, on the builder after render_ml.sh (Ubuntu 24.04, x86-64, network open). It needs no GPU: the
# caches are filled later on a G4 by gpu_warm.py (build_gce_image.sh --kind gpu). Every package is installed by its
# locked hash. What it lays down:
#
#   /opt/tools/gpusim    Warp 1.20, MuJoCo Warp 4.1, JAX 0.12.1 (cuda13), MJX and Newton 1.8.0 (particles.batch, no
#                        extras): gpu/sim.txt.
#   /opt/tools/openmm    OpenMM 8.6.1 with its CUDA 13.0 runtime and NVRTC: gpu/openmm.txt (its own venv: its CUDA 13.0
#                        wheels and gpusim's 13.5 ones cannot share one).
#   /opt/tools/mace      chem.batch's engine mace: PyTorch 2.14.1 (cu130), mace-torch 0.3.17, TorchSim 0.7.0 and
#                        cuEquivariance's Apache-2.0 layer, never NVIDIA's proprietary kernels: gpu/mace.txt. Its own venv,
#                        so the ML set's interpreters keep theirs.
#   /opt/tools/models    MACE-MPA-0 medium (MIT, 79 MB), by its pinned size and sha256: gpu/weights.txt.
#   /opt/tools/brush     splat.train's trainer: Brush 0.3.0's Linux release (Apache-2.0, one 171 MB binary linked to
#                        glibc alone, no weights), by the release archive's sha256; it trains on Vulkan through the
#                        driver's own ICD (libnvidia-gl), so it needs no CUDA library of a venv. Proved by gpu_warm.py.
#   bin/python-gpu       a launcher in each venv that puts that venv's nvidia/cu13/lib first on LD_LIBRARY_PATH: NVRTC
#                        opens libnvrtc-builtins.so.13.x by name, and OpenMM failed without it (measured).
#   /etc/render/gpu.env  the kernel caches' folders (WARP_CACHE_PATH, JAX_COMPILATION_CACHE_DIR, TRITON_CACHE_DIR,
#                        CUDA_CACHE_PATH under /opt/render/cache), the MPS pipe and log folders, and C_INCLUDE_PATH at the
#                        ML interpreter's own Python headers (Triton compiles a helper that includes Python.h: measured).
#                        The pool supervisor (worker/pool_supervisor.py) reads it and gives each tenant a copy of the caches.
#   render-mps.service   nvidia-cuda-mps-control -d as root, started at boot where a GPU is present
#                        (ConditionPathExists=/dev/nvidia0), stopped with the machine: eight small OpenMM runs gave 3.8x the
#                        throughput under MPS and none without it (measured).
#   /opt/render/gpu/models  the MuJoCo scenes the caches are warmed with (MuJoCo Warp's humanoid, Apache-2.0; a two-link
#                        pendulum of ours).
#   /opt/render/GPU.json the set's record: packages, versions, the env, disk use.
set -euo pipefail

SET="${1:?the folder with sim.txt, openmm.txt, mace.txt, weights.txt, gpu_warm.py and models/}"
SIM=/opt/tools/gpusim
OMM=/opt/tools/openmm
MACE=/opt/tools/mace
MODELS=/opt/tools/models
BRUSH=/opt/tools/brush
BRUSH_VERSION=v0.3.0   # ArthurBrussee/brush, Apache-2.0
BRUSH_SHA256=4f0f9a8785d1951c62df26aae247c02c5bba32b00f40b06df4e1c9b867399e20
CACHE=/opt/render/cache
ENVFILE=/etc/render/gpu.env

gpu_fail() { echo "FAIL $*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || gpu_fail "run as root"
[ -x /opt/tools/mlg/bin/python ] || gpu_fail "render_ml.sh has not run here: the GPU image carries the ML set first"
UV="$(command -v uv || true)"
for c in /usr/local/bin/uv /root/.local/bin/uv; do [ -n "$UV" ] || { [ -x "$c" ] && UV="$c"; }; done
[ -n "$UV" ] || gpu_fail "uv is not here"
PY="$(readlink -f /usr/local/bin/python3)"
export UV_CACHE_DIR=/var/tmp/uv-gpu UV_LINK_MODE=hardlink UV_NO_PROGRESS=1

# launcher VENV: bin/python-gpu, the venv's python with its own CUDA 13 libraries first on the library path.
launcher() {
  local venv="$1" lib
  lib="$(find "$venv/lib" -path '*/nvidia/cu13/lib' -type d | sed -n 1p)"
  [ -n "$lib" ] || gpu_fail "$venv has no nvidia/cu13/lib"
  ls "$lib"/libnvrtc-builtins.so* >/dev/null 2>&1 || gpu_fail "$venv's nvidia/cu13/lib has no libnvrtc-builtins"
  printf '#!/bin/sh\nexport LD_LIBRARY_PATH="%s${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"\nexec "%s" "$@"\n' \
    "$lib" "$venv/bin/python" > "$venv/bin/python-gpu"
  chmod 755 "$venv/bin/python-gpu"
}

echo "== the GPU simulation set"
"$UV" venv --python "$PY" "$SIM"
"$UV" pip install --python "$SIM/bin/python" --no-deps --require-hashes -r "$SET/sim.txt"
launcher "$SIM"
"$SIM/bin/python-gpu" -c 'import warp, mujoco_warp, mujoco, jax, mujoco.mjx; assert warp.__version__ == "1.20.0", warp.__version__'
"$SIM/bin/python-gpu" -c 'import newton; from newton.solvers import SolverImplicitMPM; assert newton.__version__ == "1.8.0", newton.__version__'
"$SIM/bin/python-gpu" -c 'import cupy, PIL; assert cupy.__version__ == "14.2.0", cupy.__version__'  # flow.lbm device gpu

echo "== OpenMM"
"$UV" venv --python "$PY" "$OMM"
"$UV" pip install --python "$OMM/bin/python" --no-deps --require-hashes -r "$SET/openmm.txt"
launcher "$OMM"
"$OMM/bin/python-gpu" -c 'import openmm; assert openmm.__version__.startswith("8.6.1"), openmm.__version__'

echo "== MACE (chem.batch engine mace)"
"$UV" venv --python "$PY" "$MACE"
"$UV" pip install --python "$MACE/bin/python" --index-url https://download.pytorch.org/whl/cu130 \
  --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match --no-deps --require-hashes -r "$SET/mace.txt"
launcher "$MACE"
"$MACE/bin/python-gpu" -c 'import torch, torch_sim, mace, cuequivariance_torch, ase; from torch_sim.models.mace import MaceModel; assert torch.__version__ == "2.14.1+cu130", torch.__version__'
if "$MACE/bin/python" -c 'import cuequivariance_ops_torch' 2>/dev/null; then gpu_fail "NVIDIA's proprietary cuEquivariance kernels are in $MACE"; fi
mkdir -p "$MODELS"
while read -r file bytes sha licence url; do
  case "$file" in ''|'#'*) continue ;; esac
  curl -fsSL --retry 5 --retry-all-errors -o "$MODELS/$file" "$url"
  [ "$(stat -c %s "$MODELS/$file")" = "$bytes" ] || gpu_fail "$file is not $bytes bytes"
  echo "$sha  $MODELS/$file" | sha256sum -c --strict --quiet - || gpu_fail "$file is not the pinned sha256"
done < "$SET/weights.txt"

echo "== Brush (splat.train): the release binary, by the archive's sha256"
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/brush.tar.xz \
  "https://github.com/ArthurBrussee/brush/releases/download/$BRUSH_VERSION/brush-app-x86_64-unknown-linux-gnu.tar.xz"
echo "$BRUSH_SHA256  /var/tmp/brush.tar.xz" | sha256sum -c --strict --quiet - || gpu_fail "Brush is not the pinned release"
mkdir -p "$BRUSH"
tar xJf /var/tmp/brush.tar.xz --strip-components 1 -C "$BRUSH"
rm -f /var/tmp/brush.tar.xz
[ -x "$BRUSH/brush_app" ] && [ -s "$BRUSH/LICENSE" ] || gpu_fail "Brush's release is incomplete"
"$BRUSH/brush_app" --version | grep -x "brush-cli ${BRUSH_VERSION#v}" >/dev/null || gpu_fail "Brush is not $BRUSH_VERSION"
! ldd "$BRUSH/brush_app" | grep "not found" >/dev/null || gpu_fail "Brush lacks a library: $(ldd "$BRUSH/brush_app" | grep 'not found')"

echo "== the scenes the caches are warmed with"
mkdir -p /opt/render/gpu/models
cp "$SET"/models/*.xml /opt/render/gpu/models/
install -m 0755 "$SET/gpu_warm.py" /opt/render/gpu/gpu_warm.py   # the bake's cache warm runs it on a G4
"$SIM/bin/python" -c 'import mujoco, sys; [mujoco.MjModel.from_xml_path(p) for p in sys.argv[1:]]' /opt/render/gpu/models/*.xml

echo "== the environment, the cache folders and MPS"
INCLUDE="$(/opt/tools/mlg/bin/python -c 'import sysconfig; print(sysconfig.get_paths()["include"])')"
[ -s "$INCLUDE/Python.h" ] || gpu_fail "the ML interpreter's Python has no headers at $INCLUDE: Triton could not build its helper"
mkdir -p "$CACHE"/warp "$CACHE"/jax "$CACHE"/triton "$CACHE"/cuda /etc/render /var/lib/render-mps/pipe /var/lib/render-mps/log
cat > "$ENVFILE" <<ENV
# The GPU image's environment (render_gpu.sh). The baked caches are read-only; worker/pool_supervisor.py gives each
# tenant its own writable copy (hard links) and points these names at it.
WARP_CACHE_PATH=$CACHE/warp
JAX_COMPILATION_CACHE_DIR=$CACHE/jax
JAX_PERSISTENT_CACHE_MIN_COMPILE_TIME_SECS=0
TRITON_CACHE_DIR=$CACHE/triton
CUDA_CACHE_PATH=$CACHE/cuda
CUDA_CACHE_MAXSIZE=4294967296
CUDA_MPS_PIPE_DIRECTORY=/var/lib/render-mps/pipe
CUDA_MPS_LOG_DIRECTORY=/var/lib/render-mps/log
C_INCLUDE_PATH=$INCLUDE
RENDER_GPUSIM_PYTHON=$SIM/bin/python-gpu
RENDER_OPENMM_PYTHON=$OMM/bin/python-gpu
RENDER_MACE_PYTHON=$MACE/bin/python-gpu
ENV
# v0.2.6 GPU open toolpack: kinesia (0e5628d646, CC0-1.0) in its own isolated venv
KINESIA=/opt/tools/kinesia
KINESIA_URL="https://github.com/flyaurelien/kinesia/archive/0e5628d6462da4df657f56bd8563fb3d2eb9a11a.tar.gz"
KINESIA_BYTES="75640474"
KINESIA_SHA256="7daf24681693290d188fb73b691f55f4c49261d6de5b8c559ef7419bfd14bfc4"
mkdir -p /var/tmp/uv-gpu/kinesia
curl -fsSL --retry 3 --retry-delay 2 -o /var/tmp/uv-gpu/kinesia.tar.gz "$KINESIA_URL"
[ "$(stat -c %s /var/tmp/uv-gpu/kinesia.tar.gz)" = "$KINESIA_BYTES" ] || { echo "kinesia size mismatch" >&2; exit 1; }
[ "$(sha256sum /var/tmp/uv-gpu/kinesia.tar.gz | awk '{print $1}')" = "$KINESIA_SHA256" ] || { echo "kinesia sha256 mismatch" >&2; exit 1; }
tar -xzf /var/tmp/uv-gpu/kinesia.tar.gz -C /var/tmp/uv-gpu/kinesia --strip-components=1
export PATH="/usr/local/bin:/root/.local/bin:/opt/tools/bin:$PATH"
uv venv --python /usr/local/bin/python3 "$KINESIA"
uv pip install --python "$KINESIA/bin/python" --no-cache /var/tmp/uv-gpu/kinesia
"$KINESIA/bin/kinesia" --help >/dev/null
echo "RENDER_KINESIA_BIN=$KINESIA/bin/kinesia" >> /etc/render/gpu.env

cat > /etc/systemd/system/render-mps.service <<'UNIT'
[Unit]
Description=NVIDIA MPS control daemon for the render pool (render_gpu.sh)
ConditionPathExists=/dev/nvidia0
After=systemd-modules-load.service

[Service]
Type=forking
EnvironmentFile=/etc/render/gpu.env
ExecStartPre=/usr/bin/nvidia-smi -c DEFAULT
ExecStart=/usr/bin/nvidia-cuda-mps-control -d
ExecStop=/bin/sh -c 'echo quit | /usr/bin/nvidia-cuda-mps-control'
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
# nvidia-cuda-mps-control comes with the driver's compute utilities, which build_gce_image.sh installs after this set.
systemctl enable render-mps.service >/dev/null

python3 - "$SET" "$SIM" "$OMM" "$INCLUDE" "$MACE" "$BRUSH" "$BRUSH_VERSION" "$BRUSH_SHA256" <<'PY'
import json, re, subprocess, sys
folder, sim, omm, include, mace, brush, brush_version, brush_sha256 = sys.argv[1:9]
pins = lambda name: re.findall(r"(?m)^([a-z0-9_.-]+)==([^ \\\n]+)", open(f"{folder}/{name}").read())
used = int(subprocess.run(["df", "-m", "--output=used", "/"], capture_output=True, text=True).stdout.split()[-1])
doc = {"gpusim": {"python": f"{sim}/bin/python-gpu", "packages": dict(pins("sim.txt"))},
       "openmm": {"python": f"{omm}/bin/python-gpu", "packages": dict(pins("openmm.txt"))},
       "mace": {"python": f"{mace}/bin/python-gpu", "packages": dict(pins("mace.txt"))},
       "weights": [dict(zip(("file", "bytes", "sha256", "licence", "url"), line.split()))
                   for line in open(f"{folder}/weights.txt") if line.strip() and not line.startswith("#")],
       "brush": {"binary": f"{brush}/brush_app", "version": brush_version, "archive_sha256": brush_sha256,
                 "licence": "Apache-2.0"},
       "python_include": include, "env": "/etc/render/gpu.env", "mps_unit": "render-mps.service",
       "disk_used_mib": used}
json.dump(doc, open("/opt/render/GPU.json", "w"), indent=1)
print(json.dumps({"gpusim_packages": len(doc["gpusim"]["packages"]), "openmm_packages": len(doc["openmm"]["packages"]),
                  "disk_used_mib": used}))
PY
rm -rf /var/tmp/uv-gpu
