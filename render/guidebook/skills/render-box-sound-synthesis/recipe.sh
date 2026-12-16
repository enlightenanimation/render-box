#!/bin/bash
# Render a three-voice Csound pad. Usage: recipe.sh <seconds>
# Run as sandbox.run {runtime: "bash", entry: "recipe.sh", argv: ["10"]} on the open image.
set -euo pipefail
secs="$1"
mkdir -p out
cat > pad.csd <<CSD
<CsoundSynthesizer>
<CsOptions>
</CsOptions>
<CsInstruments>
sr = 48000
ksmps = 32
nchnls = 2
0dbfs = 1
instr 1
  kmod oscili 800, 0.5
  a1 vco2 0.2, p4
  a2 moogladder a1, 1200 + kmod, 0.4
  outs a2, a2
endin
</CsInstruments>
<CsScore>
i 1 0 $secs 220
i 1 0 $secs 330
i 1 0 $secs 440
</CsScore>
</CsoundSynthesizer>
CSD
csound -d -W -o out/pad.wav pad.csd
# why: the measured length is the first proof that the score ran to its end
ffprobe -v error -show_entries format=duration -of csv=p=0 out/pad.wav > out/duration.txt
ffmpeg -nostats -i out/pad.wav -filter_complex ebur128=peak=true -f null - 2> out/loudness.txt
