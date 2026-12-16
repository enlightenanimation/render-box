# Sources

Every sentence in this skill is our own. Sources below were read for method; nothing was copied.

- FluidSynth, https://github.com/FluidSynth/fluidsynth, LGPL-2.1-or-later (the image's build links GNU readline, GPL-3.0, so it runs only as a separate program): rendering MIDI to WAV offline; its tuning API (https://www.fluidsynth.org/api/group__tuning.html) sets per-key cents for a detune.
- MuseScore General SoundFont, https://musescore.org/en/handbook-sound-and-playback/soundfonts, MIT: the General MIDI bank in the image.
- mido, https://github.com/mido/mido, MIT: writing MIDI files and tempo maps from a note list.
- beat_this, https://github.com/CPJKU/beat_this, MIT (code and weights; run with dbn=False to avoid madmom's non-commercial models): beats and downbeats of a rendered stem.
- librosa, https://librosa.org, ISC: onsets, chroma and pYIN pitch on rendered stems.
- ABC-Eval, https://arxiv.org/abs/2509.23350, licence unstated: frontier models read ABC syntax well but miscount bars and detect their own errors poorly, so checks are code.
- "How Far Can Pretrained LLMs Go in Symbolic Music?", https://arxiv.org/abs/2601.22764, licence unstated: one small local error can invalidate a whole sequence, so compose section by section.
- Note-list JSON composition study, https://arxiv.org/abs/2507.12808, licence unstated: JSON note lists are easy to validate; failures were truncation, erratic continuations and flat velocity.
- Libretto, https://github.com/Xyc-arch/Libretto, licence not verified (pattern only): a generate, measure, feed back loop capped at three rounds.
- PremiumBeat, editing a film to music, https://www.premiumbeat.com/blog/how-to-edit-a-film-to-music-without-it-becoming-a-music-video, licence unstated: score selectively; wall-to-wall music reads as a music video.
- "Seeing isn't Hearing", https://arxiv.org/abs/2511.13225, licence unstated: vision models cannot read speech from spectrograms, so voters never identify sounds.
- Dixit et al., spectrogram classification by vision models, https://arxiv.org/abs/2411.12058, licence unstated: labelled examples roughly double accuracy, so every audio ballot carries reference strips.
- Freesound FAQ and API, https://freesound.org/help/faq/ and https://freesound.org/docs/api/, site terms; items CC0, CC BY or CC BY-NC: filter to CC0, re-read each sound's licence field, originals need a logged-in download.
- Kenney audio packs, https://kenney.nl/assets/category:Audio, CC0: impact and interface sounds with no attribution.
- VSCO 2 Community Edition, https://github.com/sgossner/VSCO-2-CE, CC0-1.0: an orchestral sample set (SFZ; it needs an SFZ player, not installed).
- Versilian Community Sample Library, https://github.com/sgossner/VCSL, CC0-1.0: broad instrument samples.
- Salamander Grand Piano V3, https://archive.org/details/SalamanderGrandPianoV3, CC BY 3.0: a sampled piano that needs a credits line.
- Openverse, https://docs.openverse.org, per-item licences: discovery only, filtered to cc0 and by, re-verified at the source.
- Sonniss GDC bundles, https://sonniss.com/gameaudiogdc, custom royalty-free licence (official page blocked when read; terms read from a mirror, to confirm): may be used inside a mix, never committed or re-hosted.
- earshot, https://github.com/Leonxlnx/earshot, MIT code (CLAP Apache-2.0, AST BSD-3; not installed): label a sound a sketch unless it is clean, scores high and passes a second model.
- mg-styles-15, https://github.com/Vincentwei1021/mg-styles-15, MIT per README (LICENSE file not opened): one shared cue timing sheet drives the whole soundtrack.
- SuperCollider, https://github.com/supercollider/supercollider, GPL-3.0 (not installed; a separate program at most): non-realtime rendering from a score file for procedural sound design.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **AIEGOBOT/agent-audio/skills/audio-production/SKILL.md (MIT)**, https://github.com/AIEGOBOT/agent-audio: notes in `field-notes.md`.
- **vanities/toaster-strudel strudel-test, as a check for every sound sheet (GPL-3.0, studied, nothing copied)**, https://github.com/vanities/toaster-strudel: notes in `field-notes.md`.
