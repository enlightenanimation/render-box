#!/bin/bash
# sandbox.run {runtime: bash, entry: encode_clay.sh} with frame_0001.png ... frame_0144.png:
# the clay frames to out/clay.mp4 (H.264, 24 fps, no sound) and out/clay_still_*.jpg for the page.
set -e
mkdir -p out
ENC=$(ffmpeg -hide_banner -encoders 2>/dev/null | awk '/libx264 |libopenh264 /{print $2; exit}')
echo "encoder: ${ENC:-none}"
if [ "$ENC" = "libx264" ]; then V="-c:v libx264 -crf 16 -preset slow"; else V="-c:v ${ENC:-libopenh264} -b:v 8M"; fi
ffmpeg -v error -y -framerate 24 -i frame_%04d.png $V -pix_fmt yuv420p -movflags +faststart out/clay.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration -of compact out/clay.mp4
ls -la out
