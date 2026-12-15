---
name: render-box-game-or-toy-physics-prototype
description: Make physics that is fun or clear rather than accurate: a marble run, a physics puzzle, a catapult game, a ragdoll, a pinball table, a stacking toy, as a small project that runs on a fixed clock with a replay that proves it and a short film. Use it for "a marble-run toy", "a catapult puzzle level". Not for an engineering answer, a robot training environment or a page played live.
---

# Game or toy physics prototype

Use it when a person wants physics that is fun or clear rather than accurate: a marble run, a
physics puzzle, a catapult game, a ragdoll, a pinball table, a stacking toy, a small Godot level,
a desk-toy simulation. The product is a small project that runs by a fixed clock, a replay that
proves it, and a short film.

Not for: an engineering answer (`render-box-single-simulation-study`), a robot training environment (*Scene
and task environment*), a page a person plays live (`render-box-interactive-simulation-demo`: Render Box
captures frames; it does not host input), or an exported standalone game (the image has no Godot
export templates).

## What done looks like

- **A project** that runs headless: scene, script, a fixed timestep, seeded spawns.
- **A replay file**: inputs as a function of the step number, and the final state it must reach.
- **Determinism**: the same replay twice gives the same final state (to the bit in one engine
  build).
- **A goal with a verifier**: a predicate on state (ball in cup; tower above 1 m for 3 s), true
  for the solving replay and false for a null replay.
- **Feel targets** stated as numbers: jump apex and time, fall speed cap, bounce count, time to
  rest.
- **A film**: frame count equal to steps over frame rate, no interface on the frames.

## Define the target first

Write the toy in one sentence (what the player or the script does, what should happen, what makes
it satisfying) and the two or three feel numbers. Choose 2D or 3D and the engine:

| Need | Engine today |
| --- | --- |
| 3D bodies in a script, baked then drawn | Rapier in node (`sandbox.run`) |
| A whole game loop with scenes and scripts | Godot 4 headless under Xvfb (`sandbox.run`) |
| 2D in a page | Phaser or PixiJS with Rapier 2D, captured by `web.capture` |
| 2D in Python | *(to add: pymunk)* |
| Robot-grade joints in a toy | MuJoCo (`physics.run`) |

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Probe** the image: `ls /opt/tools/bin/godot /opt/tools/vendor` in `sandbox.run`.
2. **Grey-box** the level: primitives only, real sizes chosen so that speeds read well.
3. **Fix the clock**: a constant step (1/60 s, with 4 to 8 sub-steps for fast bodies); never the
   wall clock. Godot: Movie Maker with `--fixed-fps`. Rapier: `world.step()` a counted number of
   times.
4. **Script the inputs** as a table keyed by step number.
5. **Bake** in `sandbox.run`: write every step's poses (`out/bake.js` or a tracks file).
6. **Verify the goal** from the baked state: the predicate for the solving replay and for a null
   one.
7. **Repeat the bake** and compare final states.
8. **Tune feel**: change gravity, restitution, friction and damping until the feel numbers hold;
   each change is a new bake.
9. **Draw**: a page that indexes the bake by frame (`web.snapshot` one frame first, then
   `web.capture`), or Godot's own frames.
10. **Sound** if wanted: contact events to `foley.events` (it reads `physics.measure` contacts
    today, so only MuJoCo-run toys have that path).

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (a 1 m fall takes 0.45 s within 5 percent; a 10-box stack stands 5 s; 60 steps a second with 200 bodies) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (seconds 1, 5 and 9) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with game or toy physics prototype"}`; `docs_list {q: "what number passes for game or toy physics prototype"}`; `docs_list {q: "what should I do first on game or toy physics prototype"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/game.js` · `src/input_script.json` · `assets/<sprites and sounds>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `web.capture {fps: 30, seconds: 10}` as saved in the recipe; writes a 10 s clip of the page run by the input script; about a minute.
**Judge.** `media.verify` expects 10 s at 30 fps. At seconds 1, 5 and 9: nothing has tunnelled through a wall, resting bodies are still, the scripted input reached the goal. The same seed gives the same final state twice. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 one body, gravity and a floor — check: a 1 m fall takes 0.45 s within 5 percent · 2 many bodies and stacking — check: a 10-box stack stands 5 s · 3 input and a goal — check: the scripted input reaches the goal; the same seed ends in the same state · 4 joints, triggers and feedback (lookup) — check: 60 steps a second held with 200 bodies · 5 sound and polish (lookup) — check: every impact has a sound within 50 ms. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: physics a person plays. Not for a generator.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Wheeled and tracked robot | core | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Road vehicle and driving | core | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Rigid bodies and contact | core | no 2D Python engine; Jolt unproven in a page; bakes have no tracks export for previs or Foley | two bakes bit-equal; goal predicate true for the solving replay, false for a null one |
| Articulated objects and furniture | core | no recipe for joints and motors in the image's Rapier or Godot | joint stays within limits through the replay; two bakes equal |
| Cloth, rope and thin shells | core | no cloth toy engine in the image | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Liquids | core | no interactive-rate 2D fluid or sand toy engine in the image; only a block of fluid on a floor; no containers, inflow or rigid coupling | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Fracture and destruction | core | hand-written toy model each time; no fracture operation; pre-fractured rigid pieces in `physics.run` are the only route | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Orbits and many-body gravity | core | hand-written toy model each time; no n-body operation | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Fixed-base arm and gripper | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Custom mechanism and hardware design | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Humanoid | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Quadruped and legged robot | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Drone and aerial vehicle | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Boat and underwater vehicle | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Soft bodies and elastic solids | works | hand-written toy model each time; no FEM with material models | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Smoke, gas and aerodynamics | works | hand-written toy model each time; no gas or aerodynamics operation | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Granular material and powders | works | no interactive-rate 2D fluid or sand toy engine in the image; no granular material model | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Structures under load | works | hand-written toy model each time; no FEM operation | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Molecules and particles | works | hand-written toy model each time; see `render-box-chemistry` | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Waves, optics and fields | works | hand-written toy model each time; no field solver operation | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Crowds, traffic and agents | works | no game-style agent toy beyond `crowd.run` | two bakes equal; feel numbers within 10 percent; frame count matches steps |
| Human body and biomechanics | works | arcade vehicle, character and ragdoll recipes are not in the skill | two bakes equal; feel numbers within 10 percent; frame count matches steps |

Rare: Dexterous hand, Bimanual and mobile manipulator, Soft and continuum robot, Heat and diffusion.

## Add complexity in this order

Bodies and gravity · walls and a goal · scripted input · joints and motors · triggers and scoring
logic in state (not on screen) · many bodies · art and lighting · sound.

## Sub-kinds

Marble run and Rube Goldberg chain · projectile game (catapult, basketball, golf) · stacking and
balance · pinball and breakout · ragdoll and character tumble · vehicle toy · rope and chain toys
(with the cloth and rope system) · physics puzzle with one action (the PHYRE form) · procedural
levels (the Kinetix form).

## How it is verified

Bit-equal final state from two bakes; the verifier true on the solving replay, false on the null
replay; frame count by `ffprobe`; no tunnelling at the fastest speed used (the fastest body moves
under half its size a sub-step, or CCD is on); feel numbers within 10 percent of target. Say
"repeatable", not "accurate".

## Benchmarks that exercise this

| Benchmark | Tasks | What its success check measures |
|---|---|---|
| PHYRE (`phyre`) | 50 | two target bodies touching for 3 s |
| Gymnasium classic control and Box2D (CartPole, Pendulum, BipedalWalker, LunarLander, CarRacing) (`gymnasium-classic-box2d`) | 10 | return thresholds in the registration (reward_threshold) and termination rules in each env file |
| RoboARCade (`roboarcade`) | not counted | per-task checks in each data pack |
| BuildArena (`buildarena`) | 9 | simulated transport distance, supported load or lift height; analyze/sim_*.py |
| BesiegeField (compositional machine design) (`besiegefield`) | not counted | simulated distance / throw range |
| Physion / Physion++ (`physion`) | 8 | accuracy vs ground truth and human judgements |
| Unity ML-Agents locomotion examples (Walker, Crawler, Worm) (`ml-agents`) | unclear | reward toward a target |
| Evolution Gym (`evogym`) | 32 | task reward (distance, height, carried object) |

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today (in the image): Godot 4.7.2, Rapier 2D and 3D, Jolt (unproven in a page), Phaser, PixiJS,
KAPLAY (wall-clock loop: avoid), PlayCanvas, node; MuJoCo. To add: pymunk, planck.js, matter.js
(to bake a person's existing demo), a scripted-input recipe and state dump for Godot, a tracks
export from Rapier bakes so previs and Foley can read them. Watch: Box3D, Box2D v3 bindings,
Kinetix. Rejected: cannon-es, ammo.js, Bevy (needs a Rust build), Unity and Unreal (licence).

## Not available yet
Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

Arcade vehicle, character and ragdoll recipes for `sandbox.run`, checked against `vehicle.run`: [recipes.md](recipes.md).
