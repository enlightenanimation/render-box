# Wave two, group python_media: Python audio, speech, vision and OCR tools for scripts run by sandbox.run, with no
# engine operation of their own. Every pin, URL, size and sha256 below is what the wave-two measurement installed and
# ran in this image on GitHub's amd64 and arm64 runners (2026-11-27, .github/measure/wave2/python_media.py). Both
# architectures resolved the same versions and fetched the same files, so nothing here branches on the architecture.
#
# render_cpu.sh sources this file when RENDER_WAVE2=1 (the open flavour, which also sets RENDER_LIGHT_SET=1). It calls
# wave2_python_media_install after the light set, whose helpers it uses (light_fetch, light_hold, light_held,
# render_record_*), and wave2_python_media_check with the light set's checks, whose light_run it uses. Its licence notes
# in images/licenses/ are copied by render_cpu.sh's licence loop; each check row lands in VERSIONS.wave2.

wave2_python_media_install() {
  echo "== wave two, python_media: audio, speech, vision and OCR tools for sandbox.run (open)"
  local models=/opt/tools/models
  local dest bytes sha url path blob name pair enc bad
  # Each venv's new distributions, all pinned to the measured versions and installed with --no-deps, so nothing a venv
  # already holds (numpy, torch, OpenCV, onnxruntime) can move; light_held then proves it.
  local tools_pins=("pyloudnorm==0.2.0")
  local gfx_pins=("uharfbuzz==0.57.0")
  local ml_pins=(
    # pretty_midi (its bundled GPL-2.0 SoundFont is deleted below) and Silero VAD (its models are in the wheel)
    "pretty-midi==0.2.11.post0" "mido==1.3.3" "six==1.17.0" "importlib-resources==7.1.0" "silero-vad==6.3"
    # the ml venv had no OpenCV: the headless build of the tool venv's opencv-contrib-python version, shared by
    # RapidOCR, docTR, RF-DETR and Video Depth Anything
    "opencv-python-headless==5.0.0.93"
    "rapidocr==3.10.0" "pyclipper==1.4.0" "shapely==2.2.0" "omegaconf==2.4.0" "colorlog==6.12.0"
    "python-doctr==1.2.0" "h5py==3.16.0" "rapidfuzz==3.14.6" "anyascii==0.3.3" "langdetect==1.0.9" "pypdfium2==5.15.2"
    "validators==0.36.0"
    # RF-DETR's Apache-2.0 sizes only: rfdetr[plus] (PML-1.0) is never installed
    "rfdetr==1.12.1" "supervision==0.32.3" "pydeprecate==0.9.0" "defusedxml==0.7.1"
    "speechbrain==1.1.2" "hyperpyyaml==1.2.3" "ruamel.yaml==0.18.17" "ruamel.yaml.clib==0.2.15" "sentencepiece==0.2.3"
    "onnx-asr==0.12.0")
  # The requirements left unmet on purpose: docTR runs on the headless cv2 and never imports onnx at package import;
  # supervision's av (PyPI's wheel bundles an FFmpeg with x264) and matplotlib are imported only by readers RF-DETR
  # does not use. The tool venv's three are the light set's.
  local ml_unmet=("python-doctr>onnx>=1.12.0,<3.0.0" "python-doctr>opencv-python>=4.5.0,<6.0.0"
                  "supervision>av>=14.2" "supervision>matplotlib>=3.6")
  local tools_unmet=("scenedetect>opencv-python" "trackers>opencv-python>=4.8.0" "supervision>av>=14.2")
  local pinned='import importlib.metadata as m, sys
bad = [p for p in sys.argv[1:] if m.version(p.split("==")[0]) != p.split("==")[1]]
sys.exit(f"not at the measured version: {bad}" if bad else 0)'

  light_hold /opt/tools/venv/bin/python /tmp/light/w2pm-tools.held
  UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/venv/bin/python --no-deps "${tools_pins[@]}"
  light_held /opt/tools/venv/bin/python /tmp/light/w2pm-tools.held "${tools_unmet[@]}"
  /opt/tools/venv/bin/python -I -B -c "$pinned" "${tools_pins[@]}" || render_fail "python_media: the tool venv's pins did not install"

  light_hold /opt/tools/gfx/bin/python /tmp/light/w2pm-gfx.held
  UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "${gfx_pins[@]}"
  light_held /opt/tools/gfx/bin/python /tmp/light/w2pm-gfx.held
  /opt/tools/gfx/bin/python -I -B -c "$pinned" "${gfx_pins[@]}" || render_fail "python_media: the gfx venv's pins did not install"

  # langdetect is an sdist; uv builds it at the same pin instant.
  light_hold /opt/tools/ml/bin/python /tmp/light/w2pm-ml.held
  UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/ml/bin/python --no-deps "${ml_pins[@]}"
  light_held /opt/tools/ml/bin/python /tmp/light/w2pm-ml.held "${ml_unmet[@]}"
  /opt/tools/ml/bin/python -I -B -c "$pinned" "${ml_pins[@]}" || render_fail "python_media: the ml venv's pins did not install"
  [ "$(/opt/tools/ml/bin/python -I -B -c 'import torch; print(torch.__version__)')" = "${TORCH_VERSION}+cpu" ] \
    || render_fail "python_media moved the ml venv's torch"

  # pretty_midi's wheel bundles TimGM6mb.sf2 (GPL-2.0): delete it (its RECORD line goes stale, which nothing reads).
  find /opt/tools/ml -path '*pretty_midi*' -name TimGM6mb.sf2 -delete
  [ -z "$(find /opt/tools -name TimGM6mb.sf2 -print -quit)" ] || render_fail "TimGM6mb.sf2 (GPL-2.0) is still in /opt/tools"
  # No in-process synthesizer or GPL phonemizer, no second OpenCV over the headless one, no PML-licensed RF-DETR sizes.
  # (captured, then tested: under pipefail a grep -q that stops early would turn the gate into a pass)
  bad="$(uv pip freeze --python /opt/tools/ml/bin/python | grep -Ei '^(pyfluidsynth|madmom|opencv-python|opencv-contrib-python|rfdetr-plus|easydict)==' || true)"
  [ -z "$bad" ] || render_fail "the ml venv holds pyfluidsynth, madmom, a second OpenCV, rfdetr-plus or easydict: $bad"
  # The light set's encoder gate saw these venvs before this group: run it again for cv2's FFmpeg and the new natives.
  enc="$(find /opt/tools/ml /opt/tools/gfx -type f \( -name '*.so' -o -name '*.so.*' \) \
           -exec grep -alE 'H\.264/MPEG-4 AVC codec - Copy|x264_encoder_open|x265_encoder_open|x265_api_get' {} + 2>/dev/null || true)"
  [ -z "$enc" ] || render_fail "these packaged libraries carry x264 or x265: $enc"
  enc="$(find /opt/tools/ml -type f -name 'libavcodec*.so*' -exec grep -alE -- '--enable-gpl|--enable-nonfree|--enable-libx264|--enable-libx265' {} + 2>/dev/null || true)"
  [ -z "$enc" ] || render_fail "these packaged FFmpeg libraries are configured with GPL, nonfree, x264 or x265: $enc"
  # The wheels that bundle native libraries carry their licence texts in their .dist-info folders.
  /opt/tools/ml/bin/python -I -B - <<'PY' || render_fail "a wheel lacks the licence texts of the libraries it bundles"
import importlib.metadata as m
for dist, tail in (("pypdfium2", "BUILD_LICENSES/pdfium.txt"), ("opencv-python-headless", "LICENSE-3RD-PARTY.txt"),
                   ("shapely", "LICENSE_GEOS")):
    assert any(str(f).endswith(tail) for f in m.distribution(dist).files), (dist, tail)
PY

  render_record_pip /opt/tools/venv/bin/python pyloudnorm MIT
  render_record_pip /opt/tools/gfx/bin/python uharfbuzz "Apache-2.0 AND MIT-Modern-Variant"
  render_record_pip /opt/tools/ml/bin/python pretty-midi MIT
  render_record_pip /opt/tools/ml/bin/python silero-vad MIT
  render_record_pip /opt/tools/ml/bin/python opencv-python-headless Apache-2.0
  render_record_pip /opt/tools/ml/bin/python rapidocr Apache-2.0
  render_record_pip /opt/tools/ml/bin/python python-doctr Apache-2.0
  render_record_pip /opt/tools/ml/bin/python pypdfium2 "Apache-2.0 OR BSD-3-Clause"
  render_record_pip /opt/tools/ml/bin/python rfdetr Apache-2.0
  render_record_pip /opt/tools/ml/bin/python speechbrain Apache-2.0
  render_record_pip /opt/tools/ml/bin/python sentencepiece Apache-2.0
  render_record_pip /opt/tools/ml/bin/python onnx-asr MIT

  # The weights, each file by its measured size and sha256: Hugging Face files at a pinned revision, release assets by
  # URL. GitHub publishes no digest for three docTR assets and Roboflow only an md5 for RF-DETR's: their sha256 is the
  # one both measurement runs read.
  while read -r dest bytes sha url; do
    [ -n "$dest" ] || continue
    mkdir -p "$(dirname "$models/$dest")"
    light_fetch "$url" "$models/$dest" "$bytes" "$sha"
  done <<'EOF'
opencv-zoo/object_tracking_vittrack/object_tracking_vittrack_2023sep.onnx 714726 2990f0b7cd44d92afa48cd97db6de7be113fc1d9594fddb74e2725c10478e91d https://huggingface.co/opencv/object_tracking_vittrack/resolve/868e4c941984c6363594ec34ee1c3ba0b75378a3/object_tracking_vittrack_2023sep.onnx
opencv-zoo/object_tracking_vittrack/LICENSE 11358 cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30 https://huggingface.co/opencv/object_tracking_vittrack/resolve/868e4c941984c6363594ec34ee1c3ba0b75378a3/LICENSE
lama/lama_fp32.onnx 208044816 1faef5301d78db7dda502fe59966957ec4b79dd64e16f03ed96913c7a4eb68d6 https://huggingface.co/Carve/LaMa-ONNX/resolve/c3c0c9e468934d62e79c329e35d82dd09ff8c444/lama_fp32.onnx
pp-ocrv5/ch_PP-OCRv5_det_mobile.onnx 4819576 4d97c44a20d30a81aad087d6a396b08f786c4635742afc391f6621f5c6ae78ae https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/PP-OCRv5/det/ch_PP-OCRv5_det_mobile.onnx
pp-ocrv5/ch_PP-OCRv5_rec_mobile.onnx 16631306 5825fc7ebf84ae7a412be049820b4d86d77620f204a041697b0494669b1742c5 https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/PP-OCRv5/rec/ch_PP-OCRv5_rec_mobile.onnx
pp-ocrv5/en_PP-OCRv5_rec_mobile.onnx 7872351 c3461add59bb4323ecba96a492ab75e06dda42467c9e3d0c18db5d1d21924be8 https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/PP-OCRv5/rec/en_PP-OCRv5_rec_mobile.onnx
doctr/models/fast_base-688a8b34.pt 65814772 688a8b3489e9f5d0290c476c6272ec3b18de3ee646c8a0dc158203b1a9c62ace https://github.com/mindee/doctr/releases/download/v0.8.1/fast_base-688a8b34.pt
doctr/models/db_mobilenet_v3_large-21748dd0.pt 16991778 21748dd02c0e40475d9ea53e72817c4f08ba90adea5231d0dc2c1a65d7d6b4e1 https://github.com/mindee/doctr/releases/download/v0.8.1/db_mobilenet_v3_large-21748dd0.pt
doctr/models/crnn_vgg16_bn-0417f351.pt 63303144 0417f3511f5c75369bdcbe06539853b9c2d170aa3baceb2acc454c775ddac087 https://github.com/mindee/doctr/releases/download/v0.12.0/crnn_vgg16_bn-0417f351.pt
doctr/models/crnn_mobilenet_v3_small_pt-3b919a02.pt 8420979 3b919a024482e79893bdc3819a1a5ae7003249f7b73fe0ea36ba9cebed02024b https://github.com/mindee/doctr/releases/download/v0.3.1/crnn_mobilenet_v3_small_pt-3b919a02.pt
rf-detr/rf-detr-small.pth 386045550 d81979a9213a2109345158ce9232668df4c1ae52e9b8db3f2ec0a8cbad959b33 https://repo.roboflow.com/rfdetr/small_coco/checkpoint_best_regular.pth
rf-detr/rf-detr-seg-small.pt 135042342 6de3da31b2572cac214a1c76cce4a92a13966d56390ac2b3a3de9a8dc2b2bca3 https://repo.roboflow.com/rfdetr/rf-detr-seg-s-ft.pth
video-depth-anything-small/video_depth_anything_vits.pth 116440756 13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609 https://huggingface.co/depth-anything/Video-Depth-Anything-Small/resolve/256875362cff76724b920335dfb4b29dd611f66e/video_depth_anything_vits.pth
spkrec-ecapa-voxceleb/hyperparams.yaml 1919 6f78854fa04ba59e761437b76a2575d3aba5e5016de3e9b69f0c9a5077fb1a41 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/resolve/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/hyperparams.yaml
spkrec-ecapa-voxceleb/embedding_model.ckpt 83316686 0575cb64845e6b9a10db9bcb74d5ac32b326b8dc90352671d345e2ee3d0126a2 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/resolve/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/embedding_model.ckpt
spkrec-ecapa-voxceleb/classifier.ckpt 5534328 fd9e3634fe68bd0a427c95e354c0c677374f62b3f434e45b78599950d860d535 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/resolve/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/classifier.ckpt
spkrec-ecapa-voxceleb/mean_var_norm_emb.ckpt 1921 cd70225b05b37be64fc5a95e24395d804231d43f74b2e1e5a513db7b69b34c33 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/resolve/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/mean_var_norm_emb.ckpt
spkrec-ecapa-voxceleb/label_encoder.txt 128619 e13c3a167bb4112685670ee896d20e2b565af16b3a4ceeaa8689fa4d22adb8b9 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/resolve/0f99f2d0ebe89ac095bcc5903c4dd8f72b367286/label_encoder.txt
parakeet-tdt-0.6b-v3/encoder-model.int8.onnx 652183999 6139d2fa7e1b086097b277c7149725edbab89cc7c7ae64b23c741be4055aff09 https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/resolve/8f23f0c03c8761650bdb5b40aaf3e40d2c15f1ce/encoder-model.int8.onnx
parakeet-tdt-0.6b-v3/decoder_joint-model.int8.onnx 18202004 eea7483ee3d1a30375daedc8ed83e3960c91b098812127a0d99d1c8977667a70 https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/resolve/8f23f0c03c8761650bdb5b40aaf3e40d2c15f1ce/decoder_joint-model.int8.onnx
parakeet-tdt-0.6b-v3/nemo128.onnx 139764 a9fde1486ebfcc08f328d75ad4610c67835fea58c73ba57e3209a6f6cf019e9f https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/resolve/8f23f0c03c8761650bdb5b40aaf3e40d2c15f1ce/nemo128.onnx
parakeet-tdt-0.6b-v3/vocab.txt 93939 d58544679ea4bc6ac563d1f545eb7d474bd6cfa467f0a6e2c1dc1c7d37e3c35d https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/resolve/8f23f0c03c8761650bdb5b40aaf3e40d2c15f1ce/vocab.txt
parakeet-tdt-0.6b-v3/config.json 97 666903c76b9798caf2c210afd4f6cd60b08a8dbf9800ec8d7a3bc0d2148ac466 https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/resolve/8f23f0c03c8761650bdb5b40aaf3e40d2c15f1ce/config.json
EOF

  # Video Depth Anything has no package: its inference code is vendored from the v1.3.1 tag's commit, each file checked
  # against the git blob id in that commit's tree (sha1 of "blob <size>\0" and the bytes). requirements.txt is not used.
  local vda="$models/video-depth-anything-small/src"
  while read -r path blob; do
    [ -n "$path" ] || continue
    url="https://raw.githubusercontent.com/DepthAnything/Video-Depth-Anything/aa35cb905c1c62278d222452122d668f6bd597cb/$path"
    mkdir -p "$(dirname "$vda/$path")"
    curl -fsSL --retry 5 --retry-all-errors -o "$vda/$path" "$url" || render_fail "could not fetch $url (curl exit $?)"
    [ "$({ printf 'blob %s\0' "$(stat -c %s "$vda/$path")"; cat "$vda/$path"; } | sha1sum | cut -d' ' -f1)" = "$blob" ] \
      || render_fail "$url is not git blob $blob"
  done <<'EOF'
LICENSE f49a4e16e68b128803cc2dcea614603632b04eac
utils/util.py 75ff80a841f2e30cb182a17c7a0e9e76ec062025
video_depth_anything/dinov2.py 83d250818c721c6df3b30d3f4352945527701615
video_depth_anything/dinov2_layers/__init__.py 8120f4bc83066cb3f825ce32daa3b437f88486f1
video_depth_anything/dinov2_layers/attention.py 815a2bf53dbec496f6a184ed7d03bcecb7124262
video_depth_anything/dinov2_layers/block.py 25488f57cc0ad3c692f86b62555f6668e2a66db1
video_depth_anything/dinov2_layers/drop_path.py af05625984dd14682cc96a63bf0c97bab1f123b1
video_depth_anything/dinov2_layers/layer_scale.py ca5daa52bd81d3581adeb2198ea5b7dba2a3aea1
video_depth_anything/dinov2_layers/mlp.py 5e4b315f972f9a9f54aef1e4ef4e81b52976f018
video_depth_anything/dinov2_layers/patch_embed.py 574abe41175568d700a389b8b96d1ba554914779
video_depth_anything/dinov2_layers/swiglu_ffn.py b3324b266fb0a50ccf8c3a0ede2ae10ac4dfa03e
video_depth_anything/dpt.py 8c43a1447799cc3550e7e5bba71577f7c5aec9e6
video_depth_anything/dpt_temporal.py d629a1127887ea561fadb5fc21aeae26313e24c6
video_depth_anything/motion_module/attention.py 41f551ba17e95c008f3ad1db5475c342855dd2a4
video_depth_anything/motion_module/motion_module.py d4d81a3e00dbbeb071cbccbf3bc1603178132f5f
video_depth_anything/util/blocks.py 0be16c053d8ae65bf33c5221351add16ecd6fb15
video_depth_anything/util/transform.py b14aacd44ea086b01725a9ca68bb49eadcf37d73
video_depth_anything/video_depth.py 5598d302afbefba2a6ed33bdaa1bce84260ef9c0
EOF
  # dpt_temporal.py imports easydict (LGPL-3.0-only) only for EasyDict(**kwargs): this MIT stand-in replaces it.
  cat > "$vda/easydict.py" <<'PY'
"""Stand-in for easydict.EasyDict (MIT, written for the render engine): a dict with attribute access."""
class EasyDict(dict):
    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError as error:
            raise AttributeError(key) from error
    def __setattr__(self, key, value):
        self[key] = value
PY

  render_record_weight vittrack-2023sep 868e4c941984c6363594ec34ee1c3ba0b75378a3 Apache-2.0 \
    https://huggingface.co/opencv/object_tracking_vittrack "$models/opencv-zoo/object_tracking_vittrack/object_tracking_vittrack_2023sep.onnx"
  render_record_weight lama-fp32 c3c0c9e468934d62e79c329e35d82dd09ff8c444 Apache-2.0 https://huggingface.co/Carve/LaMa-ONNX "$models/lama/lama_fp32.onnx"
  for name in ch_PP-OCRv5_det_mobile ch_PP-OCRv5_rec_mobile en_PP-OCRv5_rec_mobile; do
    render_record_weight "$name" "rapidocr-v3.10.0" Apache-2.0 https://www.modelscope.cn/models/RapidAI/RapidOCR "$models/pp-ocrv5/$name.onnx"
  done
  for pair in v0.8.1:fast_base-688a8b34 v0.8.1:db_mobilenet_v3_large-21748dd0 v0.12.0:crnn_vgg16_bn-0417f351 \
              v0.3.1:crnn_mobilenet_v3_small_pt-3b919a02; do
    name="${pair#*:}"
    render_record_weight "doctr-${name%-*}" "${pair%%:*}" Apache-2.0 \
      "https://github.com/mindee/doctr/releases/download/${pair%%:*}/$name.pt" "$models/doctr/models/$name.pt"
  done
  render_record_weight rf-detr-small rfdetr-1.12.1 Apache-2.0 https://repo.roboflow.com/rfdetr/small_coco/checkpoint_best_regular.pth "$models/rf-detr/rf-detr-small.pth"
  render_record_weight rf-detr-seg-small rfdetr-1.12.1 Apache-2.0 https://repo.roboflow.com/rfdetr/rf-detr-seg-s-ft.pth "$models/rf-detr/rf-detr-seg-small.pt"
  render_record_weight video-depth-anything-small 256875362cff76724b920335dfb4b29dd611f66e Apache-2.0 \
    https://huggingface.co/depth-anything/Video-Depth-Anything-Small "$models/video-depth-anything-small/video_depth_anything_vits.pth"
  render_record_binary video-depth-anything-code v1.3.1 Apache-2.0 \
    "git+https://github.com/DepthAnything/Video-Depth-Anything@aa35cb905c1c62278d222452122d668f6bd597cb" "$vda/video_depth_anything/video_depth.py"
  render_record_weight spkrec-ecapa-voxceleb 0f99f2d0ebe89ac095bcc5903c4dd8f72b367286 Apache-2.0 \
    https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb "$models/spkrec-ecapa-voxceleb/embedding_model.ckpt"
  render_record_weight parakeet-tdt-0.6b-v3-int8 8f23f0c03c8761650bdb5b40aaf3e40d2c15f1ce CC-BY-4.0 \
    https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx "$models/parakeet-tdt-0.6b-v3/encoder-model.int8.onnx"

  # Their licence texts and notes go beside them in render_cpu.sh's licence loop (images/licenses/<name>/).
  chmod -R a+rX "$models/opencv-zoo/object_tracking_vittrack" "$models/lama" "$models/pp-ocrv5" "$models/doctr" "$models/rf-detr" \
    "$models/video-depth-anything-small" "$models/spkrec-ecapa-voxceleb" "$models/parakeet-tdt-0.6b-v3"
}

wave2_python_media_check() {
  echo "== wave two, python_media: one offline task per tool, as uid 1000"
  local dir=/tmp/lightcheck/wave2-python_media tool
  mkdir -p "$dir" && chmod 777 "$dir"
  # Fixtures: the light set's speech sample (whisper.cpp's jfk.wav, 16 kHz) and 22 testsrc2 frames, 640x480 RGB.
  # The measurement ran silero-vad, SpeechBrain and Parakeet on 15 s of a LibriVox reading, not on jfk.wav (11 s);
  # the asserts below are loose enough for either, but this pairing is first run by the image build.
  [ -s /tmp/lightcheck/speech.wav ] || render_fail "python_media checks: /tmp/lightcheck/speech.wav is missing"
  ffmpeg -y -v error -f lavfi -i "testsrc2=s=640x480:r=24" -frames:v 22 -pix_fmt rgb24 -f rawvideo "$dir/frames.rgb"
  cat > "$dir/check.py" <<'PY'
"""Wave two, python_media: the measurement's task for one tool, cut to its assertions. argv: TOOL DIR. One JSON line."""
import importlib.metadata as md
import importlib.util
import json
import os
import sys

tool, work = sys.argv[1], sys.argv[2]
M = "/opt/tools/models"
SPEECH = "/tmp/lightcheck/speech.wav"


def speech():
    import soundfile as sf
    x, sr = sf.read(SPEECH, dtype="float32")
    assert sr == 16000 and x.ndim == 1, (sr, x.shape)
    return x, sr


def frames(n=22):
    import numpy as np
    return np.fromfile(os.path.join(work, "frames.rgb"), dtype=np.uint8).reshape(n, 480, 640, 3)


def pyloudnorm():
    import numpy as np
    import pyloudnorm as pyln
    sr = 48000
    meter = pyln.Meter(sr)
    t = np.arange(sr * 3) / sr
    sine = meter.integrated_loudness(0.1 * np.sin(2 * np.pi * 1000 * t))
    clicks = meter.integrated_loudness(np.sin(2 * np.pi * 1000 * t) * ((t % 0.5) < 0.03))
    assert -24 < sine < -22 and np.isfinite(clicks) and -60 < clicks < 0, (sine, clicks)   # measured: sine -23.06 LUFS
    return {"version": md.version("pyloudnorm"), "sine_lufs": round(float(sine), 2)}


def uharfbuzz():
    import uharfbuzz as hb

    def shape(font, text, feats):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, feats)
        return buf.glyph_infos, buf.glyph_positions

    font = lambda path: hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    latin = font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    infos, pos = shape(latin, "office affine ffi: The quick brown fox, 2026.", {"liga": True, "kern": True})
    assert infos and sum(p.x_advance for p in pos) > 0
    lig, nolig = len(shape(latin, "office", {"liga": True})[0]), len(shape(latin, "office", {"liga": False})[0])
    assert lig < nolig, (lig, nolig)   # measured 4 glyphs with liga, 6 without
    arabic = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
    if os.path.exists(arabic):
        assert shape(font(arabic), "مرحبا بالعالم", {})[0]
    return {"version": md.version("uharfbuzz"), "harfbuzz": getattr(hb, "version_string", lambda: "?")(),
            "office_glyphs": [nolig, lig]}


def pretty_midi_check():
    import pretty_midi
    pm = pretty_midi.PrettyMIDI(initial_tempo=120)
    piano = pretty_midi.Instrument(program=0)
    for i in range(2000):
        piano.notes.append(pretty_midi.Note(velocity=90, pitch=48 + (i * 7) % 36, start=i * 0.25, end=i * 0.25 + 0.2))
    pm.instruments.append(piano)
    path = os.path.join(work, "notes.mid")
    pm.write(path)
    back = pretty_midi.PrettyMIDI(path)
    roll = back.get_piano_roll(fs=50)
    os.remove(path)
    assert len(back.instruments[0].notes) == 2000, len(back.instruments[0].notes)
    assert not os.path.exists(os.path.join(os.path.dirname(pretty_midi.__file__), "TimGM6mb.sf2")), "TimGM6mb.sf2 is back"
    assert importlib.util.find_spec("fluidsynth") is None, "pyfluidsynth is importable"
    return {"version": md.version("pretty-midi"), "notes": 2000, "roll": list(roll.shape)}


def silero_vad():
    import numpy as np
    import torch
    from silero_vad import get_speech_timestamps, load_silero_vad
    x, sr = speech()
    pad = np.zeros(sr * 2, np.float32)
    wav = torch.from_numpy(np.concatenate([pad, x, pad]))
    out = {}
    for key, onnx in (("jit", False), ("onnx", True)):
        model = load_silero_vad(onnx=onnx)
        ts = get_speech_timestamps(wav, model, sampling_rate=sr, return_seconds=True)
        quiet = get_speech_timestamps(torch.zeros(sr * 3), model, sampling_rate=sr)
        assert ts and ts[0]["start"] >= 1.5 and not quiet, (key, ts[:1], len(quiet))   # 2 s of silence lead
        out[key] = {"segments": len(ts), "first_start_s": ts[0]["start"]}
    return {"version": md.version("silero-vad"), **out}


def vittrack():
    import cv2
    import numpy as np
    rng = np.random.default_rng(3)
    W, H, N, S = 320, 240, 60, 40
    params = cv2.TrackerVit_Params() if hasattr(cv2, "TrackerVit_Params") else cv2.TrackerVit.Params()
    params.net = f"{M}/opencv-zoo/object_tracking_vittrack/object_tracking_vittrack_2023sep.onnx"
    tracker = cv2.TrackerVit_create(params) if hasattr(cv2, "TrackerVit_create") else cv2.TrackerVit.create(params)
    box = None
    for i in range(N):
        f = rng.integers(0, 90, size=(H, W, 3), dtype=np.uint8)
        x, y = 40 + 3 * i, 60 + i
        cv2.rectangle(f, (x, y), (x + S, y + S), (255, 255, 255), -1)
        if i == 0:
            tracker.init(f, (40, 60, S, S))
        else:
            _, box = tracker.update(f)
    err = float(np.hypot(box[0] + box[2] / 2 - (x + S / 2), box[1] + box[3] / 2 - (y + S / 2)))
    assert err <= 12, f"VitTrack ended {err:.1f} px from the square's centre"   # measured 0.71 px
    return {"opencv": cv2.__version__, "error_px": round(err, 2)}


def lama():
    import numpy as np
    import onnxruntime as ort
    sess = ort.InferenceSession(f"{M}/lama/lama_fp32.onnx", providers=["CPUExecutionProvider"])
    yy, xx = np.mgrid[0:512, 0:512]
    image = np.repeat(((((yy // 32 + xx // 32) % 2) * 0.8 + 0.1).astype(np.float32))[None, None], 3, axis=1)
    mask = np.zeros((1, 1, 512, 512), np.float32)
    mask[..., 224:288] = 1.0
    feeds = {i.name: mask if "mask" in i.name.lower() else image for i in sess.get_inputs()}
    out = sess.run(None, feeds)[0]
    assert tuple(out.shape) == (1, 3, 512, 512) and np.isfinite(out).all(), out.shape
    return {"onnxruntime": ort.__version__, "inputs": sorted(feeds), "out": list(out.shape)}


def rapidocr():
    import numpy as np
    import rapidocr as pkg
    from PIL import Image, ImageDraw, ImageFont
    from rapidocr import RapidOCR
    shipped = os.path.join(os.path.dirname(pkg.__file__), "models")
    before = sorted(os.listdir(shipped))
    img = Image.new("RGB", (1920, 1080), "white")
    d = ImageDraw.Draw(img)
    d.text((120, 160), "HELLO 2026", fill="black", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 110))
    d.text((120, 420), "RENDER ENGINE OCR TEST", fill=(20, 20, 90), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 72))
    read = {}
    for key in ("ch", "en"):
        params = {"Global.log_level": "warning", "Det.model_path": f"{M}/pp-ocrv5/ch_PP-OCRv5_det_mobile.onnx",
                  "Cls.model_path": os.path.join(shipped, "ch_ppocr_mobile_v2.0_cls_mobile.onnx"),
                  "Rec.model_path": f"{M}/pp-ocrv5/{key}_PP-OCRv5_rec_mobile.onnx"}
        try:   # as the measurement: name the version and type where this rapidocr exports them
            from rapidocr import ModelType, OCRVersion
            params.update({"Det.ocr_version": OCRVersion.PPOCRV5, "Rec.ocr_version": OCRVersion.PPOCRV5,
                           "Det.model_type": ModelType.MOBILE, "Rec.model_type": ModelType.MOBILE})
        except ImportError:
            pass
        eng = RapidOCR(params=params)
        read[key] = [str(t) for t in (eng(np.asarray(img)).txts or [])]
        joined = " ".join(read[key]).upper().replace(" ", "")
        assert "HELLO" in joined and "2026" in joined and "RENDER" in joined, (key, read[key])
    assert sorted(os.listdir(shipped)) == before, "rapidocr wrote into its package models folder"
    return {"version": md.version("rapidocr"), "read": read}


def doctr():
    os.environ["DOCTR_CACHE_DIR"] = f"{M}/doctr"
    os.environ["DOCTR_MULTIPROCESSING_DISABLE"] = "TRUE"
    import numpy as np
    import torch
    from doctr.models import ocr_predictor
    from PIL import Image, ImageDraw, ImageFont
    torch.set_num_threads(os.cpu_count() or 1)
    page = Image.new("RGB", (1920, 1080), "white")
    d = ImageDraw.Draw(page)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 64)
    for i, line in enumerate(["RENDER ENGINE 2026", "Measured on synthetic pages only", "Frame 0042 at 24 fps"]):
        d.text((140, 200 + i * 220), line, fill="black", font=font)
    out = {}
    for key, det, reco in (("default", "fast_base", "crnn_vgg16_bn"), ("light", "db_mobilenet_v3_large", "crnn_mobilenet_v3_small")):
        r = ocr_predictor(det_arch=det, reco_arch=reco, pretrained=True)([np.asarray(page)])
        words = [w.value for b in r.pages[0].blocks for ln in b.lines for w in ln.words]
        got = " ".join(words).upper()
        assert "RENDER" in got and "2026" in got, (key, words)
        out[key] = len(words)
    return {"version": md.version("python-doctr"), "words": out}


def rf_detr():
    import numpy as np
    import torch
    from PIL import Image, ImageDraw
    from rfdetr import RFDETRSegSmall, RFDETRSmall
    assert importlib.util.find_spec("rfdetr_plus") is None, "rfdetr_plus (PML-1.0) is importable"
    torch.set_num_threads(os.cpu_count() or 1)
    rng = np.random.default_rng(5)
    im = Image.fromarray(rng.integers(0, 60, (480, 640, 3), dtype=np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(6):
        x, y = int(rng.integers(20, 540)), int(rng.integers(20, 380))
        d.rectangle((x, y, x + 80, y + 60), fill=tuple(int(v) for v in rng.integers(80, 255, 3)))
    d.ellipse((260, 160, 420, 320), fill=(200, 40, 40))
    out = {}
    for key, cls, f in (("small", RFDETRSmall, "rf-detr-small.pth"), ("seg_small", RFDETRSegSmall, "rf-detr-seg-small.pt")):
        det = cls(pretrain_weights=f"{M}/rf-detr/{f}").predict(im, threshold=0.3)
        xyxy = np.asarray(det.xyxy)
        assert xyxy.ndim == 2 and xyxy.shape[1] == 4 and np.isfinite(xyxy).all(), (key, xyxy.shape)
        mask = getattr(det, "mask", None)
        if key == "seg_small" and len(xyxy):
            assert mask is not None and list(np.asarray(mask).shape[1:]) == [480, 640], np.asarray(mask).shape
        out[key] = int(len(xyxy))
    return {"version": md.version("rfdetr"), "boxes": out}


def video_depth_anything():
    import numpy as np
    import torch
    src = f"{M}/video-depth-anything-small/src"
    sys.path.insert(0, src)
    from video_depth_anything.video_depth import VideoDepthAnything
    torch.set_num_threads(os.cpu_count() or 1)
    model = VideoDepthAnything(encoder="vits", features=64, out_channels=[48, 96, 192, 384])
    model.load_state_dict(torch.load(f"{M}/video-depth-anything-small/video_depth_anything_vits.pth", map_location="cpu",
                                     weights_only=True), strict=True)
    model.eval()
    with torch.inference_mode():
        depths, _ = model.infer_video_depth(frames(), 24, input_size=280, device="cpu", fp32=True)
    d = np.asarray(depths)
    assert d.shape == (22, 480, 640) and np.isfinite(d).all() and float(d.std()) > 0, (d.shape, float(d.std()))
    assert "easydict" not in sys.modules or sys.modules["easydict"].__file__.startswith(src), "the LGPL easydict loaded"
    return {"depth": list(d.shape), "range": [round(float(d.min()), 3), round(float(d.max()), 3)]}


def speechbrain_ecapa():
    import shutil
    import numpy as np
    import torch
    from speechbrain.inference.speaker import EncoderClassifier
    src, save = f"{M}/spkrec-ecapa-voxceleb", os.path.join(work, "sb")
    clf = EncoderClassifier.from_hparams(source=src, savedir=save, run_opts={"device": "cpu"}, overrides={"pretrained_path": src})
    x, _ = speech()
    half = len(x) // 2
    enc = lambda a: clf.encode_batch(torch.from_numpy(np.ascontiguousarray(a))[None]).flatten()
    a, b = enc(x[:half]), enc(x[half:])
    noise = enc(np.random.default_rng(1).normal(0, 0.05, half).astype(np.float32))
    cos = torch.nn.functional.cosine_similarity
    closer = bool(cos(a, b, dim=0) > cos(a, noise, dim=0))
    shutil.rmtree(save, ignore_errors=True)
    assert closer and a.shape[-1] == 192, "the reading's two halves are not closer to each other than to noise"
    return {"version": md.version("speechbrain"), "dim": int(a.shape[-1]), "halves_closer_than_noise": closer}


def parakeet():
    import onnx_asr
    x, sr = speech()
    model = onnx_asr.load_model("nemo-parakeet-tdt-0.6b-v3", f"{M}/parakeet-tdt-0.6b-v3", quantization="int8")
    words = len(str(model.recognize(x, sample_rate=sr)).split())
    ts = list(model.with_timestamps().recognize(x, sample_rate=sr).timestamps or [])
    secs = len(x) / sr
    assert words >= 10, f"{words} words from {secs:.0f} s of speech"
    assert ts and all(q >= p for p, q in zip(ts, ts[1:])) and all(0 <= v <= secs + 0.5 for v in ts), "timestamps"
    return {"version": md.version("onnx-asr"), "words": words}   # no transcript kept


CHECKS = {"pyloudnorm": pyloudnorm, "uharfbuzz": uharfbuzz, "pretty-midi": pretty_midi_check, "silero-vad": silero_vad,
          "vittrack": vittrack, "lama-onnx": lama, "rapidocr-ppocrv5": rapidocr, "doctr": doctr, "rf-detr": rf_detr,
          "video-depth-anything-small": video_depth_anything, "speechbrain-ecapa": speechbrain_ecapa,
          "parakeet-tdt-0.6b-v3": parakeet}
print(json.dumps({"wave2": "python_media", "tool": tool, **CHECKS[tool]()}), flush=True)
PY
  chmod a+r "$dir/check.py" "$dir/frames.rgb"
  # One process per tool, so one tool's memory never counts against the next.
  light_run w2-pyloudnorm "/opt/tools/venv/bin/python -I $dir/check.py pyloudnorm $dir"
  light_run w2-vittrack "/opt/tools/venv/bin/python -I $dir/check.py vittrack $dir"
  light_run w2-uharfbuzz "/opt/tools/gfx/bin/python -I $dir/check.py uharfbuzz $dir"
  for tool in pretty-midi silero-vad lama-onnx rapidocr-ppocrv5 doctr rf-detr video-depth-anything-small speechbrain-ecapa \
              parakeet-tdt-0.6b-v3; do
    light_run "w2-$tool" "/opt/tools/ml/bin/python -I $dir/check.py $tool $dir"
  done
}
