# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Cutting by ear to a tempo number drifts over a whole song; live recordings change tempo. Read every beat time into a map and cut to the map. Source: https://github.com/CPJKU/beat_this
- Running the beat tracker with its DBN option pulls in madmom, whose model files are non-commercial. Keep `dbn=False`. Source: https://github.com/CPJKU/beat_this#license
- Checking cuts after adding flash frames fails the check: `measure.cuts` reads a change that returns within two frames as a spurious cut, and it cannot see dissolves. Check the plain conform first.
- Re-encoding the song on every export changes the master. Mux the supplied file untouched and compare length to the frame. Source: https://ffmpeg.org/ffmpeg.html#Stream-copy
- Hoping an open song generator will hand back lyric timing: users report it gives none, so timing must come from alignment. Source: https://www.reddit.com/r/LocalLLaMA/comments/1quxtkj/
- One separation model for every stem gives weak vocals; people pick a model per stem. Source: https://www.reddit.com/r/audioengineering/comments/1pdl9ea/
- Rendering finished shots before the animatic is locked wastes the expensive frames. Lock pacing on held stills with the song under them first. Source: https://en.wikipedia.org/wiki/Animatic
- Animating on twos with beats on odd frames makes every hit one frame late. Quantise the beat map to the stepping before planning. Source: https://en.wikipedia.org/wiki/Inbetweening#Frame_frequency

## Common failures and their fixes

- **Downbeat one beat late.** Every cut feels early. Fix: compare the four phases by kick-band energy; re-run the plan from the corrected map.
- **A cut on every beat for three minutes.** The eye tires by the second verse. Fix: intervals per section, and hold the bridge.
- **Cuts drift late toward the end.** A constant tempo was assumed on a live-played song. Fix: use measured beat times, never `60 / bpm * n`.
- **Audio re-encoded or trimmed.** The master's first samples are lost and sync slips by a frame. Fix: mux with stream copy; check length within one frame.
- **Frame-rate mismatch.** Beats at 120 bpm fall every 12 frames at 24 fps but every 15 at 30; mixing sources shifts cuts. Fix: one frame rate in the plan, conform every shot to it before the cut.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From vanities/toaster-strudel/skills/skills/blender-music-video/SKILL.md (GPL-3.0, studied, nothing copied).**
- A music video rendered in Blender from a song, with one contract we lack: **the audio is analysed once into feature arrays at the video's frame rate, saved as a file, and the scene generator reads only that file.**
- One short-named folder a render holds: the generated scene, an optional look-development scene, the source WAV used for features and for the final mux, the feature file (for example at 24 frames a second), the generator script, and a note with the commands and what was verified.
- Step one is always to verify the source audio with a probe (duration, streams). If the song is itself code, render it by the supported offline route; never treat interactive playback as the source.
- The generator script is the source of truth; the scene file is its output.
- Agent loop: write source (generator script plus feature file in the world state), render (one trigger), judge.
- Ours: `media.probe` for the source; a `sandbox.run` step writes the feature file (band energies, onsets, beat times per frame) once; `blender.render` reads it; `media.join` or `ffmpeg.run` muxes the same WAV. The fixed file name and frame-rate-aligned arrays are the addition. Beat and section times still have no operation of their own.
- Does not transfer: its Strudel render tools.

**From Dracowyn/ai-music-video-skill (MIT, licence file read).**
- Vocabulary for timing shots to a song, which our skill should adopt:
- **Everything is a file.** Each step writes a file the next reads: a taste note, audio analysis, lyrics with times, a storyboard, a shot list. Agents read files, not memory.
- **Anchor**: how a time is derived, either a lyric (line or word) or a beat, plus a snapping rule. Every cut and every on-screen event names its anchor.
- **Reads**: what the viewer must understand in a shot, in order, each with its own time. A shot with more reads than its length allows is cut or split.
- **Out**: how a shot hands over to the next.
- **Running device**: one element that carries progress through the whole video (a counter, a meter, a countdown), as an overlay or a prop.
- **Motif**: a simple graphic that recurs and carries transitions.
- **Fan out, judge, merge, fix**: research, lyrics, storyboard and animation each run as several independent drafts, judged through different lenses, merged from the best, then edited by a critic; the person gives a few notes at gates.
- Three routes: editorial (performer-led songs; generated plates and clips with a code overlay; many type modes), narrative (a character with a story, all code in one world, one karaoke band or none) and plates (abstract or essay songs, all code, a new visual idiom per section, where the lyrics are the graphics).
- Alignment precision is chosen by use: line level for layout only, word level for captions and most cuts, syllable level for karaoke wipes and per-letter hits.
- Start animating on approximate timings at once; replace them when the beat grid and lyric alignment are done. Check that stems share one timebase before fitting the grid.
- Render with a pure function of time (a page that draws any time t when asked), review with one contact sheet a shot and one hand-off sheet at every cut.
- A taste file (concept, motion, colour and type roles, a list of clichés to avoid, the director's words verbatim, a revision log) is read by every judge and animator; a late requirement is broadcast to every downstream step.
- If singing is on screen, how lip sync was made decides how it is checked: a sync measurement means nothing when the mouth was fitted to the track afterwards.
- Agent loop: define the look (taste note, route), write source (files), judge and compare (drafts and judges on the tree of states), add complexity.
- Ours: anchors map to `audio.transcribe` word times and to beat times; `measure.cuts` checks planned cut times against the render; `image.sheet` makes the contact sheets; `web.capture` already draws a page at a sought time; the drafts-and-judges pattern is `world_branch` plus `world_compare`.
- Does not transfer: its generated-video services.
- Re-read the beat map after `audio.stretch`. Otherwise: cuts timed on the old beats drift by the ratio, a quarter beat a bar at 1.0625. Source: audio.stretch's measured report; Signalsmith Stretch README.
- Read melody notes from a separated stem with Basic Pitch. Otherwise: cuts land on drum hits the full mix makes look like notes.
- Read both gaps in `out/master.json` after `audio.master_match`. Otherwise: a reference far louder than the mix pumps it unseen.
