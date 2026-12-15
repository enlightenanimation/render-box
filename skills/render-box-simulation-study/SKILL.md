---
name: render-box-simulation-study
description: Make a short piece whose subject is physics itself - a splash, a plume of smoke, a break, a pile, a drape, a marble run, a comic gag - by running many small simulations, choosing one take, raising its detail and rendering it. Use it for "a slow-motion splash of milk hitting a strawberry", "a glass tower shattering when a ball hits it", "smoke forming our logo", "a satisfying loop of balls rolling down a marble run", "a cartoon anvil dropping on crates". Not for an effect on filmed footage, a clothed character in a scene, a looping artwork with no physics or a game effect sprite sheet.
---

# Simulation study

Use it when one physical behaviour is the whole piece. Send an effect on filmed footage to `render-box-vfx-shot-on-footage`, a clothed character to `render-box-scene-with-people`, a loop with no physics to `render-box-seamless-loop-and-generative-artwork`, and an effect sprite sheet to `render-box-2d-sprite-tileset-and-ui-kit` (it reuses these steps and packs the frames). Read `render-box-game-engines-physics` for the solvers.

## What done looks like

- One behaviour seen clearly: a pour, a plume, a break, a pile, a drape, a chain reaction.
- 5 to 15 seconds for fluids and smoke, 3 to 8 for destruction, 8 to 10 for a loop. 1080x1080 or 1080x1920 for social, 16:9 for film use. H.264 MP4, plus the cache or mesh sequence when the person will reuse it.
- Checks passed: nothing passes through anything else; nothing jitters at rest; the speed fits the stated scale; the simulation is baked, so a second render is identical; a loop's seam is clean; the hero moment sits inside the central 80 percent of the frame.

## Define the look first

- **The one behaviour** and the single frame that sells it (the crown of the splash, the first crack).
- **Scale in metres.** It decides speed: a 10 cm splash settles in under a second, a 10 m wave takes several. Wrong scale is the most common reason a simulation looks fake.
- **Style:** usually Photoreal 3D, Stylized 3D, Abstract 3D motion design or Glass and liquid gloss; Shader and generative for 2D grid fluids.
- **Solver by material:**
  - rigid pieces and mechanisms: `physics.run` or `physics.batch`, or Blender's rigid body world in a script;
  - liquid in a container or a falling block: a liquid domain in the scene script with `blender.render {liquid: true}`, which bakes it, meshes it and refuses a drifting volume (inflow is refused, so there are no pours); to choose among many takes, `particles.batch` (metres and seconds, z up);
  - liquid that pours, splashes around an obstacle or fills a glass: `blender.render {extensions: ["flip_fluids_addon"]}` (FLIP Fluids, on GPU-tools machines), with a `TYPE_INFLOW` or `TYPE_FLUID` source, `TYPE_OBSTACLE` props and one `TYPE_DOMAIN` box; bake in the script with `bake_fluid_simulation_cmd()` at resolution 64 to judge timing and 128 to 200 for the chosen take, and measure each frame's surface volume from `<cache>/bakefiles/<frame>.bobj` (a fall must hold within 15 percent; an inflow must only grow); not for smoke or fire;
  - smoke and fire: a Blender gas domain baked from the script;
  - cloth and soft shells: Blender's cloth modifier;
  - hair and strands: `hair.batch`; crowds of simple agents: `crowd.run`;
  - 2D smoke for explainers: a grid solver in `sandbox.run`.
- **Camera:** one fixed or slowly moving camera, chosen after the low-resolution run.
- **Speed:** real time or slow motion at 25 to 50 percent.
- **From the person:** any model that must break or be hit, brand colours, the logo for smoke that forms a logo.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Photoreal 3D, sub-look Product splash: goal: A block of water drops into a tank and settles in three seconds · look: clear water with visible refraction of the back wall; Splash crown peaks in the first second; Dark set with one bright back light; Droplets carry sharp highlights; Surface is nearly still on the last frame · fixed: what the person supplied (product, logo, footage, words, data) · checks: liquid volume within 10% on every frame (liquid.json); frame-to-frame similarity at least 0.99 over the last 12 frames; 720p or larger, 24 fps (`media.probe`); then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 24, 48, 72 and 96 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-simulation-study`; the style file, here `docs/styles/photoreal-3d.md`; `render-box-blender` (for `blender.render`); `render-box-join-subtitles-package` (for `media.probe`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with simulation study"}`; `docs_list {q: "what number passes for simulation study"}`; `docs_list {q: "what should I do first on simulation study"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/splash.py` · `src/scene.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.render {script: "src/splash.py", liquid: true, frame_start: 1, frame_end: 96, samples: 16}` as saved in the recipe; it writes the bake, frames and a liquid report. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 24, 48, 72 and 96: `media.probe`: 720p or larger at 24 fps; `measure.visual` frame to frame over the last 12 frames, min_ssim 0.99; liquid volume within 10 percent on every frame, from the report. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey liquid mesh at resolution 64, check: volume within 10 percent; nothing leaves the container · 2 water material and back light, check: the liquid reads against the back light · 3 resolution 96 to 128 (lookup), check: volume still within 10 percent; the crown holds 3 frames · 4 foam or droplets (lookup), check: droplets do not flicker from frame to frame · 5 splash sound and grade (lookup), check: the hit lands within 1 frame of the impact. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: physics must be measured. Not for a generator, which invents motion.

## Steps

1. **Write the scene as data.** A small text file naming bodies, sizes, masses, start positions and velocities, the solver and its step. The source lives in the world; caches are derived and rebuilt, never edited.
2. **Run small and many.** Rigid: `physics.batch` with 32 to 256 rows that differ in start state. Liquid: `particles.batch {count, block, jitter, seed, steps, dt}` with `count` 16 to 64, `steps` 240 to 600 at `dt` 1/120. Read `out/measures.json` (centre of mass, highest particle, spread, share below the floor) and discard rows marked diverged. Smoke: a domain at 32 divisions.
3. **Choose the take.** Pick the row whose measures match the plan: the highest crown, the widest spread, the trick that lands. Render three or four sampled moments with `blender.preview` and look. If no row reads, change the scene, never the camera.
4. **Raise detail on the chosen take only.** Liquid: more particles at a smaller `spacing`. Smoke: 64 to 128 divisions, with the noise pass added after the timing is approved. Destruction: more substeps and smaller pieces near the impact.
5. **Make it renderable.** Rigid results become keyframes on Blender objects. Smoke is cached by the script. Particles become a surface by a metaball or point-to-volume conversion in the Blender script; particles rendered as they are read as a ball pit.
6. **Light and shade** for the style. Liquids and glass need a detailed environment (a library HDRI) and a back or side key; smoke needs a strong side or back light and a dark background; debris needs a low raking light that catches dust.
7. **Preview** with `blender.preview` at the hero moment, the start and the end. Check contact, scale and framing.
8. **Render** the range with one `blender.render` call.
9. **Retime and finish** with `ffmpeg.run`. For slow motion render more frames rather than using `video.interpolate`, which smears splashes. Then sound and the style's grade.
10. **Measure.** A loop's seam with `measure.visual {expect: "same"}`; no hard cuts with `measure.cuts`; the simulation's own measures saved beside the film.

When a result is weak, branch the scene file (start states, masses) for behaviour and the camera and light for readability. Never patch a cache by hand.

A worked source-only world for the smallest version is in `examples/common/grid/simulation-study/` (written from reading, not run).

## Add complexity in this order

1. Blocking: bodies as boxes and spheres, the event happening at all.
2. Timing: the hero moment lands where the plan says; slow motion decided.
3. Camera and framing on the chosen take.
4. Detail: resolution, piece count, particle count.
5. Surface and material: mesh the liquid, shade the pieces, an inside-face material on fractures.
6. Light.
7. Secondary effects: foam and spray; small debris and dust; sparks and embers; darkening where liquid lands.
8. Camera response: a shake of 2 to 6 pixels for 6 to 10 frames at an impact.
9. Sound, then grade.

## Sub-kinds

- **Liquid splash.** A block of liquid; `viscosity` in `particles.batch` turns water into honey or paint. Keep the settled liquid several cells deep: a sheet 2 to 4 cells thick gains volume and the call stops.
- **Smoke and fire.** 32 divisions to time, 64 or more to finish; vorticity about 0.1 and never above 0.2; for an explosion a particle burst as the flow source, born over about five frames; cubic interpolation on the volume material to avoid blocks; cache 100 to 200 frames. For city-scale smoke use layered image planes.
- **Destruction.** Fracture first with more seed points near the impact and one or two recursion levels so sizes vary; convex collision shapes with a small margin; breakable constraints with a low threshold (about 3 to 4); pieces deactivated until the hit; about 100 baked frames; then debris and dust.
- **Satisfying mechanism.** Exact rigid mechanics from `physics.run`; whole-turn rotations and a clean seam. `physics.batch` finds the start states where the chain completes.
- **Cloth and soft body.** Quality 8 or more, vertex mass 0.1 to 0.3, self-collision on; start with the cloth clear of the collider and give it 50 settle frames.
- **Granular.** Sand, snow and grain piles with `particles.batch`.
- **Comic physics gag.** Bounciness above real values, a held pause of 8 to 12 frames before the fall, squash on impact keyed by hand after the simulation, on twos for a toon style. The simulation supplies the chaos; the timing is animated around it.
- **2D fluid for explainers.** A grid solver in `sandbox.run` writing frames, coloured by a palette.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | The home cell: slow-motion splashes, smoke and breaks lit like a product shot. | No liquid surfacing step and no documented smoke or fracture recipe; particles render as points today. |
| Stylized 3D (`stylized-3d`) | core | Fewer, larger pieces and thicker liquid; exaggerate mass and bounce. | Same surfacing gap; chunky stylised liquid needs a mesh. |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Satisfying loops: marble runs, squeezes, pours on a seamless backdrop. | Soft bodies and tight cloth contact are weak today; no looping-simulation recipe. |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Slow-motion liquid as jewellery: crowns, ribbons and droplets with caustics. | Surfacing is the blocker; hero liquid also wants surface tension and foam. |
| Shader and generative (`shader-and-generative`) | core | 2D fluids, curl-noise flows and reaction-diffusion as the whole picture. | Checked 13 Dec: `glsl.render` takes one fragment shader and has no buffer passes, so a fluid that keeps state between frames cannot run there. No gap in `web.capture`: a Three.js page with two render targets can do it. |
| Toon and cel (`toon-and-cel`) | works | The comic gag: simulation gives chaos, hand timing gives the joke. | Toon smoke and splash shapes are drawn forms; no recipe turns a simulation into flat cel shapes. |
| Anime (`anime`) | works | Explosions and water as hard-edged shapes with a few tones; simulate, then flatten. | No posterised-effects recipe; anime effects are usually drawn. |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Faceted shards and cube-binned fluid; low piece counts read better. | Voxel liquid needs particles binned to cubes; a small script, not written. |
| Isometric and miniature (`isometric-and-miniature`) | works | A diorama where something spills or collapses; real small-scale physics sells it. | none: `blender.render` liquid keeps the domain's surface tension |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Crumpling paper and squashed clay; render on twos to keep the handmade feel. | none: `cloth.drape` solver shell keeps creases |
| Flat vector (`flat-vector`) | works | Flat balls, blocks and droplets obeying real physics; good for explainers. | nothing |
| Motion graphics (`motion-graphics`) | works | Type and logos that fall, collide or shatter with believable weight. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Words that drop, stack and break; keep them readable for a beat first. | Letters as collision shapes need convex decomposition (`mesh.collision` helps). |
| Pixel art (`pixel-art`) | works | Falling-sand style simulations are native to pixel grids. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Smoke and shards in hard light and deep black; silhouettes do the work. | Smoke recipe missing. |
| Footage with VFX (`footage-with-vfx`) | works | The simulation must collide with the filmed table or floor at true scale. | Colliders from a filmed scene need a mesh of it; compositing recipe missing. |
| Hand-painted 3D (`hand-painted-3d`) | rare | Little demand; painted looks rarely feature physics as the subject. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Ink and pigment diffusion as a 2D fluid is the one natural fit. | No ink-in-water recipe. |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | A doodled bouncing ball or domino run driven by real physics. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Flow drawn as engraved streamlines, like an old physics plate. | No streamline hatching recipe. |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Ragdoll cut-out gags; small demand. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Smoke and fluid through a dither or ASCII filter; a filter on another cell's result. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Trajectories and field lines drawn as single-stroke paths. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A simulation shown on an old monitor; a finishing layer only. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | High-speed test-film look: a splash or break as if shot on a lab camera. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | A scanned object that crumbles or flows as its splats are advected. | No recipe moves splats by a simulation. |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Rare for this project type: keep the style to the frame around the work. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Keep accents off the measured parts. | styling must not hide measured values |

## Sound

Foley timed from contact events, pitched and scaled by impact energy; comic studies add exaggerated hits; -16. `foley.events` takes the contact measures of `physics.run` and places a sound on each.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Liquid volume | `blender.render {liquid: true}` | drift at most 10 percent, or the call stops |
| Diverged rows | `out/measures.json` of `particles.batch` or `physics.batch` | discarded before choosing |
| Penetration and rest | `physics.measure` | inside `penetration_tolerance` |
| Repeatable | `measure.replay` on two runs | equal within tolerance |
| Loop seam | `measure.visual` | `expect: "same"` |
| Hero moment | frame check | inside the central 80 percent |

## Not available yet

- A contact solver for cloth and shells in tight contact; a surface-reconstruction operation for particles; a high-detail liquid solver with emitters and surface tension; foam, spray and bubble solvers.
- Fracture as an operation or extension: write the fracture in the script.
- Smoke steered to a target shape as an operation: form a logo with a force field or a mask in the script.

Procedure in the world tree: `procedure.md` beside this page.
## A solver's mesh sequence (blender.render, extensions ["sequence_loader"])

When another program wrote the simulation (one `.obj`, `.ply`, `.vtk`, `.vtu` or `.bgeo` file a frame), upload the files under one folder and render them with the `sequence_loader` extension instead of rebuilding the motion: set `scene.BSEQ.use_relative = False`, `use_pattern = True`, `path` to the folder's absolute path and `pattern` to the file pattern (`frame_####.obj`), then call `bpy.ops.sequence.load()`. The extension swaps the mesh at every frame change, so give it a material and lights as any object. Check: the frame count of the film equals the file count, and the object's bounds at the first and last frame equal those of the first and last file. Pitfalls: a relative path cancels the load in an unsaved scene; a gap in the numbering repeats the previous mesh. For a liquid Blender bakes itself, use `liquid` instead.

## Smoke and fire (blender.render, `smoke: true`)

For smoke, fire or an explosion in a Blender shot, build a Fluid `DOMAIN` of type `GAS` and `FLOW` objects of type `SMOKE`, `FIRE` or `BOTH`, and call `blender.render` with `smoke: true`: the image bakes every gas domain before the frames and checks it from its cache. Shade the domain with a Principled Volume reading the `density`, `flame` and `temperature` attributes. Check: `out/smoke.json` shows smoke in every frame after the first, no flame on the
domain's wall (`FIRE_AT_WALL` otherwise) and a rising height (a warning when it does not rise). Pitfalls: a domain
closed on top traps the plume and the fire flattens against the wall: open its top border or turn adaptive domain on;
resolution 32 is a preview, 64 to 128 a shot, and the bake time grows with it; the bake reruns on every call, so
render the frames of one bake in one call.
