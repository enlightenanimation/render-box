# 3D animated film: the stages, round by round

The pipeline page `docs/pipelines/animated-3d-film.md` lists the 15 stages a 3D animation studio works in. The studio
driver in `SKILL.md` runs the same film as 20 finer stage ids with signed gates. Each section below is one round of work
on the film's world: what it takes from the stage before, what it adds, the driver stage ids that do it, the measured
check that ends the round, and what the world holds when it ends. Stage skills hold the method; this page holds the order
and the joins.

## 1. Brief and premise (`brief`)
- **Purpose:** fix what is made, for whom, at what length and under which constraints.
- **Takes:** the request and any references.
- **Makes:** `brief.json`, `request.md`.
- **Driver stages:** `brief`.
- **Operations:** none; people decide and write files.
- **Settings:** runtime, aspect and delivery list written as numbers in `brief.json`.
- **Check:** the brief gate (`checks`): every constraint named and measurable.
- **World at end:** the brief and request, nothing else.
- **Failures:** a constraint written as a wish ("short", "punchy") that no later gate can measure.
- **Hosted:** none.
- **Questions:** How long, and for which screen? Who is it for? What must it never show?
- **Skill:** `render-studio-brief`.

## 2. Script and story (`script`)
- **Purpose:** find the premise, then write the script and its tempo to time.
- **Takes:** the locked brief.
- **Makes:** `premise.json`, `beats.json`, `ending_image.md`, `script/script.fountain`, `script/script.json`, table-read
  lines, `music/motif.mid`, `music/tempo_map.mid`.
- **Driver stages:** `premise` (lock, pairwise), `script` (lock), `theme-tempo` (checks).
- **Operations:** `audio.speak` for the table read.
- **Settings:** a lock is 3 of 3 voters.
- **Check:** script lock: the table read fits the runtime.
- **World at end:** the brief plus premise, beats, script, table read and tempo map.
- **Failures:** a script whose read time overruns the brief; the cure is cutting at the beats, not speeding the read.
- **Hosted:** speech for the table read.
- **Questions:** What is the one-line premise? What is the ending image? Is there dialogue?
- **Skill:** `render-studio-premise`, `render-studio-script`, `render-studio-score-sound`.

## 3. Story bible (`bible`)
- **Purpose:** write down the characters, places, props and world rules the whole crew works from.
- **Takes:** the locked script.
- **Makes:** `characters/<id>.json`, `relations.json`, `timeline.json`, `world_rules.json`, `props.json`, `locations.json`.
- **Driver stages:** `bible` (vote).
- **Operations:** none.
- **Settings:** every on-screen text must be a prop listed in `props.json` (`render-studio-frames-are-film`).
- **Check:** the bible vote passes.
- **World at end:** script plus the bible; every later stage names characters and props by these ids.
- **Failures:** a character or prop that appears in a board but not in the bible.
- **Hosted:** none.
- **Questions:** Who are the characters and what does each want? Which rule of the world must never break?
- **Skill:** `render-studio-story-bible`.

## 4. Design and look development (`design`)
- **Purpose:** design characters and sets and prove the look on one frame.
- **Takes:** script and bible.
- **Makes:** `look/style_preset.json`, `look/colour_script.json`, character and set sheets, plates.
- **Driver stages:** `look-dev` (vote).
- **Operations:** `image.edit`, `material.synth`, `blender.preview`.
- **Settings:** the palette and values are written into `style_preset.json` before any board.
- **Check:** look lock: the style frame is approved and its palette and values are written down.
- **World at end:** bible plus sheets, style preset and colour script.
- **Failures:** boards drawn before the look lock, which then disagree with it.
- **Hosted:** character sheet image; image from references.
- **Questions:** Which look, and which reference films? Which palette for each act?
- **Skill:** `render-studio-look-dev`.

## 5. Storyboard (`storyboard`)
- **Purpose:** decide every shot's length, framing, action and sound, then draw it.
- **Takes:** script, bible and look.
- **Makes:** `shots/<id>.json` (`studio.shot.v1`), `boards/<id>.png`, `boards/<id>.json`.
- **Driver stages:** `shot-cards` (vote), then `boards-<shot>` (vote of 3 candidates).
- **Operations:** `board.from_previs`, `svg.render`, `image.edit`.
- **Settings:** 3 board candidates per shot.
- **Check:** one frame per shot card, and the slide question passes on every frame.
- **World at end:** the look plus one shot card and one approved board per shot.
- **Failures:** a board that reads as a slide (cards, panels, captions); it fails before any vote.
- **Hosted:** image from references (storyboard frame from character sheet).
- **Questions:** How many shots? Which shot carries the turn of the story?
- **Skill:** `render-studio-shot-cards`, `render-studio-storyboard`, `render-studio-frames-are-film`.

## 6. Animatic (`animatic`)
- **Purpose:** cut the boards to the table read and temp sound, so the film's timing exists before any shot is made.
- **Takes:** boards and table read.
- **Makes:** `animatic/animatic.otio`, `animatic/cuts.json`, `animatic/locks.json`.
- **Driver stages:** `animatic` (lock, the owner approves).
- **Operations:** `story.compile`, `media.concat`, `measure.cuts`.
- **Settings:** after this lock, fixes land in per-shot stages; a fix above it reopens the lock and the owner's approval.
- **Check:** timing lock: `measure.cuts` matches the cut list and the animatic runs at the target length.
- **World at end:** boards plus the timed cut that every shot is made to.
- **Failures:** reopening the animatic late, which reruns every shot below it.
- **Hosted:** none.
- **Questions:** Does the cut play at the target length? Which shots may still change length?
- **Skill:** `render-studio-animatic`.

## 7. Model, surface and rig (`assets`)
- **Purpose:** build the characters, props and sets, shade them and rig them.
- **Takes:** designs and the locked animatic.
- **Makes:** `assets/<id>/<id>.glb`, `matte/<id>/plate.png`, rigs.
- **Driver stages:** `assets-matte` (vote), after every `previs-<shot>`.
- **Operations:** `rig.auto`, `rig.build`, `material.synth`, `model.preview`, `blender.check`.
- **Settings:** asset names follow the bible ids.
- **Check:** asset gate: `blender.check` passes and the turntable matches the design.
- **World at end:** the animatic plus every asset the shots need, checked.
- **Failures:** an asset built to a design the look lock did not approve.
- **Hosted:** 3D model from image.
- **Questions:** Which assets are heroes and which are background? Which characters speak on screen?
- **Skill:** `render-box-3d-assets`, `render-studio-assets-matte`.

## 8. Layout (`layout`)
- **Purpose:** place cameras, sets and characters for every shot and settle lenses and staging.
- **Takes:** the animatic and the assets.
- **Makes:** `previs/previs.blend`, `previs/camera/<id>.json`, clay frames, depth.
- **Driver stages:** `previs-<shot>` (vote).
- **Operations:** `previs.render`, `blender.preview`.
- **Settings:** clay frames at 16 samples or fewer; previs runs only for route A and E shots and any moving camera.
- **Check:** layout gate: framing matches the board; the layout playblast replaces the board in the edit.
- **World at end:** assets plus a camera and blocking for every shot that needs one.
- **Failures:** a camera that drifts from the board's framing without a note.
- **Hosted:** none.
- **Questions:** Which shots move the camera? Which lens for the wides?
- **Skill:** `render-studio-layout`, `render-studio-previs`.

## 9. Animation (`animation`)
- **Purpose:** record the voices, then animate the performances shot by shot.
- **Takes:** layout scenes, rigs and the table read.
- **Makes:** `voice/<line>/pick.wav`, caches, `face/<id>/mouth.json`, `face/<id>/mouth_frames.json`.
- **Driver stages:** `voice` (vote), then `animation-<shot>` (vote) for routes A, E and 2D.
- **Operations:** `motion.retarget`, `motion.spring`, `video.mocap`, `blender.preview`, `measure.motion`.
- **Settings:** voice takes come before animation, because mouths follow them.
- **Check:** animation dailies: blocking approved, then final.
- **World at end:** layout plus picked voice takes and animated caches per shot.
- **Failures:** lip sync animated to a scratch line that the picked take replaced.
- **Hosted:** speech; video from references (motion reference).
- **Questions:** Which takes are final? Which shots need hand animation and which mocap?
- **Skill:** `render-studio-voice`, `render-studio-animation`.

## 10. Effects, lighting and render (`lighting`)
- **Purpose:** add simulated effects, light each sequence and fix each shot's first and last frames.
- **Takes:** animated shots and the look.
- **Makes:** `lighting/lit.blend`, `lighting/ref/<id>_first.png`, `anchors/<id>_first.png`, `anchors/<id>_last.png`.
- **Driver stages:** `lighting-<shot>` (vote), `anchors-<shot>` (vote).
- **Operations:** `blender.render`, `cloth.sim`, `particles.cpu`.
- **Settings:** no video is paid for before that shot's anchors pass.
- **Check:** lighting dailies: key shots approved per sequence, and anchors pass before any video spend.
- **World at end:** animated shots plus lit scenes and approved anchor frames.
- **Failures:** paying for a generated shot whose anchors have not passed.
- **Hosted:** none.
- **Questions:** What is the light's motivation in each sequence? Which shots set the key?
- **Skill:** `render-studio-lighting`, `render-studio-anchors`.

## 11. Compositing (`compositing`)
- **Purpose:** make each final shot on its route and match shots to each other.
- **Takes:** anchors, lit scenes, voice takes.
- **Makes:** the shot file and its provenance receipt.
- **Driver stages:** `shots-<shot>` (vote of 2 candidates, 3 for acting).
- **Operations:** `ffmpeg.run`, `video.grade_match`, `matte.render`.
- **Settings:** route A is Cycles on CPU; routes B and C are generated; E is an in-engine element over a generated plate.
- **Check:** final frame gate: `measure.visual` within tolerance and the shot approved in dailies.
- **World at end:** every final shot with its receipt.
- **Failures:** identity drift on routes B and C; keep faces medium size or smaller and move a drifting character's
  shots to E or A.
- **Hosted:** video from first and last frames; video from references.
- **Questions:** Which route for each shot? Which faces are close-ups?
- **Skill:** `render-studio-shots`.

## 12. Edit and conform (`edit`)
- **Purpose:** replace the animatic shot by shot with finished shots and lock picture.
- **Takes:** final shots and the animatic.
- **Makes:** `edit/r<n>.otio`, `edit/cuts.json` (`studio.cuts.v1`).
- **Driver stages:** `edit-r<n>` (vote, pairwise); R3 is the picture lock.
- **Operations:** `media.concat`, `video.transition`, `measure.cuts`.
- **Settings:** reopening R3 reruns only score, mix and delivery.
- **Check:** picture lock: `measure.cuts` matches the cut list and the runtime.
- **World at end:** the locked cut.
- **Failures:** regenerating a whole film to fix one shot; change the earliest wrong file and let the rerun rule work.
- **Hosted:** none.
- **Questions:** Which revision is the picture lock?
- **Skill:** `render-studio-edit`.

## 13. Voice, score, effects and mix (`sound`)
- **Purpose:** score the locked cut, add effects and ambience and mix to the loudness target.
- **Takes:** the locked cut and the picked voice takes.
- **Makes:** `sound/cues.json`, `music/score.mid`, stems, `master.wav`, `mix_report.json`.
- **Driver stages:** `score-sfx` (vote), `mix` (lock, the owner approves).
- **Operations:** `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness`.
- **Settings:** the mix gate runs `studio/mix_gate.py`, listed in the stage's `code`.
- **Check:** mix gate: integrated loudness and true peak at the target (`audio.loudness`), dialogue lines checked
  (`audio.line_check`).
- **World at end:** the locked cut plus stems and the master mix.
- **Failures:** scoring before picture lock, so every cut change moves the cues.
- **Hosted:** music; sound effect.
- **Questions:** Which loudness target? Score or licensed track?
- **Skill:** `render-studio-score-sound`, `render-studio-mix`.

## 14. Grade, master and deliver (`grade-deliver`)
- **Purpose:** grade every shot to one look and write the delivery files.
- **Takes:** the locked cut and the master mix.
- **Makes:** `deliver/final.webm`, `deliver/qc_report.json`.
- **Driver stages:** `grade-deliver` (lock, the owner approves; every check reruns on the delivered bytes).
- **Operations:** `video.grade`, `video.grade_match`, `media.transcode`, `media.verify`.
- **Settings:** the look's ranges from `style_preset.json`.
- **Check:** delivery gate: `measure.grade` within the look's ranges and `media.verify` passes every delivery file.
- **World at end:** the delivered film and its report.
- **Failures:** checking the working file instead of the delivered bytes.
- **Hosted:** none.
- **Questions:** Which formats and platforms?
- **Skill:** `render-studio-grade-deliver`.

## 15. Review and dailies (`review`)
- **Purpose:** show each stage's work at a fixed rhythm and record notes and approvals against versions.
- **Takes:** versioned renders from every stage.
- **Makes:** a signed gate file per stage (`pipeline/gates/<id>.json`).
- **Driver stages:** every gate; the rules are in `render-studio-gates`.
- **Operations:** `media.evidence`, `measure.visual`.
- **Settings:** retry a failed stage up to 2 times, then bounce to the gate's earliest stage; after 2 bounces escalate.
- **Check:** each version is approved, or noted and sent back, before it feeds the next stage.
- **World at end:** a passing, signed gate for every stage.
- **Failures:** a review proxy taken into the conform as final; a gate signed by hand.
- **Hosted:** none.
- **Questions:** Who approves which stage? How often are dailies?
- **Skill:** `render-studio-review`, `render-studio-gates`.

## Sources
- Filmmaking Process pages, Walt Disney Animation Studios, https://disneyanimation.com/process/: the department order
  from story to final, with layout and review between departments.
- Blender Studio pipeline and artist guide (2023), https://studio.blender.org/tools/pipeline-overview/pre-production/storyboard:
  boards are replaced in the same edit by layout, animation playblasts and final renders.
- Animation Dailies Best Practices, CGWire (2026), https://blog.cg-wire.com/manage-dailies: the dailies rhythm.
