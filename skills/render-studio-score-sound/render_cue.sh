#!/usr/bin/env bash
# sandbox.run {runtime: bash, entry: render_cue.sh, argv: [<cue>.mid, <length_s>]} (FluidSynth, MuseScore
# General and beat_this are in the light set, on the open and the hosted image).
# Writes out/<cue>_stem.wav (48 kHz float stereo, exactly the cue's length), out/<cue>.beats.json (beat_this, no DBN)
# and out/<cue>.ebur128.txt (integrated, LRA, true peak) for score_check.py and the mix gate.
set -euo pipefail
mid="$1"; len="$2"; cue="$(basename "${mid%.mid}")"; mkdir -p out
sf=/usr/share/sounds/sf3/MuseScore_General_Full.sf3
# Reverb and chorus off in the synth: room goes on in the mix (afir), and chorus would detune the pitch checks.
fluidsynth -ni -q -R 0 -C 0 -r 48000 -T wav -F "out/${cue}_raw.wav" "$sf" "$mid"
ffmpeg -v error -y -i "out/${cue}_raw.wav" -af "aresample=48000,apad=whole_dur=${len}" -t "$len" \
  -ac 2 -c:a pcm_f32le "out/${cue}_stem.wav"
rm "out/${cue}_raw.wav"
/opt/tools/ml/bin/python - "out/${cue}_stem.wav" "out/${cue}.beats.json" <<'PY'
import json, sys
from beat_this.inference import File2Beats
beats, downbeats = File2Beats(checkpoint_path="final0", device="cpu", dbn=False)(sys.argv[1])
json.dump([round(float(b), 4) for b in beats], open(sys.argv[2], "w"))
print(len(beats), "beats,", len(downbeats), "downbeats")
PY
ffmpeg -hide_banner -nostats -i "out/${cue}_stem.wav" -af ebur128=peak=true -f null - 2> "out/${cue}.ebur128.txt"
tail -n 16 "out/${cue}.ebur128.txt"
