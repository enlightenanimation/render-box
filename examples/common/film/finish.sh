#!/usr/bin/env bash
# finish.sh <name> <frames> <stills a,b,...>: the pieces in in/ and in/mix.wav become the film, its 720 copy and a sheet.
# A little glow off the highlights, a soft vignette, fine grain, a fade at the end; H.264 where this ffmpeg has libx264,
# VP9 where it does not (the open image).
set -euo pipefail
name=$1; frames=$2; pick=""
for n in ${3//,/ }; do pick="$pick+eq(n,$n)"; done
mkdir -p out
ls in/part_*.mkv | sort | sed "s#^#file '#;s#\$#'#" > list.txt
seconds=$(awk -v f="$frames" 'BEGIN{printf "%.6f", f/24}'); fade=$(awk -v f="$frames" 'BEGIN{printf "%.6f", f/24-0.42}')
if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q ' libx264 '; then
  kind=mp4; audio=(-c:a aac -b:a 320k); tail=(-movflags +faststart)
  video() { echo "-c:v libx264 -preset slow -crf $1 -profile:v high -bf 2"; }
else
  kind=webm; audio=(-c:a libopus -b:a 256k); tail=()
  video() { echo "-c:v libvpx-vp9 -b:v 0 -crf $(($1 + 8)) -row-mt 1 -cpu-used 3"; }
fi
tags="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i in/mix.wav -filter_complex "
[0:v]scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv,format=gbrp,split[a][b];
[b]curves=all='0/0 0.72/0 1/0.9',gblur=sigma=22[g];
[a][g]blend=all_mode=screen:all_opacity=0.26,vignette=angle=PI/12,noise=alls=3:allf=t,
scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,fade=t=out:st=$fade:d=0.4[v]" \
  -map '[v]' -map 1:a -af "alimiter=limit=0.9:level=false" -r 24 -frames:v "$frames" -t "$seconds" $(video 16) $tags "${audio[@]}" ${tail[@]+"${tail[@]}"} "out/$name.$kind"
ffmpeg -v error -y -i "out/$name.$kind" -vf "select='${pick#+}',scale=960:-2,tile=3x4:margin=12:padding=12:color=black" -frames:v 1 -q:v 2 "out/$name-sheet.jpg"
ffmpeg -v error -y -i "out/$name.$kind" -vf "scale=1280:-2" $(video 21) -pix_fmt yuv420p $tags "${audio[@]}" ${tail[@]+"${tail[@]}"} "out/$name-720.$kind"
ls -l out
