---
name: render-box-music-video
description: Make a film cut to a song - a performance, concept, narrative or animated music video, a score-first piece where the music and the picture are written together, or a fast vertical edit that hits on the beat - with every cut taken from a measured beat map and the supplied master left untouched. Use it for "make a music video for my song", "cut these clips to this track", "an anime-style video for this chorus", "a 20-second vertical edit that hits on the beat", "write a song idea and make the film with it". Not for graphics driven by the audio signal, lyric type as the picture, or a story film that merely has a score.
---

# Music video

Use it when a song sets the timing of a directed film. Send graphics driven by the audio signal and lyric type to `render-box-audio-visualizer-and-lyric-video`, a story film that merely has a score to `render-box-short-film`, and a captioned talking clip to `render-box-social-short-with-captions`.

## What done looks like

- One film exactly as long as the song's master (or the agreed excerpt), 1920x1080, 24 or 30 fps, H.264 with AAC at 48 kHz. One 1080x1920 cut-down of the first chorus, 15 to 30 seconds.
- The sound is the supplied master, untouched: same length, same loudness. A track written here is mixed to -14 LUFS integrated with true peak at or under -1 dBTP; to make it sit beside a released song, master it to that song with `audio.master_match` and read `out/master.json`'s gaps.
- At least 80 percent of hard cuts fall within one frame of a beat, and every section change (verse to chorus) carries a cut within one frame of its downbeat. `measure.cuts` passes against the planned cut list.
- No shot is shorter than 8 frames or longer than 8 bars unless the plan says so. `media.verify` decodes the whole file.

## Define the look first

1. **The song:** the supplied master, or one written here. Its length, tempo, metre and key. Never start from a draft mix: every cut time depends on it.
2. **The beat map** (`song/beats.json`): beat times, downbeat times, bar numbers. And the section map (`song/sections.json`): intro, verse, chorus, bridge, outro with start and end seconds.
3. **The style:** one style of the grid. It sets the frame rate and the stepping (toon on twos means cuts land on even frames only).
4. **The kind** (see the sub-kinds): performance, concept, narrative, animated.
5. **The shot plan** (`edit/plan.json`): for each section a look or location, a cutting interval in beats, and the shots. Default intervals: intro 4 beats, verse 2, pre-chorus 1, chorus 1 with half-beat bursts on fills, bridge 4 to 8, outro 4.
6. **From the person:** the master, the right to use it, the lyrics if any are seen, footage or a face if a performer appears.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Toon and cel, sub-look Animated narrative video: goal: A cartoon band plays the whole song in a garage · look: line and flat colour, two tones per surface; animation on twos at 24 fps; pose changes land on beats; one palette per song section; cuts every 2 to 8 beats · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.cuts` on the plain conform: no missed or spurious cut at tolerance_frames 1; every cut on an even frame; `media.probe`: video length within one frame of the song; then seen: it reads at phone size and nothing looks unfinished · judge at: every planned cut and bars 1, 9 and 17 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-music-video`; the style file, here `docs/styles/toon-and-cel.md`; `render-box-identity` (for `video.lip_sync.sharp`); `render-box-join-subtitles-package` (for `media.probe`); `render-box-vision-measure` (for `measure.cuts`); `render-studio-shots` (for `ffmpeg.run`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with music video"}`; `docs_list {q: "what number passes for music video"}`; `docs_list {q: "what should I do first on music video"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/beats.py` · `src/plan_cuts.py` · `src/cuts.json` · `src/conform.json` · `src/shots/shot_01.py` (one source a shot) · `assets/song.wav`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `ffmpeg.run` with the conform arguments kept in `src/conform.json` as saved in the recipe; it writes the plain conform under the song. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At every planned cut and bars 1, 9 and 17: `measure.cuts` on the plain conform: no missed or spurious cut at tolerance_frames 1; `media.probe`: length within one frame of the song. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 beat map and section map, check: beats and sections agree with a click by ear · 2 cut plan on beat frames, check: every cut on a beat frame and an even frame · 3 animatic of held grey stills under the song (lookup), check: animatic length within one frame of the song · 4 shots in the final look (lookup), check: shots match the look frame; cut times unchanged · 5 beat accents and effects, then the untouched master muxed (lookup), check: accents within 1 frame; the master audio untouched. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for performance and story shots cut to the song. Not for the beat grid, the cut points or lyrics on screen: use the code route (beat analysis, cut, type). Hosted route: character sheet > shots (video from references) > beat-timed cut and type in Render Box. Chain: [render-box-character-sheet-from-references](../render-box-character-sheet-from-references/SKILL.md).

## Steps

1. **Measure the song.** Call `music.beats`, then `music.sections` with its `out/beats.json`. When that grid is wrong (double or half time, free time), a `sandbox.run` call runs `/opt/tools/ml/bin/python` on a script that calls Beat This! (`File2Beats(checkpoint_path="final0", device="cpu", dbn=False)`) and writes beats and downbeats to `song/beats.json`; librosa and soundfile are in the same interpreter. Confirm the downbeat phase in the same script: of the four phases, the one with the most energy in the kick band (40 to 120 Hz) at its downbeats wins. If two phases tie, the song has a pickup: branch and try each.
2. **Map the sections.** In the same script, compute a chroma self-similarity matrix, take boundaries at novelty peaks snapped to the nearest downbeat, and label by repetition (the most repeated high-energy block is the chorus). Write `song/sections.json`, draw it as a strip under the waveform, and correct it by reading the strip.
3. **Write the plan.** From sections and beats, write `edit/plan.json` with every cut time taken from the beat map, never typed by hand. Snap each cut to the frame grid: `frame = round(t * fps)`; on twos, to even frames.
4. **Board it.** One still per shot in the chosen style (`web.snapshot`, `blender.preview` or `svg.render`), laid out with `image.sheet` in section order. A weak board: branch the look, not the timing.
5. **Animatic.** Hold each still for its planned length, join with `media.concat`, lay the song under with `ffmpeg.run`. Run `measure.cuts` with the planned cut list. This is the first watchable version; fix pacing here, where it is cheap.
6. **Make the shots,** longest first: `blender.render` for 3D, `web.capture` for page and canvas work, `glsl.render` for shader passages, `puppet.render` for cut-out performers, `video.lip_sync` on a filmed or generated face for sung lines; in a close-up, `video.lip_sync.sharp` on the whole shot with the vocal as `audio` (read the `render-box-identity` skill first: the same consents, try the light route first, read `join_flicker` and `closure` in its report). Render each shot with handles of 6 frames at both ends.
7. **Put movement on the beat inside shots.** Pass beat frames into the shot's source as data: a camera push that ends on a downbeat, a light flash on the snare, a pose change on beat 1. Not every accent should be a cut.
8. **Conform.** `media.concat` with the in and out times from the plan, then join the untouched master with `ffmpeg.run` (audio stream copied where the container allows). Run `measure.cuts` again on the plain conform, before any flash frame, glitch burst or texture is laid over it.
9. **Cut-down.** Re-frame the first chorus to 1080x1920: re-render with a vertical camera where the source is ours, crop only as a last resort. Fade the audio 0.3 s in and out.
10. **Verify.** `media.verify`; `media.probe` for a length equal to the master within one frame; `sound.measure` for peak.

**Score-first:** when the song is written here, write MIDI with `music.midi`, render it with `music.render`, and mix with `mix.build`. The beat map is then exact, read from the MIDI tempo map, and steps 1 and 2 are a file read. Each note can drive picture directly as a keyframe list. `score.from_cuts` covers the reverse case: a tempo that fits a locked cut.

A worked source for the smallest version is in `examples/common/grid/music-video/` (written from reading, not run).
11. **Fit the song, never cut it blind.** When an edit, a dub slot or a cut-down needs the track a little longer or shorter, or in another key, call `audio.stretch` (`duration_ratio` output over input, `semitones`) and read `out/stretch.json`: the measured ratio must match the ask and `semitones_measured` must stay near 0 for a pure length change. Then re-measure the beats with `music.beats` on the new file: every cut time moves by the ratio. Keep a ratio between 0.8 and 1.25 for music with vocals; beyond that the voice smears. audio.stretch is Signalsmith Stretch through python-stretch 0.3.1.

## Add complexity in this order

1. Stills cut on bar lines under the song (the animatic).
2. A cutting interval that changes by section.
3. Moving shots replacing stills, longest shots first.
4. Movement inside shots landing on beats.
5. A new look at each chorus.
6. Lip-synced performance or sung-line close-ups.
7. Transitions on fills (whip, flash frame, match cut), at most one kind per section.
8. Grade per section; the vertical cut-down.

## Sub-kinds

- **Performance:** a singer or band on screen. Needs lip sync on the vocal and a face check (`face.readback`). Cut on phrases, not only beats.
- **Concept or abstract:** imagery, no performer. Sections carry the change; most accents are movement, few are cuts.
- **Narrative:** a small story across the song. Story turns sit on section boundaries; the bridge takes the turn.
- **Animated (anime, toon, pixel):** frame stepping sets the smallest cut unit; impact frames go on downbeats.
- **Score-first:** music and picture made together from one MIDI file.
- **Fast vertical edit:** 15 to 30 seconds, one cut per beat or half beat, first cut before 0.5 s.

**Beats and sections come from operations.** `music.beats` writes the beat grid and a click track to check bar 1 by ear; give its `out/beats.json` to `music.sections` so section boundaries land on bar lines. For sung words, `audio.separate` (vocals) then `audio.align` times the lyric you already have. Cut on the `frame` of a beat and confirm with `measure.cuts`.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | Dance and performance cycles from the motion library retimed so footfalls land on beats. | nothing |
| Toon and cel (`toon-and-cel`) | core | Animate on twos; cuts land on even frames, so snap the beat map to the two-frame grid. | nothing |
| Anime (`anime`) | core | The anime music video: impact frames and smears on downbeats, held poses through verses, lip flaps on sung lines. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | core | Shoot on twos or threes; every pose change sits on a beat subdivision, which stop-motion makes very visible. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | A puppet performer: mouth shapes from the vocal, limb poses keyed on beats, backgrounds swapped per section. | nothing |
| Motion graphics (`motion-graphics`) | core | Designed scenes timed to bars; every move ends on a beat. The usual route for electronic and pop releases. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Words as the performers: scale and cut type on the beat, one phrase per bar. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Soft bodies and loops that pulse with the kick; each section gets a new material world. | nothing |
| Pixel art (`pixel-art`) | core | Chiptune and lo-fi: low frame rate animation, parallax scrolls, palette swaps on section changes. | nothing |
| Shader and generative (`shader-and-generative`) | core | Whole passages as one shader with beat times as uniforms; cuts are scene switches inside the shader. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | core | Datamosh-style tears and channel splits fired on snares; overuse tires fast, so fire on accents only. | nothing |
| Analog film and archive (`analog-film-and-archive`) | core | Super 8 and VHS texture over performance or archive footage; flash frames and light leaks on beats. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | Filmed performance with added effects; effect hits are timed from the beat map, not placed by eye. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Costly per frame, so plan long takes and let lights and camera hit beats rather than cuts. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Low render cost allows a full-length 3D video; affine wobble and low frame rate suit lo-fi and chip music. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Ballads and ambient tracks: slow parallax moves across paintings, dissolves on section changes instead of hard cuts. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Rotoscope-style line over simple motion; redraw (boil) every two or three frames, cuts on bars. | nothing |
| Flat vector (`flat-vector`) | works | Shape scenes that change on bars; cheap to render at full song length. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Slow refractive forms for ambient and pop; high render cost, so keep shots long and few. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | A post look over footage or 3D; dot size or threshold can follow loudness. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Two or three colours for the whole video, one accent colour reserved for the chorus. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | One diorama per section with objects popping in on beats; a fixed camera limits cutting. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Slow, flowing songs; brush texture boils on a fixed step, so tie the boil rate to the tempo. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Suits folk and dark acoustic tracks; hatching density can swell with loudness. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Line drawings that draw on in time with phrases; minimal and electronic music. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Fly-throughs of a scanned place with camera moves ending on downbeats; a striking but narrow look. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Synthwave sub-look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Drive emission strength from the beat list. | nothing |

## Sound

The supplied master, untouched; no added effects unless the artist asks; our own song mixed to -14.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Cuts on beats | `measure.cuts` against the plan | 80 percent within one frame; every section change on its downbeat |
| Shot length | the plan | 8 frames to 8 bars |
| Length | `media.probe` | the master's length within one frame |
| Own track loudness | `sound.measure` | -14 LUFS, true peak at or under -1 dBTP |

`measure.cuts` reads hard cuts only: it cannot see a dissolve, and a picture change that returns within two frames (a flash or impact frame) counts as a spurious cut.

## Notes from the track (Basic Pitch)

To cut or animate on the melody rather than the beat, read the notes of a separated stem with Basic Pitch in `/opt/tools/sci/bin/python` (`basic_pitch.inference.predict`, ONNX on CPU): each event has its start, end and MIDI pitch, so a cut can land on a held note or a rise. Basic Pitch is the basic-pitch 0.4.0 package in `sandbox.run`'s science venv.

## Not available yet
- A beat operation and a section operation: both run as scripts in `sandbox.run` today and their output needs a look before it is trusted.
- Separating a vocal or drum stem (cleaner lip sync, sharper beats), and aligning sung words to their times.
- Mastering a track written here to match a reference track.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the track and `look.md` · check: the target is written first, for example cuts land on beats within one frame; `world_files` lists every path the recipe names · search: "music video", "music video"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the look in `look.md` · search: "define the look", "music video"
3. **Beats and sections** · ops `music.beats`, `music.sections` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: beats and sections read · search: "beats", "sections"
4. **Shots** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each shot covers its section · search: "shots", "sections"
5. **Lay out the parts on trunk** · ops `ffmpeg.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per part: `verse`, `chorus`, `bridge` · check: `verse` writes `mv/verse.json` (verse shots); `chorus` writes `mv/chorus.json` (chorus shots); `bridge` writes `mv/bridge.json` (bridge shots); each passes its own check alone · search: "beat sync", "song"
7. **Assemble by merge** · ops `ffmpeg.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge sections"
8. **Branch and compare** · ops `sandbox.run` · world `world_branch {world_id, name}` per alternative (two cuts), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "cut"
9. **Verify** · ops `measure.cuts`, `media.probe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "music video delivery", "delivery"
### Assemble by merge
Merge in song order: verse, chorus, bridge. Type `edit/timeline.json` `timeline` in `world.types.json`: clips merge by id, and two clips overlapping on one exclusive lane is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: the beat grid is trunk's: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two cuts) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
