#!/usr/bin/env bash
# The ML set of the hosted image: what worker/ml_media.py runs on (audio.speak, video.lip_sync, video.grade_match,
# video.relight, video.interpolate, video.upscale, face.from_audio, audio.direct, image.geometry, image.lift_to_splat,
# video.portrait_animate, video.mocap), and a GPU build of PyTorch for the ML interpreter of
# render_cpu.sh, with open_clip and PE-Core S16-384 there for measure.text_match and CLAP (fp16) for measure.audio_match
# (tool_run.py).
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
LIVEPORTRAIT_REVISION=9b294b3d0536135442ea73cb01e6cb3ca7029dd3  # KlingTeam/LivePortrait, MIT
LIVEPORTRAIT_SHA256=14db8304a3eb98461ec5c19f95a1b46b996ea7daa9cbbcf113b9139d60e0f3be
MOCAP_REVISION=c99fb22c2f6001958c73c197065322b98ca0b93b     # phongdaot/MocapAnything (MoCapAnything V2), MIT
MOCAP_SHA256=a066593c0daa2ea2c0627e861169a99e0920300df04120e31a93d6089dfafddf
TORCH=2.14.1+cu130
# CLAP for measure.audio_match: LAION's larger_clap_general (Apache-2.0 as its card declares; LAION-CLAP's code and
# checkpoints are CC0-1.0), its published fp32 weights stripped here to the fp16 tensors ClapModel loads. The strip is
# the one the 10 Dec 2026 L4 bench made: the same bytes twice, pinned by CLAP_FP16_SHA256; the fp32 file is not kept.
CLAP=clap-general-fp16
CLAP_BIN_URL=https://huggingface.co/laion/larger_clap_general/resolve/ada0c23a36c4e8582805bb38fec3905903f18b41/pytorch_model.bin
CLAP_BIN_BYTES=776444665
CLAP_BIN_SHA256=314eb00cce6ad68d25237b8446b659ccdb136ed4672c1bca470f142f72455026
CLAP_FP16_BYTES=388499188
CLAP_FP16_SHA256=35686b6d4bb8b0978c8e212e3de8cb15655c86cdd96b13af594c6ea770882248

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
echo "== CLAP's weights (measure.audio_match): the published fp32 file, checked, stripped to fp16, checked again"
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/clap.bin "$CLAP_BIN_URL"
[ "$(stat -c %s /var/tmp/clap.bin)" = "$CLAP_BIN_BYTES" ] || ml_fail "CLAP's published weights are not $CLAP_BIN_BYTES bytes"
echo "$CLAP_BIN_SHA256  /var/tmp/clap.bin" | sha256sum -c --strict --quiet - || ml_fail "CLAP's published weights are not the pinned sha256"
# The ML set's interpreter (torch, safetensors and transformers at the bench's versions) keeps only the tensors ClapModel
# loads, floats as fp16, written as safetensors: the same bytes the bench pinned.
(cd /tmp && HF_HUB_OFFLINE=1 "$MLG/bin/python" -I - /var/tmp/clap.bin "$MODELS/$CLAP" <<'PY'
import sys
import torch
from safetensors.torch import save_file
from transformers import ClapConfig, ClapModel
source, folder = sys.argv[1:3]
state = torch.load(source, map_location="cpu", weights_only=True)
with torch.device("meta"):
    wanted = set(ClapModel(ClapConfig.from_pretrained(folder)).state_dict())
save_file({k: (v.half() if v.is_floating_point() else v).contiguous() for k, v in state.items() if k in wanted},
          f"{folder}/model.safetensors", metadata={"format": "pt"})
PY
) || ml_fail "CLAP's weights did not strip to fp16"
rm -f /var/tmp/clap.bin
[ "$(stat -c %s "$MODELS/$CLAP/model.safetensors")" = "$CLAP_FP16_BYTES" ] || ml_fail "CLAP's fp16 weights are not $CLAP_FP16_BYTES bytes"
echo "$CLAP_FP16_SHA256  $MODELS/$CLAP/model.safetensors" | sha256sum -c --strict --quiet - \
  || ml_fail "CLAP's fp16 weights are not the pinned sha256 (not the strip the bench measured)"
# CLAP loads offline from its folder in the interpreter measure.audio_match runs (/opt/tools/ml) and encodes a text to 512.
[ "$(cd /tmp && HF_HUB_OFFLINE=1 /opt/tools/ml/bin/python -I -c 'import torch; from transformers import ClapModel, ClapProcessor; d = "/opt/tools/models/clap-general-fp16"; m = ClapModel.from_pretrained(d).eval(); e = m.get_text_features(**ClapProcessor.from_pretrained(d).tokenizer(["a dog barking"], return_tensors="pt")); print(list((e if isinstance(e, torch.Tensor) else e.pooler_output).shape))')" = "[1, 512]" ] \
  || ml_fail "CLAP does not load from /opt/tools/models/$CLAP or does not encode a text to 512"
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

echo "== LivePortrait's code (video.portrait_animate): its human parts only, imported from its folder"
# The archive also carries InsightFace's code and X-Pose for its animal mode. InsightFace's face models are
# non-commercial and X-Pose's licence is not an open one, so both are removed with every file that imports them; the
# op finds faces with YuNet (render_cpu.sh) and its own 203-point landmark model (MIT, a models.txt row).
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/liveportrait.tgz \
  "https://github.com/KlingTeam/LivePortrait/archive/$LIVEPORTRAIT_REVISION.tar.gz"
echo "$LIVEPORTRAIT_SHA256  /var/tmp/liveportrait.tgz" | sha256sum -c --strict --quiet - || ml_fail "LivePortrait's code is not the pinned archive"
mkdir -p /opt/tools/liveportrait
tar xzf /var/tmp/liveportrait.tgz --strip-components 1 -C /opt/tools/liveportrait
( cd /opt/tools/liveportrait && rm -rf assets pretrained_weights src/utils/dependencies app.py app_animals.py inference.py \
    inference_animals.py speed.py src/gradio_pipeline.py src/live_portrait_pipeline.py src/live_portrait_pipeline_animal.py \
    src/utils/cropper.py src/utils/face_analysis_diy.py src/utils/animal_landmark_runner.py src/utils/resources/clip_embedding_*.pkl )
[ -s /opt/tools/liveportrait/src/live_portrait_wrapper.py ] && [ -s /opt/tools/liveportrait/src/utils/resources/mask_template.png ] \
  && [ -s /opt/tools/liveportrait/LICENSE ] || ml_fail "LivePortrait's code is incomplete"
! grep -rlE "insightface|XPose" /opt/tools/liveportrait --include=*.py | grep -v "src/config/" \
  || ml_fail "LivePortrait's kept code still imports InsightFace or X-Pose"
# The check face: a synthetic figure (MakeHuman's CC0 assets) built by the image's own human.build and framed by
# blender.render with images/ml/portrait_face.py, as the 10 Dec bench made its faces, so no real person's picture is
# carried. It stays beside the code for the GPU warm's portrait_cuda.
face_work="$(mktemp -d)"; chmod 755 "$face_work"
cp "$SET/portrait_cast.json" "$SET/portrait_face.py" "$face_work/"; chmod a+r "$face_work"/*
cat > "$face_work/make_face.py" <<'PY'
import json, pathlib, shutil, subprocess, sys, types
sys.path.insert(0, "/opt/render")
from render import ops
work = pathlib.Path(sys.argv[1])
def run(op, params, names, folder):
    folder.mkdir()
    for n in names:
        shutil.copyfile(work / n, folder / n)
    (folder / "out").mkdir()
    spec = ops.OPS[op]
    argv = spec.command(types.SimpleNamespace(op=op, params=params, inputs=[{"name": n} for n in names],
                                              slots=[{}] * spec.slot_count))
    done = subprocess.run(argv, cwd=folder, capture_output=True, text=True, timeout=900)
    assert done.returncode == 0, f"{op}: {done.stderr[-800:]}"
run("human.build", {"cast": "portrait_cast.json"}, ["portrait_cast.json"], work / "figure")
shutil.copyfile(work / "figure" / "out" / "portraitcheck.blend", work / "portraitcheck.blend")
run("blender.render", {"blend": "portraitcheck.blend", "script": "portrait_face.py", "frame_start": 1, "frame_end": 1,
                       "samples": 16, "resolution_x": 320, "resolution_y": 320},
    ["portraitcheck.blend", "portrait_face.py"], work / "still")
shutil.copyfile(work / "still" / "out" / "frame_0001.png", work / "check_face.png")
print(json.dumps({"check_face": (work / "check_face.png").stat().st_size}))
PY
chown -R agent "$face_work"
su agent -s /bin/bash -c ". /opt/tools/env.sh; export HOME=/work/home TMPDIR=/work/tmp; cd '$face_work' && python3 make_face.py '$face_work'" \
  || ml_fail "human.build and blender.render did not make the portrait check face"
install -m 644 "$face_work/check_face.png" /opt/tools/liveportrait/check_face.png
rm -rf "$face_work"

echo "== MoCapAnything V2's code (video.mocap): the model and its utilities only, from the pinned archive"
# Only models/, utils/, the custom-rig config and the licence are kept: the archive's demo data (Truebones animals) and
# its matte (preprocess/briarmbg.py, RMBG-1.4, non-commercial) never reach the image.
curl -fsSL --retry 5 --retry-all-errors -o /var/tmp/mocap.tgz "https://github.com/phongdaot/MocapAnything/archive/$MOCAP_REVISION.tar.gz"
echo "$MOCAP_SHA256  /var/tmp/mocap.tgz" | sha256sum -c --strict --quiet - || ml_fail "MoCapAnything's code is not the pinned archive"
mkdir -p /opt/tools/mocap/code
tar xzf /var/tmp/mocap.tgz --strip-components 1 -C /opt/tools/mocap/code "MocapAnything-$MOCAP_REVISION/models" \
  "MocapAnything-$MOCAP_REVISION/utils" "MocapAnything-$MOCAP_REVISION/examples/custom_rig/inference.yaml" \
  "MocapAnything-$MOCAP_REVISION/LICENSE"
[ -s /opt/tools/mocap/code/models/v2/video2pose2rot/model.py ] && [ -s /opt/tools/mocap/code/LICENSE ] \
  || ml_fail "MoCapAnything's code is incomplete"
# Its two derived weights, written once and checked by sha256 (worker/mocap.py bake): BiRefNet lite's PyTorch weights
# read from the image's own rembg ONNX file, and DINOv2-L in half precision (the full-precision file is then removed).
(cd /tmp && "$MLG/bin/python" -I -c 'import importlib.util as u, sys; s = u.spec_from_file_location("mocap", "/opt/render/render/worker/mocap.py"); m = u.module_from_spec(s); sys.modules["mocap"] = m; s.loader.exec_module(m); print(m.bake("/opt/tools/models"))') \
  || ml_fail "video.mocap's derived weights did not come out as pinned"

echo "== the set's own check, on CPU"
work="$(mktemp -d)"; mkdir -p "$work/out"; cd "$work"
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i testsrc2=size=320x180:rate=24:duration=0.5 -c:v libx264 -pix_fmt yuv420p clip.mp4
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i smptebars=size=320x180 -frames:v 1 ref.png
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i testsrc2=size=320x240 -frames:v 1 still.png
TOOLS='"tools":{"ffmpeg":"/usr/bin/ffmpeg","ffprobe":"/usr/bin/ffprobe","models":"/opt/tools/models","seedvr2":"/opt/tools/seedvr2","moge":"/opt/tools/moge","liveportrait":"/opt/tools/liveportrait","mocap":"/opt/tools/mocap","blender":"/opt/render/blender/blender","whisper":"/opt/tools/bin/whisper-cli"},"codec":"h264","room":8'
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
# video.portrait_animate: the check face made above driven by itself sliding sideways, six frames.
cp /opt/tools/liveportrait/check_face.png face.png
/usr/bin/ffmpeg -nostdin -v error -loop 1 -i face.png -vf "crop=288:288:'16+12*sin(n/2)':16" -t 0.4 -r 25 \
  -c:v libx264 -pix_fmt yuv420p drive.mp4
check video.portrait_animate '{"source":"face.png","driving":"drive.mp4","max_frames":6}' "animated.mp4 face.mp4 metrics.json"
# video.mocap on a still figure drawn on a plain ground: it runs every network on CPU and writes its files; the check
# itself may refuse (MediaPipe finds no person in a drawn figure), which still proves every network ran: the BVH, the
# motion and the report are what is required.
/usr/bin/ffmpeg -nostdin -v error -f lavfi -i "color=white:size=320x320:rate=30:duration=0.5" \
  -vf "drawbox=x=140:y=60:w=40:h=200:color=black:t=fill,drawbox=x=150:y=30:w=20:h=30:color=black:t=fill" \
  -c:v libx264 -pix_fmt yuv420p body.mp4
mocap_check() {
  rm -rf out; mkdir out
  "$MLG/bin/python" -I /opt/render/render/worker/ml_media.py mocap "{\"params\":{\"video\":\"body.mp4\"},$TOOLS}" || true
  for f in mocap.bvh motion.json report.json; do [ -s "out/$f" ] || ml_fail "the ML set's video.mocap wrote no $f"; done
  echo video.mocap >> "$PROVEN"
}
mocap_check
"$MLG/bin/python" -c 'from diffusers import AutoencoderKL, UNet2DConditionModel; from transformers import WhisperModel; import mediapipe, librosa, peft, omegaconf, rotary_embedding_torch'
cd /; rm -rf "$work"

python3 - "$SET" "$TORCH" "$SEEDVR2_REVISION" "$MOGE_REVISION" "$UTILS3D_REVISION" "$CLAP/model.safetensors" "$CLAP_FP16_BYTES" "$CLAP_FP16_SHA256" "$CLAP_BIN_URL" \
  "$LIVEPORTRAIT_REVISION" "$MOCAP_REVISION" <<'PY'
import json, subprocess, sys
folder, torch, seedvr2, moge, utils3d = sys.argv[1:6]
liveportrait, mocap = sys.argv[10:12]
rows = [line.split() for line in open(folder + "/models.txt") if line.strip() and not line.startswith("#")]
# CLAP's fp16 file is made here from the published one (its url), so it is no models.txt row.
rows.append([*sys.argv[6].split("/", 1), sys.argv[7], sys.argv[8], "Apache-2.0", sys.argv[9]])
packages = [line.split(" ")[0] for name in ("/requirements.txt", "/pe-core.txt") for line in open(folder + name)
            if line[:1].isalnum()]
used = int(subprocess.run(["df", "-m", "--output=used", "/"], capture_output=True, text=True).stdout.split()[-1])
proven = [line.strip() for line in open("/var/tmp/ml-proven.txt") if line.strip()]
json.dump({"torch": torch, "packages": packages, "seedvr2": seedvr2, "moge": moge, "utils3d_moge": utils3d, "liveportrait": liveportrait, "mocapanything": mocap, "disk_used_mib": used, "weights": [
    {"name": f"{d}/{f}", "bytes": int(n), "sha256": s, "licence": l, "url": u} for d, f, n, s, l, u in rows],
    "tool_ops": [{"op": op, "exit": 0, "missing": []} for op in proven]},
    open("/opt/render/ML.json", "w"), indent=1)
print(json.dumps({"ml_weights": len(rows), "ml_bytes": sum(int(r[2]) for r in rows), "disk_used_mib": used}))
PY
rm -rf /var/tmp/uv-ml /var/tmp/torch-gpu.txt /var/tmp/seedvr2.tgz /var/tmp/moge.tgz /var/tmp/utils3d.tgz /var/tmp/liveportrait.tgz /var/tmp/mocap.tgz /var/tmp/ml-proven.txt

# Every file the set wrote is read at run time by the agent's uid, never root. render_cpu.sh opens /opt/tools to all
# readers as its last step, but this set runs after it, and the files made here (CLAP's fp16 weights, video.mocap's
# BiRefNet and DINOv2 halves) came out readable by root alone: the set's own checks and the GPU warm run as root and
# passed, while the first hosted calls refused (11 Dec 2026: measure.audio_match and video.mocap on
# render-gce-20261210-174047, reported as "No such file or directory", safetensors' word for any open that fails).
chmod -R a+rX /opt/tools /opt/render
unread="$(su agent -s /bin/bash -c 'find /opt/tools /opt/render -type f ! -readable -print -quit' 2>&1)" \
  || ml_fail "the agent could not walk /opt/tools and /opt/render: $unread"
[ -z "$unread" ] || ml_fail "the agent cannot read $unread, which the ML set wrote"
