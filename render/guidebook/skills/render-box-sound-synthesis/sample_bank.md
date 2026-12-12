# Turn cleared recordings into a velocity-layered SFZ instrument

Read [sound synthesis](SKILL.md) first. Use [sample_bank.py](sample_bank.py) locally on macOS or Linux with Python 3.10 or newer. It prepares files offline. It never downloads a library, interprets an external SFZ, uploads audio or renders sound.

## Map the recordings

Place `notes.json` beside a directory of recordings. Confirm permission to use each recording on the intended host and include the required credit and licence. Set `rights_cleared` to true only after that review. The flag records your decision. Inspect embedded WAV metadata because the copies retain it. Replace the two placeholders with the lowercase hashes of your exact WAV files.

```json
{
  "label": "Piano, short notes",
  "credit": "Replace with creator, title, licence, source and changes",
  "rights_cleared": false,
  "mode": "no_loop",
  "samples": [
    {"file":"takes/C4-soft.wav","sha256":"REPLACE_SOFT","key":60,"lokey":59,"hikey":61,"lovel":1,"hivel":64},
    {"file":"takes/C4-loud.wav","sha256":"REPLACE_LOUD","key":60,"lokey":59,"hikey":61,"lovel":65,"hivel":127}
  ]
}
```

```sh
shasum -a 256 takes/C4-soft.wav takes/C4-loud.wav
python3 sample_bank.py notes.json bank
```

- Use mono or stereo integer PCM WAV, 16, 24 or 32 bits at 8–192 kHz. Use relative paths inside the manifest directory. Symlinks are refused. Choose a new output directory.
- Set `key` to the recorded note's actual MIDI pitch, such as 60 for middle C. Use the range 0–127. This value drives [SFZ pitch_keycenter](https://sfzformat.com/tutorials/basics/). Each key range defaults to the center alone. Explicit ranges may leave gaps between instruments but cannot overlap.
- Give every layer of a center the same key range. Split [velocities 1–127](https://sfzformat.com/opcodes/hivel/) into adjacent inclusive intervals, or omit both velocity bounds for one layer. At MIDI 60, velocity 64 selects the soft take and 65 selects the loud one.
- Use `no_loop` for pitched notes that release at note-off. For drum hits use `one_shot`, assign one MIDI trigger per piece and leave its key range at the default. Use one selected take or premix per layer. Round robins, pedal switching and release samples require separate authoring.

## Use the bank

The helper writes `bank/instrument.sfz`, `bank/slices/NNN.wav` and `bank/slices.json`. The inventory lists the credit, one playable key per pitch center for `compose.py --slices bank/slices.json`, and every layer with its key range, velocities, frame count, bytes and SHA-256. The SFZ points to the numbered WAVs through `default_path=slices/`. The combined WAV and SFZ byte limit is 2,000,000,000. No playback time has been measured for this bank.

In a `studio.midi_region.v1` file, set `"instrument": "sfz:bank/instrument.sfz"`. Keep pitches and velocities inside the mapped zones. Check the regions and tempo with `music.midi`. For `music.render`, supply the tempo, region files, SFZ and **every WAV at its exact relative path**. Preserve the directory structure. The engine checks the SFZ input and passes it to sfizz, which resolves the samples. Keep the inventory for credits. Check the stem and engine in `out/report.json`, then use `sound.measure` to check levels, attack and tail.

## Choose a source

- The [VCSL project](https://github.com/sgossner/VCSL) is CC0. Prefer a host's existing `lib:piano`, `lib:marimba` or `lib:snare` if available. The [full library](https://versilian-studios.com/vcsl/) is about 5 GB.
- [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) lists 3 GB of CC0 orchestral samples. Select a single missing section or articulation. Verify each pitch center against its original mapping.
- [Virtuosity Drums](https://versilian-studios.com/virtuosity-drums/) lists 1.1 GB of installed files under CC0. Its mic mixes and cymbal alternations need explicit choices before remapping. Check the size again after decoding to PCM.
- [Salamander Grand Piano v3](https://github.com/sfzinstruments/SalamanderGrandPiano) uses FLAC in this remap. Review the [CC BY 3.0 licence](https://github.com/sfzinstruments/SalamanderGrandPiano/blob/master/LICENSE), credit Alexander Holm and the relevant remapper, preserve attribution and document changes. Verify the decoded size of the selected layers.

The helper includes no samples from these sources. Published library sizes do not establish the size or timing of your selection.
