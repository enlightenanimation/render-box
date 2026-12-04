#!/usr/bin/env bash
# sandbox.run {runtime: bash, entry: mix.sh, argv: [<target_lufs>, <music_duck_threshold>]} with the four stems as
# inputs stems/dialogue.wav, stems/music.wav, stems/effects.wav, stems/ambience.wav (48 kHz, equal length). The
# dialogue stem already carries each scene's room (afir per take, when the stem was built), so no room is added here.
# Runs ffmpeg from PATH, so the ffmpeg.run allowlist does not apply.
# Writes out/stems/<stem>.wav (post-fader, the same gain the master got), out/master.wav (48 kHz float stereo) and
# out/master.ebur128.txt. Starting values: change one number per pass and re-run the mix gate after each.
set -euo pipefail
target="${1:--16}"; duck="${2:-0.05}"; mkdir -p out/stems out/work
w=out/work

# 1. Per stem: dialogue high-passed at 80 Hz; music carved at 2.5 kHz under the voice and high-passed at 40 Hz;
#    ambience high-passed at 30 Hz. Gentle filters only (2 poles), never brick walls.
ffmpeg -v error -y -i stems/dialogue.wav -af "highpass=f=80:poles=2" -c:a pcm_f32le "$w/dialogue.wav"
ffmpeg -v error -y -i stems/music.wav -af "highpass=f=40:poles=2,equalizer=f=2500:t=q:w=0.7:g=-3" -c:a pcm_f32le "$w/music_eq.wav"
ffmpeg -v error -y -i stems/ambience.wav -af "highpass=f=30:poles=2" -c:a pcm_f32le "$w/ambience_hp.wav"
cp stems/effects.wav "$w/effects.wav"

# 2. Duck music and ambience under dialogue (the dialogue stem is the sidechain key).
for bed in music_eq ambience_hp; do
  ffmpeg -v error -y -i "$w/$bed.wav" -i "$w/dialogue.wav" -filter_complex \
    "[0:a][1:a]sidechaincompress=threshold=${duck}:ratio=4:attack=10:release=400:makeup=1" \
    -c:a pcm_f32le "$w/${bed%%_*}.wav"
done

# 3. Measure the raw sum, then one linear gain for every stem so the stems still add up to the master.
sum() { ffmpeg -v error -y -i "$1/dialogue.wav" -i "$1/music.wav" -i "$1/effects.wav" -i "$1/ambience.wav" \
  -filter_complex "amix=inputs=4:normalize=0${2:-}" -c:a pcm_f32le "$3"; }
sum "$w" "" "$w/sum.wav"
measured=$(ffmpeg -hide_banner -nostats -i "$w/sum.wav" -af ebur128 -f null - 2>&1 | awk '/Integrated loudness/{f=1} f&&/I:/{print $2; exit}')
gain=$(awk -v t="$target" -v m="$measured" 'BEGIN{printf "%.2f", t-m}')
echo "raw sum ${measured} LUFS, gain ${gain} dB"
for s in dialogue music effects ambience; do
  ffmpeg -v error -y -i "$w/$s.wav" -af "volume=${gain}dB" -c:a pcm_f32le "out/stems/$s.wav"
done

# 4. Master: the gained stems summed, then a limiter at -2 dBFS sample peak (true peak lands near -1.5 dBTP).
#    level=disabled stops alimiter from raising the whole mix to its ceiling.
sum out/stems ",alimiter=limit=0.794:attack=5:release=50:level=disabled" out/master.wav
ffmpeg -hide_banner -nostats -i out/master.wav -af ebur128=peak=true -f null - 2> out/master.ebur128.txt
tail -n 16 out/master.ebur128.txt
rm -rf "$w"
