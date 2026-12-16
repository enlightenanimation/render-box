# Optional Anticipatory Music Transformer infill

[amt.py](amt.py) proposes notes inside one span of a pitched General MIDI part. Use the local adapter
for a melodic variation or an answer between two phrases. It keeps the original region intact and
writes a new editable `studio.midi_region.v1` file. The adapter runs independently of hosted workers.
It has no MCP operation. The checkpoint metadata and masked note handling have been checked.
Real inference, musical quality and median warm time still need measurement.

## Prepare the local model

Use an isolated environment with Python 3.11 or 3.12, a maintained PyTorch 2.x version at least
2.6, and Transformers 4.57.3. The adapter implements the arrival-time token format against the
[pinned reference](https://github.com/jthickstun/anticipation/tree/af37397922665a0fb8d474d7988b0f3755a38d45/anticipation).
It uses the installed GPT-2 model class directly. No upstream Python package, remote code or
automatic checkpoint download is required.

Stage both files from [the pinned Apache-2.0 model](https://huggingface.co/stanford-crfm/music-small-800k/tree/fa800530aa1126dd6b58b38f3bdb8fcec9c9d4f5)
in the same local directory. Both must match the exact byte count and SHA-256 below.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `config.json` | 1,962 | `098c05bfde504e944acab3b88aa86f6d6fe6a4f199adae7c5b03ed25a84d7f29` |
| `pytorch_model.bin` | 512,433,185 | `45af5006d529a19af3654c729192c072f3aeb9e7e13e9eaf92c19bfd7c87e4d8` |

The adapter checks both files before loading tensors with `weights_only=True`. Stop on a digest,
loader or strict parameter mismatch. Recheck the pinned files and environment. Keep restricted
loading enabled.

## Replace a phrase

Use a region and tempo map from [compose.py](compose.py) or equivalent files you control.
For the violin, replacing beats 4 through 8 rewrites the second bar in a 4/4 score. The
start beat is inclusive and the end beat is exclusive. Beats count from the region start.

```sh
python3 -I amt.py cue/music/regions/violin.region.json cue/music/tempo.json violin-take.region.json \
  --model-dir /path/to/music-small-800k --start 4 --end 8 --seed 11
```

- Choose one pitched `gm:` part on a channel other than 9. Keep the tempo constant at an integer
  from 40 to 240 bpm. Beat arguments can be integers or fractions. Pick a span with no sustained
  note crossing its edges and leave at least one note outside it.
- Keep the part under 100 seconds and at most 512 input notes. The model uses 10 ms ticks,
  durations up to 9.99 seconds and five seconds of future context. This adapter limits output
  to 96 new notes within the 1,024-token context. Shorten the part on a limit error.
- Sampling uses the requested instrument, nucleus probability 0.95 and a repeatable seed.
  New velocities start at 88. Inspect pitch range, articulation and harmony against the other
  parts. If the model proposes silence, retain the source or make another proposal.
- Supply either the original region or the replacement to `music.midi`. Both have the same
  region ID. Inspect its report, then use `music.render` and `sound.measure` as described in
  [the synthesis skill](SKILL.md). Keep the original and the adapter's JSON receipt for comparison.

## Measure on an existing machine

CPU is the default. For a configured GPU, add `--device cuda --warm-runs 5` with a fresh output path.
The receipt names the hardware, input hashes, seed, output hash, individual warm calls and median
seconds. The first pass warms the model and stays outside the median. Subsequent synchronized
passes must reproduce the same region. Compare runs only on matching hardware and software.
The receipt measures inference of this span, excluding model load and file I/O. A G4 admission
decision needs a representative G4 measurement.
