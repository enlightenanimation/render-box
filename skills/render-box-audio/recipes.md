# Audio recipes

Small scripts for `sandbox.run` on the open and the hosted image. Each is a starting point written for this skill from the libraries'
documented APIs and the image's own build checks; they have not been run as a CI job, so read their output critically
the first time. Send every script and media file as a call input; the scratch folder holds each input at its name and
returns everything under `out/` (at most 64 files). The JSON and text these recipes write are working evidence
only, not `studio.report.v1` envelopes: a gate's `numbers.report` is the kit's `mix-gate` `out/report.json`, where a
check whose tool is missing makes B24 fail.

Recipe 4 needs a `bash` `sandbox.run`: its filters are on `ffmpeg.run`'s allowlist, but `-c:a pcm_f32le` and `-f null -`
are refused there. Recipe 3 needs one too, for its `-f null -`; only its filters (`ebur128`, `pan`) are on the list.

## 0. The bash entry that runs them

```bash
#!/bin/bash
# run.sh: sandbox.run {runtime: "bash", entry: "run.sh"}
set -euo pipefail
. /opt/tools/env.sh 2>/dev/null || true
export HOME=/work/home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
mkdir -p out
/opt/tools/venv/bin/python notes.py cue_m03.mid          # mido lives in the tool venv
/opt/tools/ml/bin/python score_check.py out/cue_m03.wav   # librosa and beat_this live in the ml venv
```

## 1. Write a cue as MIDI (tool venv)

```python
import mido
BPM, NUM, DEN, TPB = 90, 4, 4, 480
mid = mido.MidiFile(ticks_per_beat=TPB)
meta, piano = mido.MidiTrack(), mido.MidiTrack()
mid.tracks += [meta, piano]
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM), time=0))
meta.append(mido.MetaMessage("time_signature", numerator=NUM, denominator=DEN, time=0))
piano.append(mido.Message("program_change", program=0, channel=0, time=0))      # GM 0: acoustic grand
for pitch in (60, 64, 67, 72):                                                  # one beat each
    piano.append(mido.Message("note_on", note=pitch, velocity=80, channel=0, time=0))
    piano.append(mido.Message("note_off", note=pitch, velocity=0, channel=0, time=TPB))
piano.append(mido.MetaMessage("end_of_track", time=TPB * NUM))                  # one bar of tail
mid.save("out/cue_m03.mid")
print(mido.MidiFile("out/cue_m03.mid").length)  # 4 beats + 1 bar at 90 bpm = 5.333 s
```

## 1b. Merge every cue into `music/score.mid` at its timeline offset (tool venv)

```python
import json, mido
cues = json.load(open("cues.json"))                          # sound/cues.json, sent as a call input
FPS, TPB = cues["fps"], 480
tempo_map = mido.MidiFile("tempo_map.mid")                   # one tempo for the film: read its first set_tempo
tempo = next(m.tempo for m in tempo_map.tracks[0] if m.type == "set_tempo")
score = mido.MidiFile(ticks_per_beat=TPB)
score.tracks.append(mido.MidiTrack(m for m in tempo_map.tracks[0] if m.is_meta and m.type != "end_of_track"))
for cue in (c for c in cues["cues"] if c["type"] == "music"):
    offset = round(mido.second2tick(cue["in"] / FPS, TPB, tempo))
    src = mido.MidiFile(f"cue_{cue['id']}.mid")
    assert src.ticks_per_beat == TPB, cue["id"]
    for track in src.tracks:
        if not any(m.type == "note_on" for m in track):
            continue
        out, carry = mido.MidiTrack(), offset                  # carry keeps the delta of dropped messages
        for m in track:
            if m.is_meta and m.type != "track_name":
                carry += m.time
                continue
            out.append(m.copy(time=m.time + carry))
            carry = 0
        score.tracks.append(out)
score.save("out/score.mid")
print(len(score.tracks) - 1, "note tracks", round(score.length, 3), "s")
```

This assumes one tempo for the whole film, which is what the locked tempo map is for. With tempo changes, convert
each `in` frame to ticks by walking the tempo map instead of `second2tick` with one tempo. Each cue's own
`set_tempo` and `time_signature` are dropped, so a cue written at another tempo is wrong here: rewrite it first.

## 2. Check the render against the score

`notes.py` (tool venv) turns the MIDI into onsets, durations and bar length:

```python
import json, sys, mido
mid = mido.MidiFile(sys.argv[1])
t, tempo, num, den, active, notes = 0.0, 500000, 4, 4, {}, []
for msg in mid:                                   # playback order; msg.time is seconds here
    t += msg.time
    if msg.type == "set_tempo" and not notes:
        tempo = msg.tempo
    elif msg.type == "time_signature":
        num, den = msg.numerator, msg.denominator
    elif msg.type == "note_on" and msg.velocity > 0:
        active[(msg.channel, msg.note)] = t
    elif msg.type in ("note_off", "note_on"):
        start = active.pop((msg.channel, msg.note), None)
        if start is not None:
            notes.append({"t": round(start, 4), "dur": round(t - start, 4), "pitch": msg.note})
beat = tempo / 1e6 * 4 / den
json.dump({"notes": notes, "beat_s": beat, "bar_s": beat * num, "length_s": mid.length}, open("out/notes.json", "w"))
```

`score_check.py` (ml venv) measures the rendered stem against it:

```python
import json, sys
import numpy as np, librosa
from beat_this.inference import Audio2Beats
score = json.load(open("out/notes.json"))
y, sr = librosa.load(sys.argv[1], sr=48000, mono=True)
found = librosa.onset.onset_detect(y=y, sr=sr, hop_length=256, units="time")
starts = []
for s in sorted(n["t"] for n in score["notes"]):
    if not starts or s - starts[-1] > 0.03:       # chord notes within 30 ms are one onset
        starts.append(s)
err = [float(np.min(np.abs(found - s))) if len(found) else 9.0 for s in starts]
within = float(np.mean(np.array(err) <= 0.020))
hop = 512
chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop)
times = librosa.frames_to_time(np.arange(chroma.shape[1]), sr=sr, hop_length=hop)
corr = []
for b in range(int(score["length_s"] // score["bar_s"])):
    a0, a1 = b * score["bar_s"], (b + 1) * score["bar_s"]
    want = np.zeros(12)
    for n in score["notes"]:
        overlap = min(n["t"] + n["dur"], a1) - max(n["t"], a0)
        if overlap > 0:
            want[n["pitch"] % 12] += overlap
    got = chroma[:, (times >= a0) & (times < a1)].mean(axis=1)
    if want.std() > 0 and got.std() > 0:
        corr.append(float(np.corrcoef(want, got)[0, 1]))
beats, downbeats = Audio2Beats(checkpoint_path="/opt/tools/models/beat_this/beat_this-final0.ckpt",
                               device="cpu", dbn=False)(y.astype(np.float32), sr)
ibi = float(np.median(np.diff(beats))) if len(beats) > 2 else None
report = {"onsets_within_20ms": round(within, 3), "worst_onsets_s": sorted(zip(err, starts))[-5:],
          "chroma_median": round(float(np.median(corr)), 3) if corr else None,
          "chroma_min": round(min(corr), 3) if corr else None,
          "beat_interval_s": ibi, "beat_period_error": None if ibi is None else abs(ibi - score["beat_s"]) / score["beat_s"],
          "beats": len(beats), "downbeats": len(downbeats)}
json.dump(report, open("out/score_check.json", "w"), indent=1)
print(json.dumps(report))
```

Pass: `onsets_within_20ms` at least 0.90, `chroma_median` at least 0.6, `chroma_min` at least 0.3,
`beat_period_error` at most 0.02. A slow-attack program (strings, pads) blurs onsets: if only the onset check fails
and the lag is steady, raise it at the gate rather than changing the threshold.

## 3. Loudness, true peak after AAC, and fold-down

```bash
m() { ffmpeg -nostats -hide_banner -i "$1" -filter_complex ebur128=peak=true -f null - 2>&1 | tail -n 12; }
m master.wav > out/loudness.txt                                     # read I, LRA and True peak
ffmpeg -y -v error -i master.wav -c:a aac -b:a 192k out/master_aac.m4a
m out/master_aac.m4a > out/loudness_aac.txt                         # B03: true peak again after AAC
ffmpeg -y -v error -i master.wav -af "pan=stereo|c0=0.5*c0+0.5*c1|c1=0.5*c0+0.5*c1" out/fold.wav
m out/fold.wav > out/loudness_fold.txt                              # B19: I may drop at most 2 dB
```

## 4. A starting mix graph, then two-pass loudnorm

```bash
ffmpeg -y -i dialogue.wav -i music.wav -i effects.wav -i ambience.wav -filter_complex \
 "[0:a]highpass=f=80,asplit=2[d][key];[1:a]equalizer=f=2500:t=q:w=0.7:g=-3[m];\
[m][key]sidechaincompress=threshold=0.05:ratio=4:attack=10:release=400[md];\
[d][md][2:a][3:a]amix=inputs=4:normalize=0,alimiter=limit=0.84:attack=5:release=50[mix]" \
 -map "[mix]" -c:a pcm_f32le out/premaster.wav
ffmpeg -nostats -i out/premaster.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2> out/pass1.txt
# copy input_i, input_tp, input_lra, input_thresh and target_offset from pass1 into pass 2:
ffmpeg -y -i out/premaster.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=<input_i>:measured_TP=<input_tp>:\
measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true:print_format=json" \
 -ar 48000 -c:a pcm_f32le out/master.wav 2> out/pass2.txt
```

Pass 2 must report `"normalization_type" : "linear"`. If it says dynamic, the source LRA was above the target or the
peak could not fit: raise `LRA` to the measured value plus 1, or lower the limiter, and run again. Then measure the
master with recipe 3. `alimiter`'s `limit=0.84` is about -1.5 dBFS sample peak, not true peak.

## Beats and sections with one call each

Before writing a beat script in `sandbox.run`, use the two operations that do it on CPU with no weights. They run
only on an image that carries their label; an older image answers that the operation is unavailable.

1. `music.beats {audio: "song.wav", fps: 30}` writes `out/beats.json` (`tempo_bpm_median`, `beats` with `t_s`, `bar`,
   `beat_in_bar`, `strength` and `frame`, `downbeats`, `tempo_curve`) and `out/click.wav`, a click on every beat. Lay
   the click under the song and listen: the tracker is librosa's, which hears no bar lines, so `downbeats_estimated`
   is true and bar 1 is a guess from loudness. If the tempo is double or half the song's, send `bpm_hint`. A song in
   free time or with a tempo change fails with the reason: cut it into parts.
2. `music.sections {audio: "song.wav", beats: "beats.json"}` writes `out/sections.json`: `sections` (`start_s`,
   `end_s`, a letter, and `bar_start` when beats are given) and `form` (`ABAB`). Letters say what repeats, never
   which part is the chorus. `sections` asks for a count; `min_section_s` drops a boundary too close to the last.

Cut pictures on `beats[].frame` and place scene changes on section starts. Check: the click sits on the song's beats
by ear, and `beats.json`'s tempo is within a beat a minute of a count by hand over 30 s.

## Clean a voice take with `audio.fx`

`ffmpeg.run` refuses most audio filters, so effects go through `audio.fx`, which takes numbers only and runs them in
one fixed order: cut, denoise, gate, de-ess, equalise, compress, tempo, echo, gain, limit. A starting chain for a spoken
take: `audio.fx {audio, highpass_hz: 80, denoise_db: 12, gate_db: -50, deess: 0.4, compress_threshold_db: -20,
compress_ratio: 3, limit_db: -1}`. Change one number at a time and keep the untouched take beside the result. The op
measures nothing: read the result with `audio.measure`, then set the delivery loudness with `audio.process`.

## Stem separation: not available yet

No operation splits a mix into stems. The open candidates (Demucs, Open-Unmix, Spleeter) need their weights' licence
and training data read before one is carried; until then keep stems apart from the start (`mix.build` takes them
separately) and treat a finished mix as one file.
