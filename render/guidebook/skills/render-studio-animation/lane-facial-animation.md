# Facial animation: lane toolkit sheet: what Render Box does today, and what is not available yet

The lane covers giving a head the shapes or bones it needs, turning a voice or a performance into face motion, and blinks, gaze and expression. Lip sync on filmed faces belongs to the lip sync lane.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `face.from_audio` | NVIDIA Audio2Face-3D on a GPU: 52 ARKit curves, 16 tongue curves, jaw transform and eye rotations from audio up to 120 s, with optional emotion keys. | No mouth-shape cues (the six to nine drawings 2D and toon need); three fixed identities; GPU only. |
| `human.build` | Every body it builds carries the 52 ARKit shape keys, so `face.json` keys straight on. | Only its own realistic heads. A supplied or stylized head has no shapes. |
| `face.readback` | Reads a rendered face back with a landmark model to check the mouth moves with the line. | Human-like faces only; unreliable on anime and cut-out faces. |
| `puppet.render` | Mouth sprites picked by thresholds on one channel (default `jawOpen`), a blink sprite. | Open-amount only: it cannot tell M from O from F; no brows or eye direction. |
| `video.pose_track` | Face landmarks and blendshape scores from video. | No solver that writes rig keys from them. |
| `video.portrait_animate`, `video.lip_sync` | Move a still or filmed face. | Pixel methods on human faces; not rigs. |
| `audio.transcribe`, `audio.dialogue_time` | Word timings from audio. | Words, not mouth shapes. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Rhubarb Lip Sync** (MIT / bundled acoustic model under BSD-style terms): `face.visemes`: timed mouth shapes (6 or 9) from a voice take and optional script. Proposed as: new operation wrapping a program already on PATH in `sandbox.run` (amd64). Size: small. Spec `05-face-visemes-rhubarb`.
- **Viseme mixing table (from Cats Blender Plugin) and blink and gaze rules** (MIT (table with credit)): full viseme set from three sculpted shapes; blinks and eye leads by rule. Proposed as: skill text and data. Size: 0. Spec `06-viseme-table-and-face-rules`.
- **TalkingHead** (MIT): a 3D talking presenter in a page from a GLB with ARKit or viseme shapes. Proposed as: skill. Size: small. Spec `talkinghead`.
- **LAM Audio2Expression** (Apache-2.0 / Apache-2.0 (speech encoder wav2vec2-base-960h, Apache-2.0)): second engine for `face.from_audio` with open weights, possibly on CPU. Proposed as: wider operation. Size: 0.79 GB with encoder. Spec `16-face-from-audio-lam`.
- **VRM Add-on for Blender and three-vrm** (MIT (and GPL in the add-on) / n.a.): the anime face contract: five vowels, blink, look-at. Proposed as: Blender extension; skill. Size: small. Spec `09-vrm-addon`.
- **Montreal Forced Aligner** (MIT / per-language models vary): phoneme timings when the script is known, for languages Rhubarb handles badly. Proposed as: package, later. Size: 0.1 to 1 GB. Spec `montreal-forced-aligner`.

Found and licence-clear, with no spec written yet:

- **Mesh Expression Retargeter** (GPL-3.0; 0): `face.shapes_from_template`: copy the 52 shapes or a viseme set from a template head to any head. No spec yet.
- **Mouth-cue support in `puppet.render`** (own code; 0): pick sprites by cue name, plus brow and eye channels. No spec yet.
- **LivLiv Player** (Apache-2.0; small): layered PSD, VRM or PNG avatar that blinks, turns and talks in a page. No spec yet.
- **Kalidokit solvers** (MIT; 0): `face.from_video`: head, eye and mouth values from landmarks onto a rig. No spec yet.
- **Face Shape Key Rig, or our own sprite face** (GPL-3.0-or-later; 0): drawn mouths and eyes on a 3D head from the same cue file. No spec yet.
- **SKkeeper method** (GPL-3.0 (method only); 0): apply modifiers and keep shape keys. No spec yet.
- **live2d-forge verify gates** (MIT; 0): pixel checks for a rigged 2D avatar. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### EL4CTEO/blender-skills/skills/blender-facial-shapekeys/SKILL.md (MIT)

- First decide the face contract: shapes for tracked expression and lip sync, bones for jaw and gaze rotation, or both. Never move the jaw in a bone and a shape at once.
- Creating the 52 or 15 named channels gives EMPTY keys. Report per key the largest vertex offset; zero means unsculpted. A non-zero offset can still be one stray vertex, so look at the image.
- `shape_key_add(from_mix=False)` starts from the Basis; `from_mix=True` captures the current mix. Author one expression at a time with all others at 0.
- Split a symmetric key into Left and Right across local X=0 with a blend band (their example 0.015 units); +X is the character's left. Check that Left plus Right equals the source.
- Mirror by position only on symmetric meshes; otherwise use a correspondence map.
- Verify at neutral, 50% and 100%, opposing sides, and pairs (blink with squint, jaw open with smile). A blink closes at the lid margin and follows the eyeball.
- Delivery: reopen the export and require morph targets by name.

Maps to `blender.check`, `human.build` (already 52 keys) and proposed `face.shapes_from_template` (proposed, not in this release). Loop place: define the look (contract), write source, judge. Does not transfer: its `run_in_blender.py` tool names.

### mikersays/mikersays-plugins/plugins/lipsync/skills/lipsync-plan/SKILL.md (MIT)

A frame plan for proposed `face.visemes` (proposed, not in this release) and for `puppet.render` mouths, from `audio.dialogue_time` words plus a phoneme dictionary (pypi g2p-en, Apache-2.0).
- Chain: ARPAbet phoneme, then 15 visemes (sil PP FF TH DD kk CH SS nn RR aa E I O U), then the mouth drawings available. Groups: P B M closed; F V teeth; TH DH tongue; T D N L small open; K G NG medium; CH JH SH ZH S Z hiss; R ER small round; AA AE AH wide; EH medium; IH IY Y smile; AO small round; UH UW W pucker. Diphthongs use two visemes, the first for 55% of the time.
- Rules in order: (0) audio 35 dB under its loudest 10 ms for 100 ms or more is silence, whatever the aligner says; (1) a pause under 100 ms does not close the mouth; (2) HH takes the next shape, an unstressed schwa is half open, stressed open vowels get the widest shape; (3) a viseme shorter than one frame merges into its longer neighbour, except closures and pauses; (4) each frame shows the shape covering most of it; (5) every P, B, M gets at least one closed frame.

Loop place: write source; rules 0 and 5 are also judge checks. Does not transfer: its 12 shape names (tied to one sprite generator); map to our 6 or 9 cue letters.

### CharlesHoskinson/selune/skills/jenevelle-v4/facial-lipsync/SKILL.md (Apache-2.0)

A measured judge for mouth cues that works on drawn and stylized faces, where `face.readback` is unreliable. Pair every phoneme cue with its mouth key (cue id, phoneme, viseme, phoneme frame, viseme frame, weight) and require: the largest onset offset is at most one frame (41.67 ms at 24 fps); every phoneme has a pair (coverage 1.0); every weight is finite and inside 0 to 1. On failure report the exact frames and offsets. Keep time as a rational frame clock and round only at render.

Loop place: judge. Does not transfer: its ten-value verdict words and Node runner. (This replaces the SamoTech lip-sync-verification section, whose body held only a one-line tolerance compare.)

### SummerEngine/summer/plugins/claude/skills/facial-and-lipsync/SKILL.md (MIT)

- Step one, before any audio work: count the head's shape keys and list their names. Generated characters often come back with zero; then stop and offer body language, authored keys, or a `human.build` head. Never promise shapes a generator does not list.
- Rhubarb cue to viseme key, for heads that carry the 15 viseme keys and not mouth drawings: A to PP (closed), B to kk (slightly open), C to E (open, spread), D to aa (wide), E to O (rounded), F to U (small round), G to FF, H to RR (tongue up; their choice, Rhubarb's H is the L sound), X to sil.
- Keep expression (smile, brow raise, squint) on a separate track from speech so either can change alone.

Loop place: define the look (does the head have shapes), write source. Does not transfer: its engine calls and hosted speech tools.
