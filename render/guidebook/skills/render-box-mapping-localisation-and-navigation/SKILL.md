---
name: render-box-mapping-localisation-and-navigation
description: Make a mobile robot find its way in simulation: a world with a true floor plan, range and odometry readings, a map, a pose estimate, a path and a drive that reaches the goal, each scored against ground truth. Use it for "test my SLAM on a warehouse loop", "navigate this floor". Not for arm motion planning or for driving on roads.
---

# Mapping, localisation and navigation

Make a mobile robot find its way in simulation: a world with a true floor plan, range and odometry readings, a map, a pose estimate, a path and a drive that reaches the goal, each scored against ground truth. Use it for "test my SLAM on a warehouse loop", "navigate this floor". Not for arm motion planning or for driving on roads.

## What done looks like

- **A world** with a true floor plan and a robot model that drives in it.
- **Readings**: range scans and odometry generated from the true drive, with stated noise.
- **A map** and its overlap with the true floor plan.
- **A pose estimate** over time and its error against the true pose.
- **A drive to the goal**: final distance, path length against the shortest path, wall contacts.
- **The seeds and the noise values** that reproduce it.

## Define the target first

Write the robot (footprint, wheel base, top speed), the sensor (range, field of view, rate, noise), the world size, and the numbers that count: goal tolerance, pose error, map overlap, how many seeds must pass. Decide which part is under test (mapping, localisation, planning, the whole stack) and give the others ground truth.

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **World and robot**: walls as boxes in MJCF from a floor plan image or a list of segments; a two-wheel or four-wheel base with velocity actuators. Settle and check with `physics.run`.
2. **Drive**: a `physics.control` session a control interval at a time, or a kinematic model in `sandbox.run` when contact does not matter.
3. **Readings**: `nav.map` `scan` casts range scans exactly against walls, boxes and circles along poses or a `vehicle.run` trace, with seeded range and odometry noise.
4. **Plan** on the true map first (grid search or a sampling planner) and follow the path with a simple controller.
5. **Localise** with `nav.map` `localise`: Monte Carlo localisation on the true map (likelihood field, low-variance resampling); pose error is scored against truth.
6. **Lanes** for a road: `nav.map` `lanes` reads a top-down intensity grid, masks moving traffic and writes lines and centrelines.
7. **Map** with `nav.map` `occupancy`: log-odds occupancy from scans, with correlative scan matching on the odometry poses; IoU and precision against the true plan.
8. **Score** in `src/evaluate.py` against ground truth; `physics.measure` on the true drive for wall contacts.
9. **Repeat over seeds** and report the share that pass.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (goal reached within 0.1 m with zero wall contacts; pose error under 0.1 m and 3 degrees; map overlap with truth above 0.9) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (every 100 steps of the drive; the final step) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with mapping, localisation and navigation"}`; `docs_list {q: "what number passes for mapping, localisation and navigation"}`; `docs_list {q: "what should I do first on mapping, localisation and navigation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/world.xml` · `src/robot.xml` · `src/nav_run.py` · `src/evaluate.py` · `assets/<floor plan>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/nav_run.py"}` as saved in the recipe; writes the estimated path, the map as an image and `nav.json`; minutes.
**Judge.** From `nav.json`: final distance to goal under 0.1 m; pose error under 0.1 m and 3 degrees at every 100th step; map overlap with the true floor plan above 0.9. `physics.measure` on the true drive: 0 contacts with walls. Look at the map over the floor plan. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 known map and known pose, path following — check: goal within 0.1 m; 0 wall contacts · 2 localisation on a known map with noisy odometry — check: pose error under 0.1 m and 3 degrees · 3 mapping from range readings — check: overlap with the true floor plan above 0.9 · 4 both at once with a closed loop (lookup) — check: trajectory error under 0.2 m on a 50 m loop · 5 moving obstacles and replanning (lookup) — check: 10 of 10 seeds without a collision. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

Fits Wheeled and tracked robot; Bimanual and mobile manipulator (the base); Quadruped and legged robot; Drone and aerial vehicle; Boat and underwater vehicle; Factory cell, conveyor and warehouse; Crowds, traffic and agents. Road driving has its own rules and data and is not covered here.

## Add complexity in this order

Known map and pose · path following · localisation · mapping with true pose · both at once · loop closure · moving obstacles · a second floor or a larger world. Stop at the first level that answers the request.

## Sub-kinds

Path planning on a known map · localisation only · mapping only · exploration of an unknown floor · navigation among moving obstacles · multi-robot coverage · visual navigation from a camera.

## How it is verified

Goal distance and wall contacts from the true drive (required). Pose error over time. Map overlap with the true floor plan. Path length against the shortest path. The share of seeds that pass. State the noise model, because results without it mean nothing.

## Benchmarks that exercise this

Arena-Rosnav (navigation among obstacles, success and collisions), and the object-goal and vision-language navigation suites built on Habitat and AI2-THOR (success and path-length-weighted success). They need their own simulators and scene sets; read them for task and metric design.

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

Today: MuJoCo through `physics.run`, `physics.control`, `physics.measure`; `nav.map` for scans, occupancy maps and particle-filter localisation; `plan.motion` `grid` for paths; `vehicle.run` `wheeled` for the drive. Candidates to add: Navigation2 and slam_toolbox (need ROS 2), OMPL, GTSAM, Open3D, a lidar and depth sensor output on the physics operations.

## Not available yet

- `nav.map` is 2D; there is no ROS 2, no navigation stack and no 3D lidar or depth output in the image. Global localisation in a symmetric plan can lock onto the wrong place: start from a known pose or add landmarks.
- No research sheet exists for this row yet; this skill is written from the demand notes and general practice, and nothing in it has been run on Render Box.

Common failures and their fixes are in `lessons.md`.
