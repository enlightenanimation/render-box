# Sources: render-box-sound-synthesis

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's own manifest and build checks and from `docs/ml-models.md`.

- Csound, https://csound.com, LGPL-2.1-or-later: the `-d -W -o` options, `sr`, `ksmps`, `nchnls`, `0dbfs`, `vco2`, `moogladder`, `oscili`, `outs` and score lines, as the image's check used them.
- SuperCollider, https://supercollider.github.io, GPL-3.0-or-later (a separate program, flagged): `scsynth -N` non-real-time rendering, the `SCgf` SynthDef file and the OSC messages named.
- Chirp, https://github.com/uilianks/chirp, MIT with MPL-2.0 for resvg-js (at the image's pinned commit): `chirp build ... --out ... --no-preview`, the three example scripts.
- pretty-midi, https://github.com/craffel/pretty-midi, MIT: `PrettyMIDI`, `Instrument`, `Note`, `write`, `get_piano_roll` (its GPL SoundFont is deleted in the image).
- FFmpeg filters documentation, https://ffmpeg.org/ffmpeg-filters.html, licence unstated (link only): `ebur128=peak=true`.
