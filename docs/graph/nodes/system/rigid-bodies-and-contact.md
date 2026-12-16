# Rigid bodies and contact

Physical system · `system:rigid-bodies-and-contact`

Solid objects that do not deform, moving freely and touching each other and the ground. It is the medium under almost every robot scene, and a subject of its own:

- Source: docs/systems/rigid-bodies-and-contact.md
- Also called: MuJoCo rigid bodies, bouncing ball, collision and friction, contact dynamics, domino run, falling objects, object pile, rigid body simulation, stacking boxes
- 'falling objects' also names, in rank order: `skill:render-box-simulation-study`

## Links

- uses [env.rollout](../op/env.rollout.md) (`op:env.rollout`): docs/systems/rigid-bodies-and-contact.md:243 names env.rollout
- uses [foley.events](../op/foley.events.md) (`op:foley.events`): docs/systems/rigid-bodies-and-contact.md:165 names foley.events
- uses [measure.trajectory](../op/measure.trajectory.md) (`op:measure.trajectory`): docs/systems/rigid-bodies-and-contact.md:124 names measure.trajectory
- uses [mesh.collision](../op/mesh.collision.md) (`op:mesh.collision`): docs/systems/rigid-bodies-and-contact.md:30 names mesh.collision
- uses [physics.batch](../op/physics.batch.md) (`op:physics.batch`): docs/systems/rigid-bodies-and-contact.md:29 names physics.batch
- uses [physics.control](../op/physics.control.md) (`op:physics.control`): docs/systems/rigid-bodies-and-contact.md:57 names physics.control
- uses [physics.fit](../op/physics.fit.md) (`op:physics.fit`): docs/systems/rigid-bodies-and-contact.md:120 names physics.fit
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`): docs/systems/rigid-bodies-and-contact.md:28 names physics.measure
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): docs/systems/rigid-bodies-and-contact.md:28 names physics.run
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): docs/systems/rigid-bodies-and-contact.md:34 names sandbox.run
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): docs/systems/rigid-bodies-and-contact.md:46 names web.capture

## Linked from

- [Agents' Last Exam (ALE)](../benchmark/ale.md) (`benchmark:ale`) serves this
- [Articulate-Anything](../benchmark/articulate-anything.md) (`benchmark:articulate-anything`) serves this
- [BlenderGym](../benchmark/blendergym.md) (`benchmark:blendergym`) serves this
- [BOP Challenge (6D pose)](../benchmark/bop.md) (`benchmark:bop`) serves this
- [BuildArena](../benchmark/buildarena.md) (`benchmark:buildarena`) serves this
- [CAD-Recode / cadrille](../benchmark/cad-recode.md) (`benchmark:cad-recode`) serves this
- [CADAgentBench](../benchmark/cadagentbench.md) (`benchmark:cadagentbench`) serves this
- [CADBench (BlenderLLM)](../benchmark/cadbench.md) (`benchmark:cadbench`) serves this
- [CaP-X (CaP-Gym, CaP-Bench)](../benchmark/cap-x.md) (`benchmark:cap-x`) serves this
- [Code as Policies (RoboCodeGen)](../benchmark/code-as-policies.md) (`benchmark:code-as-policies`) serves this
- [CodeActionBench](../benchmark/codeactionbench.md) (`benchmark:codeactionbench`) serves this
- [ControlHarbor](../benchmark/controlharbor.md) (`benchmark:controlharbor`) serves this
- [DrEureka](../benchmark/dreureka.md) (`benchmark:dreureka`) serves this
- [Embodied First Exam (EFE)](../benchmark/embodied-first-exam.md) (`benchmark:embodied-first-exam`) serves this
- [Embodied Playground](../benchmark/embodied-playground.md) (`benchmark:embodied-playground`) serves this
- [Eureka](../benchmark/eureka.md) (`benchmark:eureka`) serves this
- [Eurekaverse](../benchmark/eurekaverse.md) (`benchmark:eurekaverse`) serves this
- [Frontier-Eng](../benchmark/frontier-eng.md) (`benchmark:frontier-eng`) serves this
- [Fusion 360 Gallery (reconstruction, assembly)](../benchmark/fusion360-gallery.md) (`benchmark:fusion360-gallery`) serves this
- [Gen2Sim](../benchmark/gen2sim.md) (`benchmark:gen2sim`) serves this
- [GenSim](../benchmark/gensim.md) (`benchmark:gensim`) serves this
- [GenSim2](../benchmark/gensim2.md) (`benchmark:gensim2`) serves this
- [Gym-Anything for Robotics (RoboWorld)](../benchmark/gym-anything-robotics.md) (`benchmark:gym-anything-robotics`) serves this
- [Holodeck](../benchmark/holodeck-generator.md) (`benchmark:holodeck-generator`) serves this
- [HoloOcean](../benchmark/holoocean.md) (`benchmark:holoocean`) serves this
- [Infinigen (Indoors and Articulated)](../benchmark/infinigen.md) (`benchmark:infinigen`) serves this
- [Infinite Mobility](../benchmark/infinite-mobility.md) (`benchmark:infinite-mobility`) serves this
- [Language to Rewards](../benchmark/language-to-rewards.md) (`benchmark:language-to-rewards`) serves this
- [LapGym (sofa_env)](../benchmark/lapgym.md) (`benchmark:lapgym`) serves this
- [ManiSkill-ViTac Challenge](../benchmark/maniskill-vitac.md) (`benchmark:maniskill-vitac`) serves this
- [OMNI-EPIC](../benchmark/omni-epic.md) (`benchmark:omni-epic`) serves this
- [ORBIT-Surgical](../benchmark/orbit-surgical.md) (`benchmark:orbit-surgical`) serves this
- [PartNet-Mobility](../benchmark/partnet-mobility.md) (`benchmark:partnet-mobility`) serves this
- [PHYRE](../benchmark/phyre.md) (`benchmark:phyre`) serves this
- [PhyScene](../benchmark/physcene.md) (`benchmark:physcene`) serves this
- [PolaRIS](../benchmark/polaris.md) (`benchmark:polaris`) serves this
- [Real2Code](../benchmark/real2code.md) (`benchmark:real2code`) serves this
- [Real2SimLab](../benchmark/real2simlab.md) (`benchmark:real2simlab`) serves this
- [RLE-Bench](../benchmark/rle-bench.md) (`benchmark:rle-bench`) serves this
- [RoboARCade](../benchmark/roboarcade.md) (`benchmark:roboarcade`) serves this
- [RoboArena](../benchmark/roboarena.md) (`benchmark:roboarena`) serves this
- [RoboChallenge (Table30)](../benchmark/robochallenge.md) (`benchmark:robochallenge`) serves this
- [RoboCup Soccer Simulation (2D/3D) and RoboCup@Home sim](../benchmark/robocup-sim.md) (`benchmark:robocup-sim`) serves this
- [RoboGen](../benchmark/robogen.md) (`benchmark:robogen`) serves this
- [Robot Daily Exam](../benchmark/robot-daily-exam.md) (`benchmark:robot-daily-exam`) serves this
- [RoboTwin 2.0 task and code generator](../benchmark/robotwin-generator.md) (`benchmark:robotwin-generator`) serves this
- [RobotWorld](../benchmark/robotworld.md) (`benchmark:robotworld`) serves this
- [RoboUniverse-10K](../benchmark/robouniverse-10k.md) (`benchmark:robouniverse-10k`) serves this
- [RoCoBench](../benchmark/rocobench.md) (`benchmark:rocobench`) serves this
- [SceneEval](../benchmark/sceneeval.md) (`benchmark:sceneeval`) serves this
- [AccelNet Surgical Robotics Challenge](../benchmark/surgical-robotics-challenge.md) (`benchmark:surgical-robotics-challenge`) serves this
- [SurRoL](../benchmark/surrol.md) (`benchmark:surrol`) serves this
- [TacSL (Isaac Lab tactile)](../benchmark/tacsl.md) (`benchmark:tacsl`) serves this
- [Tactile Gym 2.0](../benchmark/tactile-gym.md) (`benchmark:tactile-gym`) serves this
- [TACTO](../benchmark/tacto.md) (`benchmark:tacto`) serves this
- [Text2CAD / DeepCAD family](../benchmark/text2cad.md) (`benchmark:text2cad`) serves this
- [Text2Reward](../benchmark/text2reward.md) (`benchmark:text2reward`) serves this
- [Text2Sim](../benchmark/text2sim.md) (`benchmark:text2sim`) serves this
- [URDFormer](../benchmark/urdformer.md) (`benchmark:urdformer`) serves this
- [VABAR](../benchmark/vabar.md) (`benchmark:vabar`) serves this
- [VMAS](../benchmark/vmas.md) (`benchmark:vmas`) serves this
- [VoxPoser](../benchmark/voxposer.md) (`benchmark:voxposer`) serves this
- [Virtual RobotX (VRX)](../benchmark/vrx.md) (`benchmark:vrx`) serves this

## In each project type

- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`): fit core. Route: world > physics.run > physics.measure (scene check) > physics.control or sandbox.run (oracle) > sandbox.run (verify.py at 0 and 1) > world_branch (instances i0..iN) > world_export > render ale export > render ale lint > render env seal > render env export --to gymnasium, maniskill, dm-control, mjx or isaac-lab (the benchmark's own form). Gap: none. The field already benchmarks this system; copy its success predicates.
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`): fit core. Route: physics.run > physics.measure (reference solution) > notebook.grade (tests file; must_fail starter and named wrong answers, must_pass solution; lab_page for the browser) > typst.compile (hand-out) > manim.render or physics.measure frames (one animation). Gap: none. Canonical lab: pendulum period, block on an incline, a bouncing ball against the formula
- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`): fit works. Route: video.camera_solve > video.tag_poses (one tag per body, world_tag on the floor) > physics.fit (mass, friction, restitution) > physics.run replay > world_version. Gap: none. Twin = versioned model + parameters with uncertainty + logs; never overwrite a version.
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`): fit core. Route: physics.run > physics.measure (plus half and quarter step runs as items) > measure.convergence (half and quarter step) > report.build (numbers.json, figures; every number checked in report.json). Gap: none. The standard paid deliverable for this system.
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`): fit core. Route: physics.batch (choose the row) -> physics.run -> physics.measure -> blender.render -> foley.events -> ffmpeg.run. Gap: none. The colliding-blocks kind of film: a count or conserved quantity as the punchline.
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`): fit core. Route: sandbox.run (Rapier 2D or 3D in node, fixed step, scripted inputs, bake, render.tracks.v1 out) > sandbox.run (verifier on the bake) > web.capture. Gap: none. A playable-looking toy of rigid bodies: fixed clock, scripted input, a goal a verifier checks.
- [render-box-geometry-clean-up-meshing-and-case-setup](../skill/render-box-geometry-clean-up-meshing-and-case-setup.md) (`skill:render-box-geometry-clean-up-meshing-and-case-setup`): fit no. Route: none. Gap: a loose rigid body is simulated from collision hulls and mass, which is Sim-ready asset preparation; there is no solver case to mesh. Nearest system that can: Structures under load.. Not a use of this task type.
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`): fit works. Route: model > sandbox.run (hand calculation) > physics.run (static hold, worst poses) > physics.control or physics.run (required motion) > physics.batch (range, payload, slope, sensitivity rows) > physics.measure > measure.mechanism > typst.compile (verdict). Gap: none. Tip, slide and drop questions for products with no joints.
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`): fit works. Route: env.rollout record states of the expert on a reward-term package > policy.train method clone (Push-T style BC with a coverage score) > env.rollout policy.json on the frozen episodes > physics.measure on the recorded rows. Gap: none. Built: policy.train and env.rollout.
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`): fit core. Route: page loads MuJoCo 4.0.1 WebAssembly from /opt/tools/vendor/mujoco/mujoco.js and steps the same .xml physics.run measures > interactive.play. Gap: none. The easiest cell: Rapier is already in the open image.
- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`): fit no. Route: none. Gap: loose bodies do not find their way. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`): fit works. Route: plan.motion (rrt_connect with a free joint: an SE(3) body). Gap: none. Assembly and disassembly paths.
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`): fit core. Route: physics.run (nominal) > physics.optimize (design.json: bounds, steps, objective; Sobol sample, first-order and total indices, bounded search) > physics.run (out/model_best.xml) > physics.measure. Gap: none. Which parameters of a rigid bodies matter, and the best design within bounds.
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`): fit works. Route: robot environment package with its success predicate and frozen episodes (render env lint) > env.rollout (return and success over seeds on a fixed suite) > metrics.json (success_rate, success_interval_95, no_divergence, success_pass). Gap: none. env.rollout runs it.
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`): fit core. Route: video.camera_solve > image.geometry > video.segment > real2sim.reconstruct > mesh.from_depth (the segmented depth pictures and solved cameras fused into one closed mesh) > mesh.collision > mesh.collision_set (parts from a manifest: hulls, visual meshes, one scene.xml; mass and inertia from the hulls at the scene's density) > physics.run > measure.xray. Gap: none. The core cell: fix this route first.
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`): fit works. Route: define task file (obs, action, reward terms, termination, success) > physics.run to try the model > policy.train method search (classic control and pushing: cartpole, pendulum, Push-T, block stacking) > env.rollout policy.json over seeds on MuJoCo C > physics.measure on the recorded rows. Gap: none. Built: policy.train and env.rollout.
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`): fit no. Route: none. Gap: A loose rigid body has no joints: preparing it is Sim-ready asset preparation. Nearest system that can: Articulated objects and furniture.. No joints: this is Sim-ready asset preparation.
- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`): fit works. Route: robot.check > export.ros2 (URDF and xacro, ros2_control, controllers, launch) > log.write (mcap or hdf5; LeRobot tables by the demonstration writers from physics.run or physics.control) > export.fmu (proposed) > read back. Gap: none. Objects as SDF or USD assets for other simulators.
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`): fit core. Route: cad.build / mesh.collision (new parts) > physics.compose (fixtures from its library: table, shelf, bin, conveyor, pallet_rack, guard, cabinet, drawer_unit, door; objects; cameras; seeded resets) > physics.run (settle, frames) > physics.control (prove the success predicate) > physics.batch (N resets). Gap: none. A task scene around a rigid bodies: fixtures, loose objects, cameras, reset distribution and a success test.
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`): fit works. Route: rbenv controller mocap_weld (the mocap body's pose is the target each step) > env.rollout or demo.generate. Gap: none. A scripted pusher or juggler; the controller acts on bodies through actuators.
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`): fit works. Route: declare sensors, sites and cameras in MJCF > physics.run (trace) > sensor.simulate (seeded noise, bias, delay, dropout; lidar from a site) > dataset.labels (RGB, depth and segmentation from the same states, up to 1,024 pictures and 8 cameras). Gap: none. Cameras over a pile for perception data.
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`): fit core. Route: model.preview > mesh.collision_set (manifest of the asset's parts: hulls a part, visual.obj or visual.stl beside them, out/scene.xml with visual geoms in group 1 and hulls in group 3; MuJoCo gives mass and inertia from the hulls at a density) > mesh.collision (density: mass and inertia written out; primitives: boxes, round 14) > sandbox.run (friction and density in scene.xml) > physics.run (drop, slope) > physics.measure. Gap: none. The heart of this row; works today except mass.
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`): fit works. Route: physics.fit nominal values from a recording > env.rollout with randomize (object mass +/- 20%, friction 0.3 to 1.0, restitution, size +/- 5%) > per-parameter survival (metrics.json randomization) > policy.export (ONNX with the normalisation inside, parity with the trained policy, actions inside their scale, answer time within the control period) > sim-to-sim replay of the same policy.json with env.rollout under a second randomize seed > deployment note. Gap: none. Works once the row's operation exists.
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`): fit core. Route: physics.run > measure.dynamics (contact normal force, base reaction, joint torques) > physics.measure > same run at half the step. Gap: none. One question about a rigid bodies, answered with a number, a plot, a convergence line and a sanity case.
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`): fit core. Route: sandbox.run (skills/render-box-solver-or-simulator-written-from-scratch/examples/solver_template.py grown to the case; out/errors.json at 3 or more resolutions with the conserved quantity) > measure.convergence (observed order, drift) > cross-check: physics.run / physics.batch on the same drop > sandbox.run (plots). Gap: none. Smallest form first, prove it against a closed form, then add dimensions; speed last.
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`): fit core. Route: write the recipe as params (scatter box, count, seed, cameras, size, objects; parts true for links) > physics.run trace or dataset.labels' own settle > dataset.labels (colour, 16-bit masks and depth, COCO, YOLO and BOP, poses and joint axes) > load check with the format's reference reader. Gap: none. Build first.
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`): fit core. Route: video.camera_solve > video.tag_poses (one tag per body, world_tag; one tracks .json a throw) > physics.fit (target the first throw, logs up to seven more: one fit for all, recording n starting from the model's keyframe n; mass, friction, geom_timeconst and geom_dampratio for the bounce shared, qvel0:<joint>@<n> each throw's own start speed) over the 3D tracks. Gap: none. Fit few parameters, one excitation each; validate on a log the fit never saw.
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`): fit works. Route: define task and success predicate > demo.generate (expert plan: sampling planner on the package's reward terms; or expert waypoints: a scripted action table; for this system: scripted or planner pushes; trained-policy rollouts) > keep successes only > env.rollout (record states) runs the expert's policy.py > render env episodes --to robomimic or lerobot (also d4rl, minari, rlds). Gap: none. Works once the row's operation exists.
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`): fit core. Route: physics.run + physics.measure on the analytic case > measure > compare with tolerance > refine step or mesh twice > report observed order. Gap: none. Expected numbers are closed-form or from the cited benchmark; re-derive before use.
