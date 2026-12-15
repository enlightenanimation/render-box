---
name: render-box-social-short-with-captions
description: Cut a vertical short of 9 to 60 seconds with a hook in the first frame, word-timed captions, punch-ins, inserts, beat-synced cuts and a mix at social loudness - from a recording, from clips and stills, or from a script with a designed voice. Use it for "a vertical ad", "turn this podcast into shorts", "UGC-style product clip", "a faceless short with voice and text", "a beat-synced edit", "add subtitles like CapCut", "reels, TikTok, 9:16, b-roll, clipping". Not for a presenter piece shot for the purpose or an acted scene.
---

# Social short with captions

Use it for: a vertical ad of 9 to 30 s; a creator-style clip where a person shows a product; a long recording repurposed into several short cuts; a beat-synced edit of stills or clips; a faceless short with voice, text and inserts. Send a presenter piece made for the purpose to `render-box-talking-presenter` and an acted scene to `render-box-scene-with-people`.

## What done looks like

- 9:16 at 1080x1920, 9 to 30 s (up to 60 for repurposed speech).
- The first frame carries the hook as large text; the first 5 s state the topic and leave one question open.
- Something changes on screen every 2 to 3 s: a cut, a punch-in, an insert or a caption beat.
- Captions are word-timed from the transcript, in the middle safe band, never under the platform's interface.
- The payoff the hook promised is on screen; the end is abrupt or loops into the first frame; one call to action.
- Speech is level (-14 LUFS integrated, true peak at most -1 dBTP) and the music sits under it.

## Define the look first

Write the hook line and the payoff before anything else, then a beat list: time, what is seen, what is said, what text is on screen. The style applies to the caption and insert design only; the footage keeps its own look.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Footage with VFX, sub-look Word-by-word caption video: goal: A 20-second vertical clip that states its point in the first two seconds · look: filmed plate keeps its own grain and light; any changed face matches the plate's grain and colour; no edge shimmer around the changed region; 9:16 frame, first cut before 1.5 s; one to three caption words at a time, each on its sound · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.cuts`: first cut before 1.5 s and none longer than 4 s; `measure.layout`: captions outside top 14, bottom 35, side 6 per cent; `sound.measure`: -14 LUFS within 1, true peak under -1 dBTP; then seen: it reads at phone size and nothing looks unfinished · judge at: seconds 0.5 and 1.5 and every cut · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-social-short-with-captions`; the style file, here `docs/styles/footage-with-vfx.md`; `render-box-sound-synthesis` (for `sound.measure`); `render-box-vision-measure` (for `measure.cuts`, `measure.layout`); `render-studio-shots` (for `ffmpeg.run`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with social short with captions"}`; `docs_list {q: "what number passes for social short with captions"}`; `docs_list {q: "what should I do first on social short with captions"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/cuts.py` · `src/recipe.yaml` · `src/conform.json` · `src/captions/index.html` · `assets/talk.mp4`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `ffmpeg.run` with the conform arguments kept in `src/conform.json` as saved in the recipe; it writes the rough cut at 9:16. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At seconds 0.5 and 1.5 and every cut: `measure.cuts`: first cut before 1.5 s and none longer than 4 s; `measure.layout` with `safe_zone` set to the destination (`reels`, `shorts`, `tiktok`, `pinterest`, or `generic_9x16` for several; the margins, each platform's source page and the day it was read are in `worker/safe_zones.json`, and a captions composition places its words inside the same box): for reels, captions outside top 14, bottom 35, side 6 percent; `sound.measure`: -14 LUFS within 1, true peak under -1 dBTP. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 transcript and keep ranges, check: keep ranges hold every kept sentence whole · 2 rough cut at 9:16, check: first cut before 1.5 s; none longer than 4 s · 3 captions with word times (lookup), check: each word lit within 2 frames of its time; captions in the safe area · 4 inserts and the style pass (lookup), check: no insert covers the mouth or a caption · 5 music and sound hits (lookup), check: music 12 dB or more under speech · 6 mix and checks (lookup), check: -14 LUFS within 1; peak under -1 dBTP. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for b-roll, hooks and reaction shots. Not for captions, on-screen text or the cut timing: use the code route (captions, type, cut). Hosted route: hook and b-roll shots (video from text or references) > captions, type and cut in Render Box.

## Steps

1. **Transcript.** `audio.transcribe {audio, language}` gives each word's start, end and probability. Read the low-probability words yourself. If steady noise lies under the speaker, run `audio.clean` first; if music, a crowd or traffic does, run `audio.isolate_voice` and transcribe its `out/voice.wav`, keeping `out/background.wav` to mix back lower. Transcribe the cleaned voice.
2. **Pick and cut.** Write `edit/cuts.json` as a list of `{input, in_s, out_s}`. Condense a long recording to its most active moments. Join with `media.concat` at 1080x1920. Reframe wide footage before any caption work, with an `ffmpeg.run` crop that follows the face (the face box from `video.pose_track`, or a mask from `video.segment`). Check with `measure.cuts`. One branch per cut version.
3. **Voice, when there is none.** `audio.speak {script, language, seed}` with a designed voice, checked with `audio.line_check`.
4. **Beat sync.** Either write music to the cut: give `score.from_cuts {fps, hits}` the hit frames (or the word-in times when words drive the timing) and render the tempo map with `music.render`. Or cut to an existing track: read its beats in a `sandbox.run` script and use the measured beat times, never 60 divided by the tempo; one cut per beat or half beat, the first cut before 0.5 s.
5. **Captions, hook text and inserts.** Reframe wide footage first with `video.reframe` (it follows the face and keeps `crop_path.json` to edit), so text sits on the final frame. One page (`render-box-pages`) reads `transcript.json` and the beat list. Send `web.snapshot` items at the hook, the middle and the end, then one `web.capture` of the whole piece with no `seconds`: a 60 s vertical page took 60 s whole and three and a half minutes split in six. Check with `measure.layout` on the page's layout file. Branch per caption style.
6. **Mix.** `mix.build` with the dialogue lane high-passed at 80 Hz, de-essed and compressed about 3:1, the music ducked 10 to 14 dB under speech with a 150 ms release, profile social. Caption accents are under 80 ms and 12 dB under the voice. Check with `sound.measure`.
7. **Variants.** Several hooks over one body: change only the first beat, send the variants as items of one call, and compare them.

A worked source for the smallest version is in `examples/common/grid/social-short-with-captions/` (written from reading, not run).

## Add complexity in this order

1. Captions on one clip.
2. Cuts on word gaps.
3. Punch-ins.
4. Inserts and hook text.
5. Beat sync.
6. A person altered (a replaced line or face), which brings the consent and labelling rules of `render-box-identity` with it.

## Sub-kinds

- **Vertical ad:** hook, product, proof, one call to action.
- **Creator-style product clip:** a person shows the product; keep the handheld look.
- **Repurposed long recording:** several cuts from one transcript; each stands alone.
- **Beat-synced edit:** stills or clips on measured beats.
- **Faceless list short:** a designed voice from `audio.speak`, text and inserts. A synthetic voice is often dull above 8 kHz and gains from a gentle high shelf.
- **Before and after:** two states with a wipe; the after is the payoff.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Motion graphics (`motion-graphics`) | core | Captions, hook text, lower thirds and stat cards are motion graphics. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Word-timed captions are kinetic type; transcript words drive every beat. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | The base case: filmed clips cut, reframed, captioned and levelled. | none: `video.reframe` follows the face, and `safe_zone` names the destination for it and `measure.layout` |
| Photoreal 3D (`photoreal-3d`) | works | Product renders as inserts between captioned beats. | nothing |
| Stylized 3D (`stylized-3d`) | works | Rendered character or product inserts. | nothing |
| Toon and cel (`toon-and-cel`) | works | Cartoon inserts and stickers over the cut. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Collage frames and torn-paper captions are a common short look. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Scribble annotations over footage. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Puppet narrator over a faceless short. | nothing |
| Flat vector (`flat-vector`) | works | Icon inserts and flat explainers. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Glitch hits on beat-synced cuts. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Film-look treatment on creator footage and archive repurposing. | nothing |
| Anime (`anime`) | rare | Edits of drawn footage; rights to the footage are the limit. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Retro inserts as a gag. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | Explainer inserts. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Inserts only. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Inserts only. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Inserts only. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Background loops under text. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Product gloss inserts. | nothing |
| Pixel art (`pixel-art`) | rare | Game-style overlays. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Treatment for a beat or two. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Background loops under text. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Graded treatment. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Captions get outline and hard shadow. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | One object, one move, captions in an interface frame. | nothing |

No fit: Plotter and geometric line art, Splat and scanned reality.

## Sound

Voice up front and compressed, a trending-style bed ducked 12 dB under speech, whoosh and pop accents on caption changes; -14, first sound before 0.3 s.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Caption and hook text | `measure.layout` | middle safe band, contrast, minimum font size, no overlap |
| Cuts | `measure.cuts {cuts, tolerance_frames: 2}` | on the plan; hard cuts only |
| A spoken line | `audio.line_check` | word error and onset inside its limits |
| Loudness | `sound.measure {target_lufs: -14, max_true_peak_dbtp: -1}` | inside tolerance |
| Pace | beat list | a change every 2 to 3 s; first sound before 0.3 s |
| Delivery file | `media.verify {width: 1080, height: 1920}` | as asked |

## Not available yet

- Aligning a known script to the audio so captions carry the script's spelling: `audio.transcribe` recognises words, so correct its spelling against the script by hand.
- Separating a voice from music under it, and a de-reverb or bandwidth repair for phone recordings.
- A beat-reading operation and a face-following reframe as one operation: both are scripts today.
- A cloned real voice for a faceless short, and provenance marks for altered people.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the footage and `look.md` · check: the target is written first, for example a hook in the first frame and captions timed to words; `world_files` lists every path the recipe names · search: "social short", "social short"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the look is fixed: type, colour and caption style in `look.md` · search: "define the look", "captions style"
3. **Transcribe** · ops `audio.transcribe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: words timed · search: "transcribe", "word timing"
4. **Cut and reframe** · ops `video.reframe` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: vertical frame · search: "reframe", "vertical"
5. **Lay out the parts on trunk** · ops `ffmpeg.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `video.reframe` · world `world_branch {world_id, name}` per part: `cut`, `captions`, `music` · check: `cut` writes `short/cut.json` (the cut); `captions` writes `short/captions.json` (captions); `music` writes `short/music.json` (music); each passes its own check alone · search: "captions", "vertical"
7. **Assemble by merge** · ops `ffmpeg.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge captions"
8. **Branch and compare** · ops `video.reframe` · world `world_branch {world_id, name}` per alternative (two hooks), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "hook"
9. **Verify** · ops `measure.layout`, `measure.cuts` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "social short delivery", "delivery"
### Assemble by merge
Merge cut, then captions, then music. Type `edit/timeline.json` `timeline` in `world.types.json`: clips merge by id, and two clips overlapping on one exclusive lane is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: word timing is the transcript's: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two hooks) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
## Echoing room (audio.clean method wpe)

A take recorded in an echoing room: run `audio.clean` with method wpe first (wpe_taps 20 to 30 for a long room) and then a second call with deepfilternet3 or ffmpeg_afftdn for the noise; WPE removes late reverberation, never noise, and one channel takes a little of the room away (about 1 to 2 dB of late energy on a 0.6 s room), not all of it. Check by ear on the pauses after phrases. Source: https://github.com/fgnt/nara_wpe (MIT).
