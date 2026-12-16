---
name: render-box-rigged-character-and-motion-cycle
description: Rig a character and give it looping motion - a skeleton and weights that survive stress poses, a walk, run, idle or action cycle from the motion library, a supplied clip or a filmed performance, retargeted, cleaned, looped, measured and exported as GLB with named clips; or a 2D puppet cycle. Use it for "rig this model so it can move", "a looping walk cycle for my character", "put this dance clip on my character", "idle, run and attack loops for a game", "turn this drawing into a character that walks". Not for a turntable with no motion, a static prop, pixel sprite sheets or a directed scene.
---

# Rigged character and motion cycle

Use it when a character must move in a loop. Send a turntable with no motion to `render-box-character-showcase-and-turnaround`, a static prop to `render-box-3d-game-ready-model-and-prop`, frame-by-frame pixel sheets to `render-box-2d-sprite-tileset-and-ui-kit`, and a directed scene with story and camera to `render-box-scene-with-people`. `render-studio-animation` carries the animation craft.

## What done looks like

- A rigged character: GLB with a skeleton, skin weights of at most 4 influences a vertex and named animation clips, plus the .blend with its control rig.
- One or more cycles: walk and run 0.8 to 1.2 seconds, idle 2 to 4, an action 0.5 to 2. Each loops with no pop.
- A preview clip per cycle: 3 to 5 loops from the side and three-quarter view on a ground grid, MP4 at 24 or 30 fps, 1:1 or 16:9.
- For 2D: a puppet rig file and the cycle as MP4 or a transparent frame sequence.
- Checks passed: the loop seam matches in pose and velocity; foot skate and ground penetration pass `measure.motion`; no joint past its limit; weights sum to 1; the GLB re-imports in Blender with every clip and bone present.

## Define the look first

- **Start point:** a rigged character, an unrigged mesh, a figure to build, an image to turn into a puppet, or only a description.
- **Body type:** humanoid, quadruped, creature or machine. It picks the rig route.
- **Cycle list:** names, lengths in frames, in place or with root travel, and the speed in metres a second for locomotion.
- **Motion source per cycle:** a library clip (`motion.match`), a supplied clip (BVH, FBX, GLB), a filmed performance (`video.mocap`), or hand-written poses.
- **Style:** it sets stepping (ones or twos), exaggeration and whether smears are used.
- **Target:** film use inside Blender, or export to a game engine or a web page. Export targets need a deform-only skeleton.
- **From the person:** the mesh or art, the list of cycles, any reference clip.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Stylized 3D: goal: A stylized hero walk loop, side and three-quarter · look: hips rise and fall 6 to 8 percent of leg length; arms swing opposite legs; hair lags 2 to 4 frames; floor grid shows no slide; 1 s loop at 24 frames per second · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.motion`: max_skate 0.05 m/s; `measure.motion`: max_penetration 0.01 m; loop: frame after the last against the first, `measure.visual` same; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 12, 24, 36 and 48 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-rigged-character-and-motion-cycle`; the style file, here `docs/styles/stylized-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-identity` (for `measure.motion`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with rigged character and motion cycle"}`; `docs_list {q: "what number passes for rigged character and motion cycle"}`; `docs_list {q: "what should I do first on rigged character and motion cycle"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/walk.py` · `src/cast.json` · `src/path.json` · `assets/clip.bvh`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/walk.py", frame_start: 1, frame_end: 48, samples: 8}` as saved in the recipe; it writes frames of one cycle. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 12, 24, 36 and 48: `measure.motion`: max_skate 0.05 m/s, max_penetration 0.01 m; `measure.visual` of the frame after the last against frame 1, expect same. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey figure, raw clip, check: the figure stands on the ground; the clip plays · 2 retarget and ground, check: no limb through the body; feet on the ground · 3 foot lock and loop seam (lookup), check: skate under 0.05 m/s; the loop closes · 4 style timing (lookup), check: holds read; contacts unchanged · 5 secondary motion and final look (lookup), check: skate and loop still pass. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: skeleton, weights and a looping cycle must be exact. Not for a generator: a generated performance can be a motion reference.

## Steps

1. **Read the mesh.** `blender.check` and `model.preview`. Write `facts.json`: height, facing, pose (T or A), parts, any armature. Clean first: one scale applied, feet on the ground, facing -Y, duplicate vertices merged, normals outward.
2. **Rig,** by body type:
   - *Realistic human from nothing:* `human.build {cast}` with the rig set to `game_engine` or `mixamo`; the figure arrives skinned with face shapes.
   - *Humanoid or animal mesh:* a Blender script adds the Rigify metarig that ships with Blender (`bpy.ops.object.armature_human_metarig_add`), fits its bones to landmarks measured on the mesh (crotch height, shoulder width, wrist, ankle, chin), deletes unused fingers and the face set, applies scale, generates (`bpy.ops.pose.rigify_generate`) and parents with automatic weights (`parent_set(type='ARMATURE_AUTO')`). This route is read from Blender's source and has not been run on the worker.
   - *Odd shape:* a simple bone chain placed by script.
   - *Machine:* rigid parts parented to bones, no skinning.
   - *2D:* cut the parts and write a `render.puppet_rig.v1` file.
   Render stress poses with `blender.preview` and tile them with `image.sheet`. If automatic weights fail or shoulders collapse, weight a voxel-remeshed proxy and transfer back, limit to 4 influences and smooth.
3. **Get motion.** `motion.match {path}` with a `render.motion_path.v1` file (points with an intent in words such as "walk briskly", a pace, holds) writes `strips.json`. Or bring a `source` clip.
4. **Retarget.** `motion.retarget {figure, strips or source, animation, fps, options}`: `figure` is a .blend with one armature; `options` is a `render.motion_retarget.v1` JSON holding `bone_map` (a preset such as `mixamo_names`, `game_engine` or `rigify`, or a table of figure bone to source joint) and `cleanup` {`jitter_hz`, `drift`, `ground`, `foot_lock`, `limits`}. Use `drift: "in_place"` for cycles. Read `report.json`: the bone map, the scale, each limb's end error over its length, and jerk, skate and penetration before and after each clean-up pass. A limb with a large end error or a bone missing from the map means a wrong or partial map: write the table by hand.
5. **Make it loop.** In a Blender script: take the loop length from the foot contact pattern (one full stride), trim, blend the last 4 to 8 frames toward the first pose and match velocity; keep the root in place or at constant travel. Check the seam by number: joint position gap under 1 cm, velocity gap under 10 percent.
6. **Style pass.** The style file's motion rules: exaggerate on an additive layer; hold on twos with the Stepped Interpolation F-curve modifier (`frame_step`); add smears on fast frames; add follow-through to hair, tail and cloth.
7. **Measure.** `measure.motion {motion, max_skate, max_penetration, contact_height, max_jerk}`. Skate is a speed: the default is 0.15 m/s while a foot is within 0.05 m of the ground; set 0.05 for a strict cycle and `max_penetration: 0.01`. Motion held on twos reads high jerk by design: measure before the hold pass or raise `max_jerk`. On a failure go back to step 4 or 5.
8. **Preview.** `blender.preview` of three loops from side and three-quarter cameras on a grid floor; watch for pops, sliding and a stiff spine.
9. **Export.** Bake the control rig to the deform skeleton (`bpy.ops.nla.bake`), export GLB with named clips (`export_def_bones`, `export_animation_mode`), re-import it in the same script and compare clip names and bone counts, and load it once in a Three.js page with `web.capture` to confirm it plays.
10. **Deliver.** The files, the preview clips and a facts file: bones, clips, frame counts, speeds, measurements.

A worked source for the smallest version is in `examples/common/grid/rigged-character-and-motion-cycle/` (written from reading, not run).

## Add complexity in this order

1. A skeleton and weights that survive stress poses.
2. One in-place walk from the library that loops.
3. Contacts fixed: feet locked, no sinking.
4. More cycles on the same rig (idle, run, jump, attack) with matching start poses so they blend.
5. Root travel and turning along a path.
6. Style: exaggeration, stepping, smears.
7. Secondary motion: hair, tail, cloth, ears.
8. Hands and fingers; the face (a blink and a breath in the idle).
9. Export variants: an engine skeleton, level-of-detail meshes, a sprite sheet rendered from the 3D cycle.

## Sub-kinds

- **Game character pack:** export first; a deform-only skeleton, clips in place, names by the engine's convention, triangle and bone budgets stated.
- **Image to rigged character:** the mesh comes from a hosted generator when one is offered (`render-box-generators`); expect fused fingers and cloth and simplify the rig to match.
- **Clip transfer:** the person brings a clip; steps 3 to 7 only.
- **Performance from video:** `video.mocap {video, figure}` (one person, whole body, still camera), then `motion.retarget`; clean on an additive layer.
- **Quadruped or creature:** an animal metarig; the motion is mostly hand-posed, since the library is humanoid.
- **2D puppet cycle:** `puppet.render {rig, motion, frames}` seen from the side; 8 poses a walk. `puppet.from_layers` makes the rig from a layered drawing (.ora): name layers `id` or `id@parent`, and paint a dot on a hidden `id.pivot` layer where a part turns.
- **Clothes, armour and props worn on the body:** `mesh.skin_transfer` copies the body's vertex groups onto the garment (both as `render.skin_mesh.v1` JSON, posed together), inpaints where it leaves the body and returns groups to add back with an Armature modifier; check `max_sum_error`, `parts_without_match` 0 and `max_edge_jump` below about 0.5 in its `transfer.json`, then look at the widest pose for poke-through.
- **Capes, straps, skirts, tails, hair:** `motion.spring` with one chain each, anchored where it is attached (the anchor keys follow that point through the motion); pass its `spring.curves.jsonl` to `puppet.render` as `curves`. Raise `stiffness` for ears and straps, lower it for cloth; check `max_lag_px` and `settled` in its report.
- **Avatar idle:** breathing, blink and sway in a 4 to 8 second loop for streaming or an app.
- **Machine cycle:** rigid parts with rotation curves written as functions of time.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | Exaggerate on an additive layer: more hip drop, wider arcs, overlap on hair and tail; proportions need root travel rescaled. | rig step is a hand-written script; no exaggeration layer in `motion.retarget` |
| Toon and cel (`toon-and-cel`) | core | Body on twos by a stepped curve modifier, smears on the fastest two frames, blur off. | no hold-every-N or smear in `motion.retarget` |
| Anime (`anime`) | core | Limited animation: twos and threes, held poses with only hair moving, run cycles of six to eight drawings. | no VRM bone preset in `motion.retarget`; no VRM import in the image |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | core | The game pack case: few bones, rigid one-bone weights per vertex for a retro look, clips in place and named. | character clips missing from the library |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | Eight-pose walk seen from the side; parts rotate at pinned joints and the root follows the motion joint. | no mesh deform, springs or view swap in `puppet.render`; no layer split |
| Photoreal 3D (`photoreal-3d`) | works | Captured motion on ones; realism fails on foot contact and stiff spine, so measure skate and keep small hip sway. | none: `cloth.drape` loop puts cloth or hair cards on the cycle |
| Isometric and miniature (`isometric-and-miniature`) | works | Render each cycle from eight directions with an orthographic camera for strategy and role-playing games. | none |
| Hand-painted 3D (`hand-painted-3d`) | works | Same cycle work as stylized 3D; unlit painted textures mean deformation errors show as stretched paint, so check stress poses. | none |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Stop-motion feel: twos or threes, no easing inside a hold, 1 to 2 percent random pose error per frame. | no hold-every-N in `motion.retarget` |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | A doodle that walks: the Animated Drawings case, a drawn figure cut out and driven by a motion clip. | no drawing-to-puppet operation |
| Flat vector (`flat-vector`) | works | A vector mascot loop for apps: export as Lottie so it ships small and scales. | no motion.json to Lottie exporter |
| Motion graphics (`motion-graphics`) | works | Simple limb rigs with eased rotations and overshoot, used as explainer mascots rather than game clips. | nothing |
| Pixel art (`pixel-art`) | works | Sprite sheets rendered from a 3D cycle: four to eight frames per cycle, fixed palette; the 2D sprite row owns hand pixel work. | palette and outline consistency across frames is manual |
| Footage with VFX (`footage-with-vfx`) | works | The performer's motion moves a character placed back into the same plate; contact with the real floor must match. | one person, still camera only for capture |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | A painted character loop boils unless strokes are locked to the surface; hold on twos to make the boil deliberate. | no temporally stable paint filter |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Cut-out figures from engraved art, moved rigidly in the manner of collage animation. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | A faceless figure or blob creature looping as a design element. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | A glass or chrome dancer loop for music visuals; motion must be smooth or highlights strobe. | render time for refractive loops |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | A one-bit walking figure in the manner of early handheld games. | nothing |
| Shader and generative (`shader-and-generative`) | rare | A capsule figure drawn by a shader from joint positions sampled as a texture. | no path from motion.json into shader uniforms |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | A motion study: successive poses of one cycle drawn as lines on one sheet. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A low-resolution dancing figure on a screen for a retro interface. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | A silhouette walk cycle against a lit wall; only the outline reads, so pose clarity is everything. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | A sequential motion study in the manner of early photography: poses side by side on a grid. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | A scanned person made to walk: needs a learned rigger and tolerant weights; splats themselves cannot be skinned here. | scanned meshes arrive fused and unposed; no automatic rig |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Rare for this project type: keep the style to the frame around the work. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Rigid parts parented to bones; no skin weights needed. | no rigging operation; rig in the scene script |

No fit: Kinetic typography.

## Sound

Usually silent; footsteps and cloth timed to contacts when shown as a clip (`foley.events`).

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Foot skate | `measure.motion {max_skate}` | 0.15 m/s by default, 0.05 for a strict cycle |
| Ground penetration | `measure.motion {max_penetration}` | 0.02 m by default, 0.01 for a strict cycle |
| Loop seam | script | position gap under 1 cm, velocity gap under 10 percent |
| Limb fit | `motion.retarget` report | small end error over limb length, no missing bone |
| Skin weights | script | at most 4 influences, summing to 1 |
| Export | re-import in the script | every clip and bone present |

## On twos

`motion.step` holds a `.curves.jsonl` on twos or threes (`hold`), and steps a `face.json`'s mouth shapes to a few `levels`, for cel and anime timing. In Blender the `stepped_animation` extension does the same on keys.

## Not available yet

- Rig building and automatic skeleton-and-weights as checked operations.
- A library of named game cycles, and retarget presets for VRM, MMD and Unreal names, a hand contact lock and key reduction.
- Spring follow-through and smear-frame extensions; VRM import and export.
- A glTF validator: the re-import comparison is the check.

Cleanup in `motion.retarget` also holds every Nth pose (`hold_every` 2 or 3: on twos or threes for stop motion and cel) and pushes each turn away from the clip's mean pose (`exaggerate` 1.2 to 1.5 for stylised 3D). A 2D cut-out
limb or tail bends with `bend` in `puppet.render`'s rig: the part's picture becomes a strip mesh skinned toward its
child part, and a front, three-quarter or side view swaps by a `sprite` key per part.

Procedure in the world tree: `procedure.md` beside this page.
