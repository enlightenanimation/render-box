#!/bin/bash
# sandbox.run {runtime: bash, entry: cut.sh} with inputs clay.mp4, driven.mp4, words.mp4:
# three 6 s parts with hard cuts (clay performance, driven take, words-only take) at 1920x1080 24 fps,
# over a quiet wind-and-hum bed made here from noise and two sine tones (the takes' own sound is dropped).
set -e
mkdir -p out
V="trim=0:6,setpts=PTS-STARTPTS,fps=24,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p"
ffmpeg -v error -y -i clay.mp4 -i driven.mp4 -i words.mp4 \
  -f lavfi -i "anoisesrc=color=brown:amplitude=0.5:seed=7:sample_rate=48000:duration=18" \
  -f lavfi -i "sine=frequency=110:sample_rate=48000:duration=18" \
  -f lavfi -i "sine=frequency=164.81:sample_rate=48000:duration=18" \
  -filter_complex "[0:v]$V[a];[1:v]$V[b];[2:v]$V[c];[a][b][c]concat=n=3:v=1:a=0[v];\
[3:a]lowpass=f=500,highpass=f=60,volume=0.6,tremolo=f=0.15:d=0.5[n];\
[4:a]volume=0.05[s1];[5:a]volume=0.035[s2];\
[n][s1][s2]amix=inputs=3:normalize=0,afade=t=in:d=0.8,afade=t=out:st=16.8:d=1.2,loudnorm=I=-23:TP=-2,aformat=sample_rates=48000:channel_layouts=stereo[aud]" \
  -map "[v]" -map "[aud]" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -r 24 \
  -c:a aac -b:a 192k -ar 48000 -t 18 -movflags +faststart out/film.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels:format=duration -of compact out/film.mp4
ls -la out
