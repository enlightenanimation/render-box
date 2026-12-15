# Sources: render-box-sound-synthesis

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's own manifest and build checks and from `docs/ml-models.md`.

- [Stanford CRFM music-small-800k](https://huggingface.co/stanford-crfm/music-small-800k/tree/fa800530aa1126dd6b58b38f3bdb8fcec9c9d4f5) supplies the Apache-2.0 checkpoint and GPT-2 configuration for optional local MIDI infill.
- [Anticipatory Music Transformer](https://github.com/jthickstun/anticipation/tree/af37397922665a0fb8d474d7988b0f3755a38d45/anticipation) documents the token vocabulary and lookahead under [Apache-2.0](https://github.com/jthickstun/anticipation/blob/af37397922665a0fb8d474d7988b0f3755a38d45/LICENSE.txt). The adapter implements bounded sampling for a single editable region.
- Csound, https://csound.com, LGPL-2.1-or-later: the `-d -W -o` options, `sr`, `ksmps`, `nchnls`, `0dbfs`, `vco2`, `moogladder`, `oscili`, `outs` and score lines, as the image's check used them.
- SuperCollider, https://supercollider.github.io, GPL-3.0-or-later (a separate program, flagged): `scsynth -N` non-real-time rendering, the `SCgf` SynthDef file and the OSC messages named.
- Chirp, https://github.com/uilianks/chirp, MIT with MPL-2.0 for resvg-js (at the image's pinned commit): `chirp build ... --out ... --no-preview`, the three example scripts.
- pretty-midi, https://github.com/craffel/pretty-midi, MIT: `PrettyMIDI`, `Instrument`, `Note`, `write`, `get_piano_roll` (its GPL SoundFont is deleted in the image).
- FFmpeg filters documentation, https://ffmpeg.org/ffmpeg-filters.html, licence unstated (link only): `ebur128=peak=true`.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **legostin/smashcut/skills/studio-music-as-code/SKILL.md (MIT)**, https://github.com/legostin/smashcut: notes in `lane-music.md`.
- **vanities/toaster-strudel strudel-arrangement, strudel-transitions (GPL-3.0, studied, nothing copied)**, https://github.com/vanities/toaster-strudel: notes in `lane-music.md`.
- **vanities/toaster-strudel strudel-mixing (GPL-3.0, studied, nothing copied)**, https://github.com/vanities/toaster-strudel: notes in `lane-music.md`.
- **vanities/toaster-strudel strudel-test (GPL-3.0, studied, nothing copied)**, https://github.com/vanities/toaster-strudel: notes in `lane-music.md`.
- **vanities/toaster-strudel strudel-automation (GPL-3.0, studied, nothing copied)**, https://github.com/vanities/toaster-strudel: notes in `lane-music.md`.
- **jeremyruppel/claude-collider songwriting and arrange-tape (MIT)**, https://github.com/jeremyruppel/claude-collider: notes in `lane-music.md`.
- **conorluddy/vcr/skills/supercollider/SKILL.md (Apache-2.0)**, https://github.com/conorluddy/vcr: notes in `lane-music.md`.
- **vecnode/text-to-sc supercollider-synthdefs (MIT)**, https://github.com/vecnode/text-to-sc: notes in `lane-music.md`.
- **bitwize-music-studio/claude-ai-music-skills mastering-engineer (CC0-1.0)**, https://github.com/bitwize-music-studio/claude-ai-music-skills: notes in `lane-music.md`.
