---
name: render-box-ros-2-and-robot-software-integration
description: Package a checked robot model and its motions for robot software: a description with meshes, controller and joint-name configuration, launch files, and trajectories in the form ROS 2, MoveIt and Gazebo read. Use it for "give me a ROS 2 package of this arm". Not for making the model, planning the motion, or a benchmark task folder.
---

# ROS 2 and robot software integration

Use it when what was made in simulation has to open in the software robot teams run: "give me a ROS 2 package for this arm", "write the rollout as an MCAP I can open in Foxglove", "export these episodes as a LeRobot dataset", "make a MoveIt config", "wrap this model as an FMU".

Not for: training a policy (`render-box-imitation-learning-and-small-vision-language-action-policies`, `render-box-reinforcement-learning-policy`), running ROS itself (no ROS runtime is offered here; the product is files), benchmark task folders (the existing `render-box-robotics-export` skill writes the ALE form only), or the model itself.

## What done looks like

- **The package or file validates with its own tools**: `check_urdf` passes; xacro expands with no error; an MCAP reads back with the declared message counts; a LeRobot dataset loads and its `info.json` totals match.
- **Names are one-to-one**: every joint, actuator and sensor in the simulation has the same name in the export, or a mapping file says otherwise.
- **Units and frames are stated** (rad, m, s; frame convention) and round-trip: joint positions read back equal the rollout within 1e-6.
- **Controller files are consistent**: every joint in the controllers YAML exists with the interfaces it claims.
- **Licences of copied meshes** are carried into the package.
- **Episode data passes quality checks**: no idle head or tail over 1 s or 10 percent; timestamp gaps under twice the period; rate within 10 percent of declared (thresholds from the harvested robot-data-quality skill).

## Define the target first

Which software and version (ROS 2 Jazzy or Humble; MoveIt 2; Gazebo Harmonic; LeRobot dataset v3; Foxglove; Rerun); what is exported (description, controllers, planning config, logged data, a policy); the robot's controller type (joint trajectory, diff drive, gripper); rates.

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Description package**: an export ros2 operation *(to add)* writes `package.xml`, `CMakeLists.txt`, `urdf/` (xacro), `meshes/`, `config/ros2_controllers.yaml`, a launch file, and the `<ros2_control>` block naming `mujoco_ros2_control` or `gz_ros2_control` as the hardware. Today: `sandbox.run` can template the text files; nothing validates them.
2. **Planning config**: an export ros2 operation *(to add)* writes the SRDF (groups, end effector, collision pairs disabled after sampling with coal), `kinematics.yaml`, `joint_limits.yaml`.
3. **Logged data**: an export dataset operation *(to add)* from `physics.run` rows or `physics.control` steps: joint states, transforms, camera images, actions. rosbags writes ROS 2 message encodings without ROS installed.
4. **Co-simulation**: an export fmu operation *(to add)* (PythonFMU) wraps a model as an FMI 2.0 block; FMPy validates it.
5. **Policy**: an exported ONNX policy file is placed in the package with its input and output layout; making it belongs to `render-box-reinforcement-learning-policy`.
6. **Check**: a robot check operation *(to add)* on the exported URDF; read-back of the data file.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (joint names, order, limits and units in the package equal the model's, 100 percent; a replayed trajectory ends within 1 mm) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the package check report; the last step of the replay) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with ros 2 and robot software integration"}`; `docs_list {q: "what number passes for ros 2 and robot software integration"}`; `docs_list {q: "what should I do first on ros 2 and robot software integration"}`.
**ROS 2 package.** `export.ros2 {model, name, interface}` writes `<name>_description` (URDF and xacro with `ros2_control`, `controllers.yaml`, a launch file) and reads its URDF back in MuJoCo; no ROS 2 runs, so build and launch the package on a ROS machine.

**Sources.** `world.render.json` · `src/look.md` · `src/robot.xml` · `src/export_package.py` · `src/lint_package.py` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/export_package.py"}` as saved in the recipe; writes the package folder (description, meshes, controller and launch files) and `check.json`; seconds.
**Judge.** From `check.json`: joint names, order, limits and units equal the model's in 100 percent of joints; every mesh path resolves; 0 files outside the package. Replay one exported trajectory through `physics.control` and read it with `physics.measure`: 0 limit violations, end pose within 1 mm. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 description and meshes — check: joint count, names and limits equal the model's; every mesh path resolves · 2 controller and joint-name configuration — check: every actuated joint appears exactly once, with its unit · 3 launch files and package manifest — check: the static lint passes with 0 errors · 4 trajectory replay (lookup) — check: the same end pose within 1 mm as the source motion · 5 notes for a live stack (lookup) — check: the person runs it there; not judged here, and the write-up says so. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | check_urdf passes; controllers YAML joints all exist; MCAP joint states equal rollout within 1e-6 |
| Dexterous hand | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | mimic and coupled joints listed in a mapping file |
| Bimanual and mobile manipulator | core | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | dataset loads; 14-value action layout named; fps matches timestamps |
| Wheeled and tracked robot | core | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | wheel radius and separation in YAML equal the model's; scan and odom topics in the log |
| Custom mechanism, actuator and home-built robot | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | FMU validates in FMPy; STEP reopens with the same volume |
| Humanoid | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | joint order mapping file complete |
| Quadruped and legged robot | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | policy input and output layout written beside the ONNX file |
| Drone and aerial vehicle | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | IMU and pose topics at declared rates |
| Rigid bodies and contact | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | object opens in the target with the same mass |
| Articulated objects and furniture | works | no exporter beyond the ALE benchmark folder; no URDF writer; no data-log writer | joint ranges equal after export |
| Cloth, rope and thin shells | works |  | hanging rope sag against the catenary; Mattiasson elastica for a bending strip; triangle-pair intersection count; first frame equals the pattern |
| Soft bodies, elastic solids and soft robots | works |  | cantilever sag against Euler-Bernoulli; time-step halving; first frame equals rest shape |
| Liquids | edge |  | dam-break front against Martin and Moyce and the Ritter bound; volume conservation; hydrostatic pressure at rest |
| Smoke, gas and aerodynamics | edge |  | NACA 0012 polar; cylinder Strouhal number at Re 100; lid-driven cavity centreline against Ghia; three-mesh Richardson estimate |
| Granular material and powders | edge |  | column-collapse run-out against Lube; hopper discharge against Beverloo; angle of repose; energy decay |
| Fracture and destruction | edge |  | centre-cracked plate stress intensity against the handbook formula; notched tension test load curve; Kalthoff-Winkler crack angle; mass conservation of fragments |
| Heat transfer and thermal management | edge |  | transient slab against the Fourier series; NAFEMS T4; natural-convection cavity Nusselt number against de Vahl Davis; energy balance |
| Structures under load | edge |  | cantilever tip deflection and first frequency; NAFEMS LE1 and LE10; reactions against loads; mesh refinement |

## Add complexity in this order

URDF with meshes → xacro with parameters → `ros2_control` block and controllers YAML → launch file → MoveIt SRDF → logged joint states → cameras and transforms → dataset with episodes and tasks → FMU.

## Sub-kinds

ROS 2 description package · MoveIt configuration · Gazebo world and SDF · data log (MCAP, rosbag2) · learning dataset (LeRobot, robomimic HDF5) · viewer recording (Rerun) · co-simulation unit (FMU).

## How it is verified

Structural validators (urdfdom, xacro, the MCAP reader, LeRobot's loader, FMPy) · round-trip numbers (positions, timestamps, image hashes) · the exported URDF converted back and stepped: same mass and joint count as the source · a file tree listing against the expected ROS 2 package layout. Honest limit: nothing proves it launches in ROS until someone launches it.

## Benchmarks that exercise this

- **BARN / Arena-Rosnav**: runs as ROS packages against Gazebo worlds: the export form for the wheeled column.
- **ALOHA sim**, **robomimic** (5 tasks), **LIBERO**: ship demonstrations as HDF5 or LeRobot datasets; an exported dataset must load in their trainers.
- **RobotWorld**, **RLE-Bench**, **ALE**: a recorded run or submission folder graded by a separate verifier: the pattern for a log that must read back.
Success checks measure: the consumer loads the files and its own evaluation runs. No benchmark found scores a URDF or ROS package for correctness (request filed).

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

ros2_control, ros2_controllers, mujoco_ros2_control, gz_ros2_control, MoveIt 2, robot_state_publisher (conventions), Nav2 (parameter file form), xacro, urdfdom, MCAP, rosbags, LeRobot dataset format, any4lerobot, robomimic HDF5, Rerun, FMPy, PythonFMU, mjcf_urdf_simple_converter.
- `log.write` writes a record as an MCAP log (one JSON channel per array) or HDF5, and `log.read` reads it back to check the topics and rates.
- `export.fmu` writes a linear plant as an FMI 2.0 co-simulation source FMU with a NumPy step response to check it against.

## Not available yet

- Nothing in this skill has been run on Render Box; its numbers are starting values from published work.
- Operations the steps mark *(to add)* do not exist: export ros2, export dataset, export fmu, robot check. Until they do, follow the "Today" route of each step.
- No ROS 2, Gazebo or MoveIt is in the worker image: a package is written and checked as files, and nothing is launched here.

Common failures and their fixes are in `lessons.md`.
