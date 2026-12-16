#!/bin/bash
# cut.sh <sheet frames>: shots/s01.mkv .. s24.mkv and mix.wav -> out/last-train-nyc.mp4 and out/frame-sheet.jpg.
# <sheet frames> is a comma list of 24 frame indices, one inside each shot, for the frame sheet.
set -e
mkdir -p out
IFS=',' read -r -a pick <<< "$1"
: > list.txt
i=0
for f in $(ls shots/s*.mkv | sort); do
  echo "file '$f'" >> list.txt
  ffmpeg -v error -y -i "$f" -vf "select=eq(n\,${pick[$i]}),scale=480:270" -frames:v 1 "$(printf 'sheet_%02d.png' $i)"
  i=$((i+1))
done
echo "shots: $i"
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -crf 17 -preset slow \
  -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart out/last-train-nyc.mp4
ffmpeg -v error -y -framerate 1 -start_number 0 -i sheet_%02d.png -vf "tile=6x4:padding=6:margin=6:color=0x101010" \
  -frames:v 1 -q:v 3 out/frame-sheet.jpg
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,nb_frames -of compact out/last-train-nyc.mp4
ls -la out
