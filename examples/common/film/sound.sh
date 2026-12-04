#!/usr/bin/env bash
# sound.sh: the recordings become raw floats, mix.py places them by film frame, out/mix.wav is the film's sound.
#   sandbox.run {runtime: bash, entry: sound.sh} with rec/*.wav, samples.json, sampler.py, mix.py, params.json
set -euo pipefail
mkdir -p out w
py=/opt/tools/venv/bin/python; [ -x "$py" ] || py=python3
"$py" - > todo.txt <<'PY'
import json
for row in json.load(open("samples.json"))["files"]:
    print(row["name"], row["seconds"], row["seconds"] - 0.25)
PY
# leading silence off, cut to the length the film needs, faded out, one channel heard on both sides
while read -r name seconds fade; do
  ffmpeg -nostdin -v error -y -i "rec/$name.wav" -ac 2 -ar 48000 -f f32le -af "silenceremove=start_periods=1:start_threshold=-52dB,atrim=0:$seconds,afade=t=out:st=$fade:d=0.25,aresample=48000,aformat=channel_layouts=mono" "w/$name.f32"
done < todo.txt
"$py" mix.py
ffmpeg -hide_banner -nostats -i out/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2
