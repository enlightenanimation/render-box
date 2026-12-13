---
name: render-box-studio
description: Make an animated film on Render Box as studio stages (script, boards, animatic, shots, edit, score, mix, grade), each made by a model and approved by a gate of numbers then model votes, with the studio kit's audio sheets, mix gate and not-slide check. Use for any multi-stage film or when an agent must judge sound it cannot hear.
---

# A staged film with the studio kit

For a hosted film, read `skills/render-box-worlds/SKILL.md` before starting. Locate the project’s last checkpoint. At each handoff reconcile the complete file list before continuing.

Start with `render-studio`, the router; it names each stage skill. This skill is the kit's short guide: read
`render-box` first for calls and `render-box-worlds` for worlds. The full reference is `docs/agents.md#the-studio-kit`.

A film is a graph of stages. Each stage is made by a model and approved by a gate before anything that needs it
starts. The gate reads numbers first, then asks a batch of model voters, and a failed gate reruns only its stage.

## Records, not memory

- The pipeline's state is in a world under `pipeline/`: `graph.json`, `stages/<id>.json`, `gates/<id>.json`. Never
  keep it in a conversation.
- A stage's key digests its inputs, params, code and each need's approved record. Same key and a passed gate: the
  stage is reused, never redone.
- A gate approves the stage's record digest, outputs included, and is signed by the driver. Do not write or edit a
  gate record yourself; the driver reruns a stage whose gate does not verify.
- A gate's numbers count only when its report is an output of the gate's own calls. Never type a number into a gate.
- The driver runs at most 8 stages at once and asserts afterwards which stages ran: nothing extra, nothing missing.

## Gates

1. **Numbers.** Run the stage's measuring commands in `sandbox.run` (the kit goes in as inputs; see the doc). A failed
   blocker fails the gate, and no vote is read. A check whose tool was missing is `not_measured`, which fails too.
2. **Votes.** At least three voters from different model families, none the generator's, each admitted by a
   calibration pack with planted flaws. Send all ballots of a gate as one batch, in parallel.
3. **Rules.** Pass on 2 of 3 (3 of 3 at a lock). Every score cites a timecode, frame or crop, or it abstains. In a
   pairwise round a win needs both orders to agree; a tie is not a win, and two rounds without a win stop the edit.
4. **On fail.** Retry the stage with the gate's fix note, at most twice; then the gate may send the work back to an
   earlier stage, which reruns it and its descendants only. After two bounces or two `no_majority` rounds, escalate
   to a person and stop that branch.
5. **Locks.** The animatic, sound lock and the final film wait for a person's approval. Never supply it yourself.

## Sound you cannot hear

You cannot listen, so never judge a voice, a mix or music by ear, and never claim you did. Make sound legible:

- **Cue sheet first.** Every sound has a cue: dialogue, music, effect, ambience or silence, with its stem, in and out
  times, target level and sync point. A sound with no cue is a fault.
- **Per-stem analysis.** `per_second.json` gives short-term loudness, peak, RMS, spectral centroid, roll-off,
  flatness and onsets per second for each stem and the mix.
- **Audio sheet.** `audio-sheet` draws each window as one picture: cuts in red through every lane, words, beats,
  cue bars, loudness per stem and a spectrogram per stem with the pitch track. Read `audio_sheet.json` first, then
  the picture; judge whether sound and picture line up, never how they sound.
- **Mix gate.** `mix-gate` answers numeric blockers: loudness and true peak (also after AAC), clipping, DC, dropouts,
  silences only where cued, clicks and jumps at cuts, intelligibility against the script, dialogue above the beds,
  music ducking, sync to the picture frame, the score's notes and tuning, mono fold-down and stereo correlation,
  matching dialogue tone per scene. Warnings need a written justification or a cue exemption.

A person listens once, at sound lock. That is the only ear in the pipeline.

## Frames are film, never slides

Every frame must read as a photographed or painted scene with depth: foreground, middle ground and background, lit
by the shot's light kit. Picture and sound carry the story.

- A shot is carried by composition, performance, a prop, light, sound or the cut. Never by a caption, an overlay, a
  card or a user interface.
- Text only as a lit, in-perspective prop listed in `props.json`; one title and one credit, under 8 s together.
- Image prompts name the lens, the light kit and three depth layers, one frame per call, and never ask for a slide,
  card, panel, layout, infographic, poster, grid or UI.
- No `drawtext`, `subtitles`, `ass`, `tile` or waveform pictures burned in through `ffmpeg.run` on a film shot.
- The not-slide check fails a shot on any of these, then on its pixels (stray OCR words, large flat rectangles, too
  few depth bands, frozen runs outside declared holds), and a voter's "slide" answer counts against it. A borderline
  shot escalates; it never passes quietly.

## Habits

- Upload the kit once per version; name it again by path afterwards.
- Start every independent measurement and every voter batch in one message.
- Calibrate each threshold on the first 20 artefacts before trusting it; change a default threshold in its module. A spec's
  `thresholds` may override a known key; the report records the limits used with their `thresholds_sha256`, and the gate refuses a report whose limits differ from the ones it planned.
- When a gate fails, read its fix note and change only what it names.
