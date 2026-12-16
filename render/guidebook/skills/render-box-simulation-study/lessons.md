# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- **Tuning timing at final resolution.** Bake at 32 divisions or a small particle count to choose timing and camera, then raise detail on the chosen take only. Source: https://www.youtube.com/watch?v=85ej7sXh52A
- **Fire that looks blocky.** Raise domain resolution and switch the volume to cubic interpolation; blocks are voxels showing, not a shader fault. Source: https://www.reddit.com/r/blender/comments/1lcuq8u/why_does_my_fire_look_blocky/
- **Pushing vorticity up for detail.** Keep it at or below 0.2 and add detail with the noise pass; higher values tear the smoke apart. Source: https://www.youtube.com/watch?v=85ej7sXh52A
- **Expecting Mantaflow liquid to carry a large or pouring shot.** Use it for a contained block; users move to a FLIP add-on for anything bigger, and the service refuses inflow liquid. Source: https://www.reddit.com/r/blender/comments/1pyr33p/i_gave_up_on_blender_mantaflow_and_moved_on_with/
- **Thin liquid sheets that grow or vanish.** Keep the settled liquid several cells deep and use particle radius 0.65; a sheet 2 to 4 cells thick gains about 30 percent volume and the call stops.
- **Pieces that explode on the first frame.** Give every piece a convex shape with a small margin, start pieces deactivated, and fracture with gaps rather than overlaps. Source: https://www.youtube.com/watch?v=ulg89hTvW4Q
- **An even, cookie-cutter break.** Seed more fracture points near the impact and use recursion so sizes vary; viewers read equal pieces as fake at once. Source: https://www.reddit.com/r/Simulated/comments/1q5kkmi/cell_fracture_rigid_bodies/
- **Simulating huge smoke.** For city-scale smoke, layered image planes or a pre-made volume cost a fraction of a simulation and look as good at distance. Source: https://www.reddit.com/r/blender/comments/1ufgu5h/how_to_create_large_scale_smoke_like_this_one/
- **Rendering particles as the liquid.** A particle result is not a picture; mesh it with smoothing, or it reads as a ball pit. Source: https://github.com/InteractiveComputerGraphics/splashsurf
- **Cloth started touching the body.** Begin from a rest pose with cloth clear of the collider and give 50 settle frames; trapped cloth is the usual failed solve. Source: https://www.youtube.com/watch?v=5Fc_pofi2Zk

## Common failures and their fixes

- **Wrong scale.** Water moves like syrup or debris floats. Fix: set real sizes in metres and real gravity, then choose slow motion on purpose.
- **Pieces explode on the first frame.** Collision shapes overlap at the start. Fix: shrink collision margins, start pieces deactivated, check with a zero-gravity frame.
- **Blobby liquid or blocky smoke.** Resolution too low or no surface step. Fix: raise detail on the chosen take; mesh the particles; cubic volume interpolation.
- **The event is hard to see.** Camera chosen before the simulation. Fix: choose the camera from the low-resolution run and light from the side or back.
- **Not repeatable.** An unbaked or thread-dependent run differs each time. Fix: bake caches, keep seeds, save the state hash that `particles.batch` reports.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From sideshowroberto/vfx-agent-toolkit/plugins/blender-vfx/skills/blender-physics-simulation (MIT).**
- **Fluid bake writes one frame unless the cache type is set.** A new domain has `cache_type = 'REPLAY'`; `bpy.ops.fluid.bake_all()` then returns FINISHED with one data file. Set `domain_settings.cache_type = 'ALL'` (or `'MODULAR'`), then bake inside `bpy.context.temp_override(active_object=domain, object=domain)`. Check by counting files in `<cache_directory>/data` against the frame range; `has_cache_baked_data` reads True either way.
- **Rigid bodies advance only when frames are stepped in order** (or after a bake). `frame_set(1)` then `frame_set(20)` leaves a falling body where it began. In a `blender.render` script step every frame from `frame_start`, or bake the point cache first with `bpy.ops.ptcache.bake_all(bake=True)`.
- **`obj.collision` is None until a Collision modifier exists**: `obj.modifiers.new("Collision", 'COLLISION')` first, then set `obj.collision.*`.
- **Particles are on the evaluated object**: `obj.evaluated_get(depsgraph).particle_systems[0].particles`; the original object's list is empty. Count `alive_state == 'ALIVE'` after `frame_set`.
- **Old advice that Mantaflow and point caches cannot bake from Python is false** on 5.1.2; both return FINISHED headless.
- Freeing and re-baking in one call crashed a live GUI session; headless it finished. Our ops are headless, so this only matters for a `session_call` on a kept-open scene: free in one call, bake in the next.
- Agent loop: **write source** (the bake block of the scene script) and **judge** (file count, `matrix_world.translation` after stepping, alive particle count are numbers a `blender.check`-style readback can assert before a render is paid for).
- Does not transfer: the MCP socket details (we run scripts, not a live add-on). Blender version there is 5.1.2; re-check on the image's Blender.
- ```python
- # from sideshowroberto/vfx-agent-toolkit (MIT), adapted
- d = domain.modifiers["Fluid"].domain_settings
- d.cache_type = 'ALL'; d.cache_directory = "//cache_fluid"
- with bpy.context.temp_override(active_object=domain, object=domain):
    bpy.ops.fluid.bake_all()
- import os; n = len(os.listdir(bpy.path.abspath(d.cache_directory) + "/data"))
- assert n >= scene.frame_end - scene.frame_start + 1, n
- ```

**From shinyobjectz/raea/skills/blender/pack/blender-simulation (no licence stated; copies in akillness/jeo-skills carry MIT: study, copy nothing).**
- **Choose the solver by need**: falling, stacking, destruction → Rigid Body, pre-fractured by Cell Fracture or a Geometry Nodes Voronoi; clothing, flags, drapes → the classic Cloth modifier with Collision modifiers; node-based cloth and hair with custom forces → the `Cloth Dynamics (Experimental)` and `Hair Dynamics` node assets (XPBD, from 5.2); liquids, smoke, fire → a Mantaflow domain; growth, trails, per-frame logic → a Geometry Nodes simulation zone.
- **Rigid body numbers**: mass = volume × density (wood 500 to 700, plastic 950, concrete 2400, steel 7850 kg/m³); `CONVEX_HULL` for moving bodies, `MESH` only for passive concave colliders; 10 substeps and 10 solver iterations; collision margin 1 mm; nothing starts interpenetrating.
- `rigidbody.bake_to_keyframes` needs a UI: sample `matrix_world` per stepped frame and key it yourself.
- The rigid body world has its own cache range (`rigidbody_world.point_cache.frame_start/frame_end`): set it to the scene range.
- Mantaflow: 64 divisions to look, 128 to 256 final.
- Simulation zones bake per modifier (`mod.bakes`, `object.geometry_node_bake_single`) or by stepping frames in order in background.
- Judge by number: the lowest vertex `min_z` should sit at the collider top (contact, no tunnelling).
- Agent loop: **define the look** (the solver table is the first decision), **write source**, **judge** (`min_z`), **add complexity** (64 → 128 → 256 divisions).
- Does not transfer: the pack's own `sim_setup.py` and `look()` helper; we write the bpy ourselves.

**From matthias-research/pages tenMinutePhysics (MIT).**
- Twenty-odd single-file browser simulations with their maths: XPBD cloth and soft bodies, self-collision by spatial hash, FLIP water, Eulerian smoke, height-field water, rigid bodies. Each is a few hundred lines of plain JavaScript.
- Use as the reference implementation when a study needs a solver of its own inside `web.capture` (a deterministic step driven from the page's seek time) or `sandbox.run` (NumPy port), where Blender is too slow or the look is 2D.
- Step from the seek time, never from wall time: `steps = round(t * 60)`, re-run from frame 0 or cache states, so `web.capture` frames replay.
- Agent loop: **look up** (the method), **write source**. Does not transfer: mouse interaction; WebGPU variants (our capture is SwiftShader WebGL).

**From kanaworksai-hue/effekseer-vfx-skill skills/vfx-review (MIT).**
- An effect is judged by a reviewer who sees only pictures: one strip of the whole timeline, one sheet of key frames with frame numbers, optionally last round above this round, and a brightened strip for dark effects. The reviewer may not read the code or the author's notes, and writes scores to a file.
- Ours: `video.frames` (count spread evenly) → `image.sheet` for the strip; a second sheet stacking the previous world state's strip over the current one; the judge prompt gets the sheets and the brief's one design sentence only.
- Record per effect: category, element, duration, peak frame, impact frame: the peak and impact frames are the ones to sample at full size.
- Agent loop: **judge and compare**. Does not transfer: Effekseer's own recipe format.

**From Kazama-Suichiku/Houdini-Agent skills pyro, flip-ocean, rbd-destruction, dop-simulation (MIT; descriptions and one file's tables read).**
- Index and vocabulary only: Houdini's SOP-level solvers name the stages any destruction, fire or liquid study has (source → solve → post-process and surface → cache). Kept as the cross-check for our Blender routes; no Houdini op exists or is proposed.
- FLIP Fluids bakes only after its first-run marker exists and refuses a scene with no domain or two domains; the image writes the marker, the script must make exactly one `TYPE_DOMAIN` and save the .blend before `bake_fluid_simulation_cmd()`, and a FLIP surface is meshed from particles, so judge volume within 15 percent, not the 5 percent a rigid shell holds (read in the add-on's installation_utils.py and bake_operators.py, checked by worker/blender_flip_proof.py at bake).
