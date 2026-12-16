#!/usr/bin/env bash
# sandbox.run {runtime: bash, entry: qc_deliver.sh, argv: [<master.mkv>, <delivered file>, <start_s>, <dur_s>]}
# Send one call with items, one 10 s window each (argv start 0, 10, 20, ...), so each window runs on its own machine.
# Writes out/qc_<start>.json: frames counted in both files for the window, VMAF mean, minimum and 1st percentile
# (libvmaf's vmaf tool, light set: /opt/tools/bin/vmaf; the image's FFmpeg has no libvmaf filter).
set -euo pipefail
master="$1"; delivered="$2"; start="$3"; dur="$4"; mkdir -p out work
count() { ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$1"; }
if [ "$start" = "0" ]; then
  echo "{\"master_frames\": $(count "$master"), \"delivered_frames\": $(count "$delivered")}" > out/frame_count.json
fi
size=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$master")
for f in master delivered; do
  src="$master"; [ "$f" = delivered ] && src="$delivered"
  ffmpeg -v error -y -ss "$start" -t "$dur" -i "$src" -vf "scale=${size%x*}:${size#*x}:flags=bicubic,format=yuv420p" \
    -f yuv4mpegpipe "work/$f.y4m"
done
if [ -x /opt/tools/bin/vmaf ]; then
  /opt/tools/bin/vmaf --reference work/master.y4m --distorted work/delivered.y4m --json --output work/vmaf.json --threads 16 >/dev/null
  jq --arg s "$start" '[.frames[].metrics.vmaf] | sort as $v | {start_s: ($s|tonumber), frames: ($v|length),
     mean: ($v | add / length), min: $v[0], p1: $v[($v | length) * 0.01 | floor]}' work/vmaf.json > "out/qc_${start}.json"
else
  echo "{\"start_s\": $start, \"vmaf\": \"not_measured: no vmaf tool on this host\"}" > "out/qc_${start}.json"
fi
cat out/qc_"${start}".json
rm -rf work
