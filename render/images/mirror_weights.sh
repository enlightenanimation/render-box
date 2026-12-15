#!/usr/bin/env bash
# The weights mirror step of the GPU image bake, on the builder (live/build_gce_image.sh, after render_ml.sh passed):
#   sudo bash mirror_weights.sh <folder with mirror_weights.py, weightsets.py and weights/*.json> gs://<bucket>/<container>
# Every file of every on-demand weight set goes from its publisher into the engine's weights store, checked by size
# and sha256 (mirror_weights.py); what the store already holds is skipped, so a later bake fetches nothing. One file
# at a time passes through /var/tmp on this builder and is deleted; nothing is written into the image. The builder
# writes the store as its own service account (RENDER_WEIGHTS_BUILDER_ACCOUNT), through gcloud. Exit 1 when a file
# is not the manifest's, a publisher does not answer or the store refuses; the last line is mirror_weights.py's report.
set -Eeuo pipefail
SET="${1:?the folder with mirror_weights.py, weightsets.py and weights/}"
DEST="${2:?the weights store, gs://<bucket>/<container>}"
command -v gcloud >/dev/null || { echo "FAIL this builder has no gcloud command; the mirror step writes the store with it" >&2; exit 1; }
SCRATCH=/var/tmp/weights-mirror
# gcloud on Ubuntu is a snap, which runs only under its AppArmor profile. A GPU bake grows from the proven CPU image,
# whose boot trim masked snapd.apparmor.service, so its profiles are not loaded and every gcloud call fails ("missing
# profile snap.google-cloud-cli.gcloud"). The step loads them for its own run and leaves the unit as it found it.
REMASK=0
if [ "$(systemctl is-enabled snapd.apparmor.service 2>/dev/null)" = masked ]; then
  REMASK=1
  systemctl unmask snapd.apparmor.service >/dev/null
  systemctl start snapd.apparmor.service || { echo "FAIL snapd.apparmor would not start: gcloud (a snap) cannot run" >&2; exit 1; }
fi
trap 'rm -rf "$SCRATCH"; [ "$REMASK" = 0 ] || { systemctl stop snapd.apparmor.service; systemctl mask snapd.apparmor.service; } >/dev/null 2>&1 || true' EXIT
rm -rf "$SCRATCH"; mkdir -p "$SCRATCH"
python3 -I "$SET/mirror_weights.py" --manifests "$SET/weights" --dest "$DEST" --scratch "$SCRATCH"
