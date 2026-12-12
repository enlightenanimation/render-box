#!/bin/bash
# assemble.sh <best.mp4> <speed> <sound.wav>: a 2x2 grid of the four 6 s routes (clay, A / C, B), then the best
# route full frame from its own source, slowed or sped by <speed> to 6 s; each half padded then cut to exactly 144 frames; 1920x1080, 24 fps, H.264 + AAC.
set -e
mkdir -p out
BEST=$1; SPEED=$2; SND=$3
if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q ' libx264 '; then V=(-c:v libx264 -crf 16 -preset slow); else V=(-c:v libopenh264 -b:v 16M); fi
echo "encoder ${V[1]}"
ffmpeg -hide_banner -v error -y -i conf_clay.mp4 -i conf_a.mp4 -i conf_c.mp4 -i conf_b.mp4 -i "$BEST" -i "$SND" \
  -filter_complex "[0:v]scale=960:540,setsar=1[v0];[1:v]scale=960:540,setsar=1[v1];[2:v]scale=960:540,setsar=1[v2];[3:v]scale=960:540,setsar=1[v3];[v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0,fps=24,format=yuv420p,tpad=stop_mode=clone:stop=2,trim=end_frame=144,setpts=PTS-STARTPTS[g];[4:v]setpts=PTS*${SPEED},fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop=2,trim=end_frame=144,setpts=PTS-STARTPTS[f];[g][f]concat=n=2:v=1:a=0[v];[5:a]atrim=0:6,asetpts=PTS-STARTPTS,asplit=2[a1][a2];[a1][a2]concat=n=2:v=0:a=1[a]" \
  -map "[v]" -map "[a]" "${V[@]}" -r 24 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/film.mp4
ffmpeg -hide_banner -v error -y -ss 3 -i out/film.mp4 -frames:v 1 -q:v 3 out/grid_still.jpg
ffmpeg -hide_banner -v error -y -ss 11.5 -i out/film.mp4 -frames:v 1 -q:v 3 out/best_still.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate:format=duration -of compact out/film.mp4
