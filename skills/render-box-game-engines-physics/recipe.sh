#!/bin/bash
# Render a Godot project to PNG frames and encode them. Usage: recipe.sh <frames> <fps>   (project inputs under proj/)
# Run as sandbox.run {runtime: "bash", entry: "recipe.sh", argv: ["120", "30"]} on the open image.
set -euo pipefail
frames="$1"; fps="$2"
mkdir -p out frames
# why: the first run of a project needs its resources imported or it draws nothing
godot --headless --path proj --import || true  # why: the import may exit non-zero yet still write .godot
test -d proj/.godot
# why: an absolute movie path, because Godot reads a relative one against the project folder
xvfb-run -a -s "-screen 0 1280x720x24" godot --path proj --rendering-driver opengl3 --resolution 1280x720 \
  --write-movie "$PWD/frames/f.png" --fixed-fps "$fps" --quit-after "$frames"
ffmpeg -v error -framerate "$fps" -pattern_type glob -i 'frames/f*.png' -c:v libvpx-vp9 -pix_fmt yuv420p out/film.webm
cp frames/*.wav out/ 2>/dev/null || true
ls frames/*.png | wc -l > out/frame_count.txt
