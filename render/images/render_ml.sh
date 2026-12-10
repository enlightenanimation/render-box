#!/usr/bin/env bash
# The ML set of the hosted image: what worker/ml_media.py runs on (audio.speak, video.lip_sync, video.grade_match,
# video.relight, video.interpolate, video.upscale, face.from_audio, audio.direct, image.geometry, image.lift_to_splat), and a GPU build of PyTorch for the ML interpreter of
# render_cpu.sh, with open_clip and PE-Core S16-384 there for measure.text_match (tool_run.py).
#
#   sudo bash render_ml.sh <folder with requirements.txt and models.txt>
#
# Runs once, as root, on a machine render_cpu.sh has finished on (Ubuntu 24.04, x86-64, network open), and needs no GPU.
# Every package is installed by its locked hash and every weight is checked by bytes and sha256 before it is kept.
# PyTorch's GPU wheels bring NVIDIA's CUDA runtime and cuDNN under NVIDIA's own licences, so this set is for the hosted
# image only; the open image does not carry it. The NVIDIA driver is not part of it. Audio2Face-3D's weights are under
# the NVIDIA Open Model License (images/licenses/audio2face-3d/NOTICE.txt), also for the hosted image only; ONNX Runtime
# runs them on the CUDA and cuDNN wheels PyTorch's lock pins.
set -euo pipefail

SET="${1:?the folder with requirements.txt and models.txt}"
MLG=/opt/tools/mlg
MODELS=/opt/tools/models
SEEDVR2_REVISION=f7362118d67db1045f4374428a0f5c814c7d0b7a   # numz/ComfyUI-SeedVR2_VideoUpscaler, Apache-2.0
SEEDVR2_SHA256=4539bb100acdab465d628285b6dec59a7c432b5e364145176c03564029c39bdd
MOGE_REVISION=74fbce054ebed49800de42d0ad0e83495065719a      # microsoft/MoGe, MIT (DINOv2 inside it: Apache-2.0)
MOGE_SHA256=cc6f3525cec7694b97d6d9af7d8854f546cda082f3abc944be17dfb6ad892309
UTILS3D_REVISION=62f09d58509485564e24d5d9f6aac9ee9ebc0c37  # EasternJournalist/utils3d-moge, MIT
UTILS3D_SHA256=a6917f2e641b1221daf2e2df06f4605e1754defa07abf4059fc514ddbebffc68
TORCH=2.14.1+cu130

ml_fail() { echo "FAIL $*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || ml_fail "run as root"
[ -x /opt/tools/ml/bin/python ] || ml_fail "render_cpu.sh has not run here"
UV="$(command -v uv || true)"
for c in /usr/local/bin/uv /root/.local/bin/uv; do [ -n "$UV" ] || { [ -x "$c" ] && UV="$c"; }; done
[ -n "$UV" ] || ml_fail "uv is not here"
export UV_CACHE_DIR=/var/tmp/uv-ml UV_LINK_MODE=hardlink UV_NO_PROGRESS=1
INDEX=(--index-url https://download.pytorch.org/whl/cu130 --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match)

echo "== the ML set's interpreter"
"$UV" venv --python /opt/tools/ml/bin/python "$MLG"
"$UV" pip install --python "$MLG/bin/python" "${INDEX[@]}" --no-deps --require-hashes -r "$SET/requirements.txt"

echo "== GPU PyTorch for the ML interpreter (image.segment, video.segment and the rest keep their code)"
awk '/^[a-z0-9]/ { keep = ($0 ~ /^(torch|torchvision|triton|cuda-bindings|cuda-pathfinder|cuda-toolkit|nvidia-[a-z0-9-]+)==/) } keep' \
  "$SET/requirements.txt" > /var/tmp/torch-gpu.txt
"$UV" pip install --python /opt/tools/ml/bin/python "${INDEX[@]}" --no-deps --require-hashes -r /var/tmp/torch-gpu.txt
echo "== open_clip for measure.text_match, beside the GPU torch (images/ml/pe-core.txt)"
"$UV" pip install --python /opt/tools/ml/bin/python --no-deps --require-hashes -r "$SET/pe-core.txt"
for py in "$MLG/bin/python" /opt/tools/ml/bin/python; do
  [ "$("$py" -c 'import torch; print(torch.__version__)')" = "$TORCH" ] || ml_fail "$py's torch is not $TORCH"
  "$py" -c 'import torch, torchvision; assert torch.version.cuda and torch.backends.cudnn.version()'
done
"$MLG/bin/python" -c 'import onnxruntime as o; assert o.__version__ == "1.32.0" and "CUDAExecutionProvider" in o.get_available_providers()' \
  || ml_fail "the ML set's ONNX Runtime is not the CUDA build 1.32.0"

echo "== the weights"
while read -r folder file bytes sha licence url; do
  case "$folder" in ''|'#'*) continue ;; esac
  target="$MODELS/$folder/$file"
  mkdir -p "$(dirname "$target")"
  curl -fsSL --retry 5 --retry-all-errors -o "$target" "$url"
  [ "$(stat -c %s "$target")" = "$bytes" ] || ml_fail "$folder/$file is not $bytes bytes"
  echo "$sha  $target" | sha256sum -c --strict --quiet - || ml_fail "$folder/$file is not the pinned sha256"
done < "$SET/models.txt"
[ -s "$MODELS/face_landmarker.task" ] || ml_fail "render_cpu.sh left no face landmarker model"
# Audio2Face-3D's notice goes beside its weights and NVIDIA's copy of its licence (a models.txt row): the licence asks
# that both reach anyone the model reaches.
A2F_NOTICE=/opt/render/render/images/licenses/audio2face-3d/NOTICE.txt
[ -s "$A2F_NOTICE" ] || ml_fail "images/licenses/audio2face-3d/NOTICE.txt is missing: the model does not ship without its notice"
install -m 644 "$A2F_NOTICE" "$MODELS/audio2face-3d-v3.0/NOTICE.txt"
# PE-Core loads offline from its folder (open_clip's local-dir, its own bundled tokenizer) and encodes one text to 512.
[ "$(cd /tmp && /opt/tools/ml/bin/python -I -c 'import open_clip; d = "local-dir:/opt/tools/models/pe-core-s16-384"; m, _, _ = open_clip.create_model_and_transforms(d); print(list(m.encode_text(open_clip.get_tokenizer(d)(["a red square"]), normalize=True).shape))')" = "[1, 512]" ] \
  || ml_fail "PE-Core does not load from /opt/tools/models/pe-core-s16-384 or does not encode a text to 512"

echo "== SeedVR2's code"
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/seedvr2.tgz \
  "https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler/archive/$SEEDVR2_REVISION.tar.gz"
echo "$SEEDVR2_SHA256  /var/tmp/seedvr2.tgz" | sha256sum -c --strict --quiet - || ml_fail "SeedVR2's code is not the pinned archive"
mkdir -p /opt/tools/seedvr2
tar xzf /var/tmp/seedvr2.tgz --strip-components 1 -C /opt/tools/seedvr2
[ -s /opt/tools/seedvr2/inference_cli.py ] && [ -s /opt/tools/seedvr2/LICENSE ] || ml_fail "SeedVR2's code is incomplete"

echo "== MoGe-2's code (image.geometry): the model and its utils3d, pinned archives, imported from their folders"
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/moge.tgz "https://github.com/microsoft/MoGe/archive/$MOGE_REVISION.tar.gz"
echo "$MOGE_SHA256  /var/tmp/moge.tgz" | sha256sum -c --strict --quiet - || ml_fail "MoGe's code is not the pinned archive"
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/utils3d.tgz \
  "https://github.com/EasternJournalist/utils3d-moge/archive/$UTILS3D_REVISION.tar.gz"
echo "$UTILS3D_SHA256  /var/tmp/utils3d.tgz" | sha256sum -c --strict --quiet - || ml_fail "utils3d-moge is not the pinned archive"
mkdir -p /opt/tools/moge/code /opt/tools/moge/utils3d
tar xzf /var/tmp/moge.tgz --strip-components 1 -C /opt/tools/moge/code
tar xzf /var/tmp/utils3d.tgz --strip-components 1 -C /opt/tools/moge/utils3d
[ -s /opt/tools/moge/code/moge/model/v2.py ] && [ -s /opt/tools/moge/code/LICENSE ] && [ -s /opt/tools/moge/utils3d/LICENSE ] \
  || ml_fail "MoGe's code is incomplete"

echo "== the set's own check, on CPU"
work="$(mktemp -d)"; mkdir -p "$work/out"; cd "$work"
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i testsrc2=size=320x180:rate=24:duration=0.5 -c:v libx264 -pix_fmt yuv420p clip.mp4
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i smptebars=size=320x180 -frames:v 1 ref.png
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i testsrc2=size=320x240 -frames:v 1 still.png
TOOLS='"tools":{"ffmpeg":"/usr/bin/ffmpeg","ffprobe":"/usr/bin/ffprobe","models":"/opt/tools/models","seedvr2":"/opt/tools/seedvr2","moge":"/opt/tools/moge","whisper":"/opt/tools/bin/whisper-cli"},"codec":"h264","room":8'
echo '{"lines":[{"text":"The kettle is on."}]}' > script.json
echo '{"kind":"studio.direction.v1","lines":[{"id":"l1","text":"The kettle is on.","curve":[{"t":1,"pause_s":0.3},{"t":3,"emphasis":1,"pace_wps":2.5}]}]}' > direct.json
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i sine=frequency=180:duration=1.5 -ar 48000 line.wav
# check OP PARAMS: ml_media.py's verb of OP (its name after the dot) on the fixtures; each op that passes is listed in
# ML.json's tool_ops, which image_labels.py reads for the image's labels.
PROVEN=/var/tmp/ml-proven.txt; : > "$PROVEN"
check() {
  rm -rf out; mkdir out
  "$MLG/bin/python" -I /opt/render/render/worker/ml_media.py "${1#*.}" "{\"params\":$2,$TOOLS}" || ml_fail "the ML set's $1 did not run"
  [ -s out/report.json ] || ml_fail "the ML set's $1 wrote no report"
  [ -z "${3:-}" ] || for f in $3; do [ -s "out/$f" ] || ml_fail "the ML set's $1 wrote no $f"; done
  echo "$1" >> "$PROVEN"
}
check video.grade_match '{"video":"clip.mp4","reference":"ref.png"}'
check video.relight '{"video":"clip.mp4"}'
check video.interpolate '{"video":"clip.mp4","max_frames":3}'
check audio.speak '{"script":"script.json"}'
check audio.direct '{"script":"direct.json"}' "line_01.wav plan.json metrics.json"
check face.from_audio '{"audio":"line.wav","identity":"Claire","fps":30}' face.json
# image.geometry on a still, then image.lift_to_splat from its file and from Depth Anything with a given scale.
check image.geometry '{"image":"still.png","resolution_level":0}' "geometry.npz depth.png normals.png"
cp out/geometry.npz geometry.npz
check image.lift_to_splat '{"image":"still.png","geometry":"geometry.npz"}' splats.ply
check image.lift_to_splat '{"image":"still.png","depth_scale":2.0,"fov_x_deg":60}' splats.ply
"$MLG/bin/python" -c 'from diffusers import AutoencoderKL, UNet2DConditionModel; from transformers import WhisperModel; import mediapipe, librosa, peft, omegaconf, rotary_embedding_torch'
cd /; rm -rf "$work"

python3 - "$SET" "$TORCH" "$SEEDVR2_REVISION" "$MOGE_REVISION" "$UTILS3D_REVISION" <<'PY'
import json, subprocess, sys
folder, torch, seedvr2, moge, utils3d = sys.argv[1:6]
rows = [line.split() for line in open(folder + "/models.txt") if line.strip() and not line.startswith("#")]
packages = [line.split(" ")[0] for name in ("/requirements.txt", "/pe-core.txt") for line in open(folder + name)
            if line[:1].isalnum()]
used = int(subprocess.run(["df", "-m", "--output=used", "/"], capture_output=True, text=True).stdout.split()[-1])
proven = [line.strip() for line in open("/var/tmp/ml-proven.txt") if line.strip()]
json.dump({"torch": torch, "packages": packages, "seedvr2": seedvr2, "moge": moge, "utils3d_moge": utils3d, "disk_used_mib": used, "weights": [
    {"name": f"{d}/{f}", "bytes": int(n), "sha256": s, "licence": l, "url": u} for d, f, n, s, l, u in rows],
    "tool_ops": [{"op": op, "exit": 0, "missing": []} for op in proven]},
    open("/opt/render/ML.json", "w"), indent=1)
print(json.dumps({"ml_weights": len(rows), "ml_bytes": sum(int(r[2]) for r in rows), "disk_used_mib": used}))
PY
rm -rf /var/tmp/uv-ml /var/tmp/torch-gpu.txt /var/tmp/seedvr2.tgz /var/tmp/moge.tgz /var/tmp/utils3d.tgz /var/tmp/ml-proven.txt
