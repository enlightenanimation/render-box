# Voice clone: what Render Box does today, and what is not available yet

Speaking new words in a cleared person's voice, or moving a performance to that voice.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `audio.voice_convert` (CPU, OpenVoice V2 tone colour converter) | `source` (.wav, 0.75 to 300 s), `target` (.wav, 3 s or more of speech; 10 s better) (required); `tau` 0 to 1 (default 0.3); `seed` | Works at 22,050 Hz, nothing above about 11 kHz; timbre only (accent and delivery stay the source's); noisy, music-bed and multi-voice sources untested; "no watermark is added" |
| `audio.speak` (GPU, Qwen3-TTS 1.7B; about 10 s per output second) | `script` (required; 1 to 20 lines of up to 1,000 characters, each `text`, `direction`, `voice` or `design`, `seed`); `language` Auto or one of ten; `takes` 1 to 8; `seed` | "No real person's voice is copied": nine presets or a designed voice only; a designed voice drifts between lines |
| `audio.direct` | word-by-word direction, same engine | Same |
| `audio.speaker_match`, `audio.voice_consistency` | `reference`, `subject` | One embedding model |
| Hosted generators (outside the engine) | two consented clone models: enrollment with a consent script, separate `reference_audio` and `consent_audio`, an attestation; one marks its output, one does not | Not an engine operation; no world, no receipt |
| Identity skill | an optional offline Chatterbox Nano adapter the caller runs | Not hosted |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Chatterbox (Nano; Turbo and Multilingual larger)** (MIT / MIT): Zero-shot clone from seconds of reference, with `exaggeration` and `cfg_weight`; every output carries the Perth watermark. Proposed as: extend `audio.speak` (`voice_ref` + consent record) by promoting the skill's Nano adapter to hosted. Size: Nano 1.94 GB (inside the screen, no exception); Turbo about 3 GB. Spec `chatterbox`.
- **Chatterbox VC** (MIT / MIT): Speech-to-speech conversion at higher quality than 22 kHz, watermarked. Proposed as: extend `audio.voice_convert` (`engine: openvoice \| chatterbox`). Size: 1.06 GB. Spec `chatterbox-vc`.
- **Qwen3-TTS Base (clone mode)** (Apache-2.0 / Apache-2.0): Clone in the engine already loaded for `audio.speak`: one family, ten languages, 3 s reference. Proposed as: extend `audio.speak`. Size: 0.6B Base 2.52 GB; 1.7B Base 4.54 GB. Spec `qwen3-tts-base`.
- **VoxCPM 1.5** (Apache-2.0 / Apache-2.0): Tokenizer-free clone with context-aware prosody. Proposed as: extend `audio.speak`. Size: 1.95 GB. Spec `voxcpm`.
- **Pocket TTS** (MIT / CC-BY-4.0): CPU clone, about 6x real time on a laptop chip, seven languages. Proposed as: extend `audio.speak` (CPU row). Size: 1.3 GB. Spec `pocket-tts`.
- **AudioSeal** (MIT / MIT): An inaudible mark with a 16-bit message and a per-sample detector. Proposed as: new `audio.watermark` (embed, detect). Size: 0.09 GB. Spec `audioseal`.
- **Applio (RVC)** (MIT / MIT (as stated in its README)): A trained per-voice model for singing and long-form consistency. Proposed as: new `audio.voice_train`. Size: 0.2 GB per voice. Spec `applio-rvc`.
- **kNN-VC** (MIT / MIT): Conversion with no training, any-to-any. Proposed as: extend `audio.voice_convert`. Size: 1.3 GB. Spec `knn-vc`.
- **Qwen3 voice-embedding encoder** (Apache-2.0): Embedding in the TTS model's own space, for picking designed voices. Proposed as: extend `audio.voice_consistency`. Size: 0.02 GB. Spec `qwen3-voice-embedding`.
- **UTMOSv2** (MIT / MIT): A predicted listening score for takes. Proposed as: extend skill. Size: small. Spec `utmosv2`.
- **Perth watermarker** (MIT / MIT): The mark Chatterbox uses, as a stand-alone step. Proposed as: package in image. Size: small. Spec `perth`.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### resemble-ai/chatterbox/README.md (MIT)

- **Status change:** the README now opens by saying Chatterbox is retired research and unmaintained since August 2026. It stays usable (MIT code and weights) but is not a route to build on. **Replacement: VoxCPM 1.5** (Apache-2.0 code and weights, 1.95 GB: passes the screen); see the last section.
- Tuning: defaults `exaggeration=0.5`, `cfg_weight=0.5`. A fast-speaking reference: lower `cfg_weight` to about 0.3. Expressive speech: `exaggeration` 0.7 or more with `cfg_weight` about 0.3, because higher exaggeration speeds speech up.
- The reference clip's language must match the language tag, or the output carries the reference's accent.
- Maps to: nothing live. `audio.speak` runs Qwen3-TTS 1.7B with `direction` text, not these dials. Kept as the general lesson: one expressiveness dial and one pacing dial, changed one at a time.
- Loop: render, judge, change one dial.

### SWivid/F5-TTS/src/f5_tts/infer/README.md (MIT code; the weights carry a non-commercial tag, read in an earlier reading)

- Reference rules that hold for most zero-shot cloners: reference under 12 s, with about 1 s of silence at the end, or words get cut; one generation covers 30 s in total **including** the reference, so long scripts are chunked by sentence; add commas, full stops or spaces to force pauses; an English full stop needs a space after it to count as a sentence end.
- Maps to: `audio.clean` and `ffmpeg.run` (trim and pad the reference for `audio.voice_convert`'s `target`), `audio.speak` (`script.lines`, each up to 1,000 characters), `audio.dialogue_time` or `media.join`.
- Loop: write source (the script with pause marks is source).
- Does not transfer: the F5 weights for commercial work.

### SWivid/F5-TTS/src/f5_tts/eval/README.md and BytedanceSpeech/seed-tts-eval (MIT; the test set repository has no licence file: use as method, do not bundle)

- The standard judge for a cloned voice, three numbers: word error rate (transcribe the output with Whisper large-v3 for English, Paraformer for Chinese, compare with the script), speaker similarity (cosine between WavLM-large speaker-verification embeddings of output and reference), and a predicted naturalness score (UTMOS).
- Port: our voice judge returns these three for every clone; a retake is triggered by a wrong word before anything else.
- Maps to: `audio.line_check` (`max_wer`: the words), `audio.speaker_match` (ECAPA cosine against the reference; same speaker is 0.25 and above), `audio.voice_consistency` (`min_cosine` across takes). Predicted naturalness has no row (UTMOSv2, MIT: proposed).
- Loop: judge and compare.
- Does not transfer: the test sets themselves (third-party speech).

### kyutai-labs/pocket-tts/README.md and AGENTS.md (MIT code; weights CC-BY-4.0 and gated on Hugging Face; one language model is 0.67 to 1.30 GB)

- A clone route that needs no GPU: about six times real time on two laptop CPU cores. A reference clip is encoded once into a "voice state" that is cached; export it to a file and reuse it, so the reference is processed once a person, not once a line. Languages are chosen by a flag; non-English models are larger.
- Screen: passes on size; the gate means someone accepts its terms once, and CC-BY needs a credit line. Second choice after VoxCPM for that reason.
- Maps to: a CPU engine for a future clone mode of `audio.speak`; the voice state file belongs in the world state beside the consent record.
- Loop: write source, render.
- Does not transfer: built-in catalogue voices without reading each voice's licence.

### facebookresearch/audioseal/README.md (MIT)

- An inaudible mark added to generated speech and found again per sample (1/16 000 s), so the detector says which parts of a file are generated; an optional 16-bit message can carry our job number. Works at 16, 24 and 48 kHz. Detection is one fast pass.
- Port: every `audio.speak` and `audio.voice_convert` output in a clone job is marked before it leaves; the judge runs the detector and fails an unmarked file.
- Size: 0.64 GB in all, the 16-bit generator and detector well under 0.1 GB each. MIT code and weights.
- Maps to: a post step of `audio.speak` and `audio.voice_convert` (not built); `media.evidence`.
- Loop: judge.
- Does not transfer: nothing found.
