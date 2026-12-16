---
name: render-box-audio-visualizer-and-lyric-video
description: Make a picture that follows a supplied track - a spectrum visualizer, a waveform or podcast audiogram, a lyric or karaoke video with word-timed type, a piano-roll from MIDI, a reactive 3D scene or a short streaming-page loop - with the audio analysed once to a file and left untouched in the result. Use it for "a visualizer for my track", "a lyric video for this song", "an animated waveform for my podcast clip", "an eight-second looping canvas for the streaming page", "show the MIDI notes falling as the piano plays". Not for a directed film cut to a song, captions on a talking clip or a silent loop.
---

# Audio visualizer and lyric video

Use it when the sound drives the picture. Send a directed film cut to a song to `render-box-music-video`, captions on a talking clip to `render-box-social-short-with-captions`, and a silent loop to `render-box-seamless-loop-and-generative-artwork`.

## What done looks like

- A video exactly as long as the track, 1920x1080 at 30 or 60 fps (60 reads better for fast spectrum motion), H.264 with AAC at 48 kHz, the supplied audio untouched.
- Optional extras: a 1080x1920 version; a silent 3 to 8 second vertical loop whose last frame leads into its first; a square 1080x1080 cover clip of 15 to 30 seconds.
- The picture follows the sound: the correlation between the driving audio feature and the measured picture property (mean luma or motion energy per frame) is at least 0.6 over the track, with a lag within one frame.
- Lyric video: every word appears within 80 ms of its sung onset and never after it; no line is on screen for under 0.8 s; text stays inside a 5 percent safe margin and passes `measure.layout`.
- Nothing reacts while the track is silent: in the first and last silent seconds the picture property stays within 2 percent of rest.

The 0.6 correlation and the 80 ms window are proposed gates that no render has tested yet.

## Define the look first

1. **The track:** the final master, its length, and whether stems or MIDI exist (stems make cleaner drivers).
2. **The kind** (see the sub-kinds).
3. **The style:** Shader and generative, Motion graphics, Kinetic typography and Pixel art are the common ones.
4. **The mapping table** (`viz/mapping.json`): each audio feature drives exactly one visual property. Default: sub and kick band (20 to 120 Hz) to a scale pulse; mids (250 to 2,000 Hz) to shape detail; highs (4 to 12 kHz) to sparkle or line jitter; slow loudness (a 400 ms window) to overall brightness; section to palette. Three to five rows; more reads as noise.
5. **Fixed elements:** cover art, title, artist, logo, their positions and safe margins.
6. **Lyrics:** the exact text, line breaks as sung, the language, the font. The person supplies the lyrics; a transcript is never presented as the lyric.
7. **From the person:** the master, the rights, the lyrics, the art.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Kinetic typography, sub-look Typographic lyric video: goal: The lyrics appear word by word as sung · look: one or two lines on screen; words revealed at their sung onset; key words larger; type at least 6 percent of frame height; a pulse on the beat · fixed: what the person supplied (product, logo, footage, words, data) · checks: every word within 80 ms of its onset and never late; `measure.layout` passes; `media.probe`: video length within one frame of the song; then seen: it reads at phone size and nothing looks unfinished · judge at: the onsets of words 1, 10, 20 and the last · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-audio-visualizer-and-lyric-video`; the style file, here `docs/styles/kinetic-typography.md`; `render-box-join-subtitles-package` (for `media.probe`); `render-box-vision-measure` (for `measure.layout`); `render-box-web-motion-libraries` (for `web.capture`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with audio visualizer and lyric video"}`; `docs_list {q: "what number passes for audio visualizer and lyric video"}`; `docs_list {q: "what should I do first on audio visualizer and lyric video"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/timeline.js` · `src/words.json` · `src/features.py` · `assets/song.wav`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 30}` on `src/index.html` as saved in the recipe; it writes the page as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At the onsets of words 1, 10, 20 and the last: `measure.layout` passes at each; `media.probe`: length within one frame of the song; every word within 80 ms of its onset and never late. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 word times, check: every word has a start and an end; none overlap · 2 plain lines timed, check: each line on screen for its sung span, within 80 ms · 3 type design (lookup), check: layout passes at the longest line · 4 emphasis and beat pulse (lookup), check: the pulse lands on its beat within 1 frame · 5 track joined (lookup), check: length within one frame of the song; the master audio untouched. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the picture follows the measured audio and the lyrics must be exact. Not for a generator, which cannot follow loudness frame by frame: a generated background loop may sit behind the code layer.

## Steps

1. **Analyse once, to a file.** A `sandbox.run` call running `/opt/tools/ml/bin/python` (numpy, librosa, soundfile and beat_this are there) reads the track and writes `viz/features.json` at the video frame rate: per frame, band energies (8 to 64 log-spaced bands from an STFT with a 2,048-sample window), RMS loudness and onset strength, plus beat times. Normalise each band to 0..1 by its own 95th percentile. Smooth with a fast attack and a slow release (1 frame up, 6 to 10 frames down) so bars rise at once and fall gently. Plot the file as a strip and look at it before any picture is made.
2. **Write the page or shader as a pure function of time.** For frame `n` the picture uses row `n` of the features file. No live audio analysis in the page: a capture is not real time, so a live analyser drifts. For `web.capture`, index by the seek time. For `glsl.render`, which takes no textures, bake the few driven values into the shader source as constant arrays. For `blender.render`, write the features as F-curves on custom properties and drive scale and emission from them.
3. **Still checks.** `web.snapshot` items (or `glsl.render {still}`) at a silent moment, a loud chorus frame and a quiet verse frame. They must differ clearly, and the silent one must be at rest.
4. **Lyric timing.** With the lyric as a text file, `audio.align` places every supplied word on the vocal (English; align the separated vocal, and lead each line in by 0.15 s); where it fails or is not in the image: `audio.transcribe` gives word times; match them to the supplied lyric line by line (edit distance) and take the times from the match, keeping the supplied spelling. Sung vocals over music transcribe poorly, so expect to fix lines by hand against the waveform. Write `lyrics/timing.json` (line, word, start, end).
5. **Lyric layout.** One or two lines on screen, 4 to 7 words a line, broken at sung phrases. Each word reveals at its start time (a colour wipe or a pop); the line leaves 0.2 s after its last word ends or when the next line starts. Lead each line in 0.15 s early so the eye arrives before the voice. Check with `measure.layout`.
6. **Render the full length once** with `web.capture` (leave `seconds` out) or `glsl.render` (up to 120 seconds a call). Join the untouched master to the picture with `ffmpeg.run`.
7. **Measure the follow.** A `sandbox.run` script over frames from `video.frames`: per-frame mean luma against the driving feature, its correlation and lag. Under 0.6, or a lag over one frame: branch the mapping gain or fix the frame index.
8. **Loop and extras.** For the short loop, pick a bar-aligned window, make every animated phase a whole number of cycles over it, and compare the frame after the last with the first using `measure.visual {expect: "same"}`.
9. **Verify.** `media.verify`, with the length equal to the track within one frame.

A worked source for the smallest version is in `examples/common/grid/audio-visualizer-and-lyric-video/` (written from reading, not run).

## Add complexity in this order

1. Cover art, title and one loudness-driven pulse.
2. A spectrum (bars, ring or line) from the band energies.
3. Beat accents: a flash or a camera bump on downbeats only.
4. Section changes: a palette or layout shift at each chorus.
5. A second reactive layer in another band (particles on the highs).
6. Lyrics by line, then by word.
7. The loop and the vertical version.

## Sub-kinds

- **Spectrum visualizer:** bars, ring or mirrored line. Steps 1 to 3 and 6.
- **Waveform or podcast audiogram:** a scrolling or static waveform with a progress head, a speaker photo and the spoken words from `audio.transcribe`; drive from RMS only; clean the voice with `audio.clean`.
- **Lyric video:** type is the picture; the mapping table shrinks to a pulse and a palette.
- **Karaoke:** a word-by-word wipe at sung time.
- **MIDI or piano-roll visualizer:** notes fall onto a keyboard; the drivers come from the MIDI file, so timing is exact. Best with music written here (`music.midi`, `music.render`).
- **Reactive 3D scene:** a looping Blender scene whose scale and emission follow baked curves.
- **Streaming-page loop:** 3 to 8 seconds, vertical, silent, no text.

**Timing comes from operations.** `music.beats` gives the beat grid with a frame number for each beat when you pass `fps`. For lyrics, `audio.separate` with `stems` set to `vocals` isolates the voice, and `audio.align` places the words you already have on it, so the lyric shows your spelling at measured times. Band levels for each frame still come from a short `sandbox.run` script over the song.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | Clean bars, rings and podcast audiograms; the highest-volume visualizer look. | nothing |
| Motion graphics (`motion-graphics`) | core | Designed layouts with cover art, title and reactive shapes; one template serves many tracks. | nothing |
| Kinetic typography (`kinetic-typography`) | core | The lyric video itself: word-timed type, one or two lines, pulse on the beat. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Displaced spheres and soft forms driven by bands; loop one bar-aligned cycle. | nothing |
| Pixel art (`pixel-art`) | core | Pixel bars and a small animated scene; standard for chiptune and game soundtrack uploads. | nothing |
| Shader and generative (`shader-and-generative`) | core | The native home: a fragment shader fed a feature texture, one row per frame. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | A looping scene whose emission and scale follow baked band curves; render one loop and repeat it. | nothing |
| Stylized 3D (`stylized-3d`) | works | Character or object bounce driven by the kick band; cheap enough for a full track. | nothing |
| Anime (`anime`) | works | The lo-fi stream loop: one drawn scene with small reactive parts (rain, lights, a tapping foot). | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Voxel bars and blocky scenes that grow with band energy; render cost is low. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | A small room or city whose windows and props light by band; popular for lo-fi and game music. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | A still painting with slow parallax and particles; the usual backdrop for ambient and classical uploads. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Handwritten lyrics drawing on in time; line boil paced to the tempo. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | A puppet host or avatar bobbing and mouthing over a podcast or song clip. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | A liquid blob wobbling with bass; expensive per frame, so render a short loop and repeat. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | ASCII or halftone spectrum; dot size follows band energy. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Oscilloscope and Lissajous figures, stacked waveform ridgelines. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | A CRT oscilloscope or old media-player skin; scan lines and bloom over simple bars. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two-colour bars and type; the palette is the whole design. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | A spinning record or tape reel with film texture; grain flicker tied to loudness. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Waveform and lyrics laid over filmed footage, type placed behind the subject with a matte. | nothing |
| Toon and cel (`toon-and-cel`) | rare | A cel-shaded mascot nodding to the beat beside the cover art. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | A painted loop with gentle loudness-driven light; little demand. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Cut-paper bars and shapes stepping on twos; charming, uncommon. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Engraved waveform or hatching that thickens with loudness. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Point clouds that scatter with the beat; a niche look. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Grid speed one cell a beat. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Hologram sub-look; no 3D needed. | nothing |

## Sound

The supplied master, untouched; nothing else. A podcast audiogram: voice cleaned to -16.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Picture follows sound | correlation and lag in `sandbox.run` | at least 0.6, lag within one frame |
| Rest in silence | picture property in silent seconds | within 2 percent of rest |
| Word timing | `lyrics/timing.json` against the reveal times | within 80 ms, never late |
| Lyric text | `measure.layout` | 5 percent safe margin, no overlap |
| Length | `media.verify {duration_s}` | the track's length within one frame |

`measure.audio_match` compares a sound with a sound or with words; it never compares picture with sound. `ffmpeg.run` offers none of FFmpeg's own visualizer filters, so even the plainest waveform comes from the page or shader.

## Notes from a recording (Basic Pitch)

When a song has no MIDI, a `sandbox.run` bash entry turns the audio into notes with Basic Pitch 0.4.0 (Spotify,
Apache-2.0) in `/opt/tools/sci/bin/python`, on the ONNX model inside its wheel:
`from basic_pitch.inference import predict; _, midi, events = predict("stem.wav")`. `events` lists start, end, MIDI
pitch, loudness and pitch bends; `midi.write("out/notes.mid")` gives the file for `music.midi` regions or a piano
roll. Run it on a separated stem (`audio.separate`) for a mixed song: on a full mix it hears drums and chords as
notes. Bound `minimum_frequency` and `maximum_frequency` (Hz) to the part's range: a synthesised C major scale
came back with two ghost notes from its overtones without them. Check a few notes against the bars before drawing.

## Not available yet

- Aligning supplied words to sung audio, and separating a vocal stem (for alignment, for a karaoke instrumental, for per-stem drivers).
- Song section analysis and a pitch line.
- Feature textures in `glsl.render`.
