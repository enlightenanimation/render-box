---
name: render-box-hosted-voice-music-and-effects
description: Make narration, dialogue, a designed voice, sound effects and music on the hosted service in one shot, then measure and mix them with Render Box. Use it for "voice over for my video", "a voice for my character", "two characters talking", "background music for 30 seconds", "a whoosh". Not for cloning a real person's voice, editable stems or notes (use sound synthesis), or repairing an existing recording (use render-box-speech).
---

# Hosted voice and music (frontier first)

Follows [Hosted: frontier first](../render-box-generators/SKILL.md#hosted-frontier-first). Ask `gen_models` live;
`gen_voices` lists stock and workspace voices. Separate voice design (a new voice from words), an authorized remix,
and consented cloning: cloning needs the consent script (`gen_voices` consent_script), a consent recording and the
speaker's attestation, never inferred.

## The chain

1. **Speech (rung 1).** Modality speech: one string for narration, a list of turns for dialogue with one voice a
   speaker. A character with a voice card uses that voice, the same one for the whole film; with no card yet,
   offer the person two or three voices and keep the one chosen. A consented clone wants at least 10 s of clean
   speech. Six to eight takes a key line, varying only style words; an expressive model can change mood from line
   to line, so name the mood on each.
2. **Fit speech to picture.** Word timings (`audio.align`) on the recording and on the take; stretch between words
   without changing pitch, about a quarter at most, and only for speakers on screen. Under generated ambience, duck
   its speech and keep the line well above it.
3. **Music.** Modality music: instrumental or vocal, the duration and tempo the cut needs; vocal needs the lyrics.
   Probe the length: a 30 s exact request came back 63.5 s, so cut it to length with a fade (`ffmpeg.run`).
4. **Effects.** Modality sound effect, or stock from the library first.
5. **Measure and mix in Render Box:** `audio.line_check` for missing words, `audio.align` for timings,
   `audio.speaker_match` and `audio.voice_consistency` for the character, `audio.loudness` to the delivery profile,
   `measure.audio_match` against a reference mix.

## Edit and replace

Edit: re-speak one line with a style note; `audio.clean`; `audio.process` for level and EQ. Replace: another library voice for the whole character, never for half the film; open speech
(`audio.speak`), music made as notes (`render-box-sound-synthesis`).
