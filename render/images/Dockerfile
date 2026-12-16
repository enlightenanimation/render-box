# The open render image, linux/amd64 and linux/arm64: Render Box (the engine and its tools), built by the same recipe as the hosted
# render-cpu-film image (images/render_cpu.sh) with the open flavour (images/carries/open.env). Anyone starts it with
# one line:
#
#   docker run --rm -p 8080:8080 --shm-size=2g -v render-data:/data -w /opt/render <image> python3 -m render.serve
#
# The build context is the engine folder alone, execution/video/render/; images/Dockerfile.dockerignore leaves out
# the files that are not part of the published engine (our bake, its manifest, the film harness's agent script, the
# hosted carry and live/):
#
#   DOCKER_BUILDKIT=1 docker build -f images/Dockerfile -t <private registry>/<name>:<tag> .
#
# That builds for the builder's own architecture. Build each architecture on a machine of that architecture (CI does:
# ci/doors.yml); `docker buildx build --platform linux/amd64,linux/arm64` on one machine emulates the other and is far slower.
#
# The image carries no film pack, no key and none of
# our deployment's names; nothing non-commercial, AGPL or company-licensed (images/open/MANIFEST.json): no GSAP and no
# H.264 or HEVC encoder (OpenH264 is a download the person runs: enable-openh264). Blender is installed on first use
# into the data volume (/opt/render/blender.sh).
# Written for BuildKit and the classic builder alike: no heredocs and no RUN --mount here.

ARG UBUNTU=ubuntu:24.04
ARG DEBIAN=debian:trixie-slim
# The rows made once per key (common.sh's RENDER_STAGES): FFmpeg, whisper.cpp, MVE with texrecon, AliceVision's
# trimmed release (amd64 only), Surge XT's surgepy, one ARG, FROM and COPY each. By default none, and the recipe makes every row itself.
# A builder that keeps stages (images/Dockerfile.stage) names each one by its key, as the render-box door does:
# --build-arg RENDER_STAGE_FFMPEG=<registry>/<repository>:ffmpeg-<render_stage_key ffmpeg>.
ARG RENDER_STAGE_FFMPEG=stage-none
ARG RENDER_STAGE_WHISPER=stage-none
ARG RENDER_STAGE_MVE=stage-none
ARG RENDER_STAGE_ALICEVISION=stage-none
ARG RENDER_STAGE_SURGE=stage-none

# ---- stages: an empty one by default, else the prebuilt rows named above -----------------------------------------------
FROM ${DEBIAN} AS stage-none
RUN mkdir /stage
FROM ${RENDER_STAGE_FFMPEG} AS stage-ffmpeg
FROM ${RENDER_STAGE_WHISPER} AS stage-whisper
FROM ${RENDER_STAGE_MVE} AS stage-mve
FROM ${RENDER_STAGE_ALICEVISION} AS stage-alicevision
FROM ${RENDER_STAGE_SURGE} AS stage-surge

# ---- chromium: Debian 13's chromium-headless-shell and its libraries at /opt/tools/chromium, on a stub libopenh264 ----
FROM ${DEBIAN} AS chromium
# BuildKit sets TARGETARCH (amd64 or arm64); the classic builder leaves it empty and the recipe reads uname instead.
ARG TARGETARCH
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
COPY images/open/chromium.sh images/open/chrome-headless-shell images/open/noopenh264.c /build/
RUN RENDER_ARCH="${TARGETARCH}" bash /build/chromium.sh && rm -rf /build

# ---- the image: render_cpu.sh's open flavour over the staged Chrome ---------------------------------------------------
FROM ${UBUNTU}
ARG TARGETARCH
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
COPY --from=chromium /opt/tools/chromium /opt/tools/chromium
# Each stage's tar and its key, in /root/stages: the recipe unpacks one only at the key it computes (common.sh).
COPY --from=stage-ffmpeg /stage/ /root/stages/
COPY --from=stage-whisper /stage/ /root/stages/
COPY --from=stage-mve /stage/ /root/stages/
COPY --from=stage-alicevision /stage/ /root/stages/
COPY --from=stage-surge /stage/ /root/stages/
# What bake.py uploads to /root for the hosted flavour, from this folder: the recipe, its flavour, the open manifest,
# Blender's first-use script, the worker's three files, and the published engine package.
COPY images/common.sh images/render_cpu.sh images/open/blender.sh images/open/codecs.sh images/open/ffmpeg-select /root/
COPY images/carries/open.env /root/carries.env
COPY images/open/MANIFEST.json /root/MANIFEST.json
COPY worker/worker_launch.sh worker/render_worker.py worker/session_server.py /root/
COPY . /root/render
# Each line the recipe prints carries the build's clock (UTC), so a slow build shows which rows took the time; pipefail
# (the SHELL above) keeps the recipe's own exit status.
RUN RENDER_ARCH="${TARGETARCH}" bash /root/render_cpu.sh 2>&1 | while IFS= read -r line; do printf '%(%H:%M:%S)T %s\n' -1 "$line"; done \
    && rm -rf /root/*
# The data volume is the engine's (root's) alone: passable so each op reaches its own machine folder and the tools
# installed under /data/.engine by name, never listable; the engine keeps its key, keys file, staging, worlds and
# ledger private inside it (local.py). A new named volume takes this mode.
RUN mkdir -p /data && chown root:root /data && chmod 0711 /data
ENV RENDER_DATA=/data RENDER_BIND=0.0.0.0
VOLUME ["/data"]
WORKDIR /opt/render
EXPOSE 8080
CMD ["python3", "-m", "render.serve"]
