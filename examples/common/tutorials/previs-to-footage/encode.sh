#!/bin/bash
# encode.sh <name>: frames/frame_%04d.png (24 fps, from 1) -> out/<name>.mp4, H.264, no sound
set -e
mkdir -p out
ffmpeg -hide_banner -encoders 2>/dev/null | grep -E ' (libx264|libopenh264|libsvtav1) ' || true
if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q ' libx264 '; then
  V=(-c:v libx264 -crf 14 -preset slow)
else
  V=(-c:v libopenh264 -b:v 12M)
fi
ffmpeg -hide_banner -v error -y -framerate 24 -start_number 1 -i frames/frame_%04d.png -an "${V[@]}" -pix_fmt yuv420p -movflags +faststart "out/$1.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration -of compact "out/$1.mp4"
