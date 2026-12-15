# render-box-benchmark-environments

Render Box skill · `skill:render-box-benchmark-environments`

Produce the environments of a robot benchmark (LIBERO, Meta-World, robosuite, ManiSkill, the Control Suite, Habitat and 290 more) with Render Box: look up the suite's verdict and page, write the scene, objects, resets, success check and frozen episodes as files in a world, prove them, and ship each task with a hidden verifier. Use when asked to rebuild, extend or generate tasks for a named robot or embodied-agent benchmark.

- Source: skills/render-box-benchmark-environments/SKILL.md

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-benchmark-environments/examples/blendergym/README.md:17 names blender.render
- uses [cad.build](../op/cad.build.md) (`op:cad.build`): skills/render-box-benchmark-environments/SKILL.md:65 names cad.build
- uses [env.rollout](../op/env.rollout.md) (`op:env.rollout`): skills/render-box-benchmark-environments/SKILL.md:37 names env.rollout
- uses [human.build](../op/human.build.md) (`op:human.build`): skills/render-box-benchmark-environments/examples/virtualhome/README.md:13 names human.build
- uses [measure.mesh_match](../op/measure.mesh_match.md) (`op:measure.mesh_match`): skills/render-box-benchmark-environments/families.md:82 names measure.mesh_match
- uses [measure.trajectory](../op/measure.trajectory.md) (`op:measure.trajectory`): skills/render-box-benchmark-environments/SKILL.md:132 names measure.trajectory
- uses [mesh.collision](../op/mesh.collision.md) (`op:mesh.collision`): skills/render-box-benchmark-environments/SKILL.md:65 names mesh.collision
- uses [particles.batch](../op/particles.batch.md) (`op:particles.batch`): skills/render-box-benchmark-environments/SKILL.md:91 names particles.batch
- uses [physics.batch](../op/physics.batch.md) (`op:physics.batch`): skills/render-box-benchmark-environments/SKILL.md:71 names physics.batch
- uses [physics.control](../op/physics.control.md) (`op:physics.control`): skills/render-box-benchmark-environments/SKILL.md:73 names physics.control
- uses [physics.fit](../op/physics.fit.md) (`op:physics.fit`): skills/render-box-benchmark-environments/agent-built-tasks.md:125 names physics.fit
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-benchmark-environments/SKILL.md:63 names physics.run
- uses [policy.train](../op/policy.train.md) (`op:policy.train`): skills/render-box-benchmark-environments/SKILL.md:148 names policy.train
- uses [real2sim.fit_pose](../op/real2sim.fit_pose.md) (`op:real2sim.fit_pose`): skills/render-box-benchmark-environments/SKILL.md:66 names real2sim.fit_pose
- uses [real2sim.reconstruct](../op/real2sim.reconstruct.md) (`op:real2sim.reconstruct`): skills/render-box-benchmark-environments/SKILL.md:66 names real2sim.reconstruct
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-benchmark-environments/SKILL.md:62 names sandbox.run
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-benchmark-environments/SKILL.md:65 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-benchmark-environments/examples/gymnasium-robotics/README.md:21 names boxes
- uses [build123d](../tool/build123d.md) (`tool:build123d`): skills/render-box-benchmark-environments/examples/fusion360-gallery/README.md:17 names build123d
- uses [d2](../tool/d2.md) (`tool:d2`): skills/render-box-benchmark-environments/examples/mimicgen/README.md:22 names d2
- uses [gymnasium](../tool/gymnasium.md) (`tool:gymnasium`): skills/render-box-benchmark-environments/SKILL.md:69 names gymnasium
- uses [matplotlib](../tool/matplotlib.md) (`tool:matplotlib`): skills/render-box-benchmark-environments/examples/carla-leaderboard/README.md:12 names matplotlib
- uses [mink](../tool/mink.md) (`tool:mink`): skills/render-box-benchmark-environments/SKILL.md:89 names mink
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-box-benchmark-environments/SKILL.md:10 names mujoco
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-benchmark-environments/examples/metadrive/README.md:10 names numpy
- uses [pd](../tool/pd.md) (`tool:pd`): skills/render-box-benchmark-environments/examples/deepmimic/README.md:17 names pd
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-benchmark-environments/agent-built-tasks.md:183 names pin
- uses [python](../tool/python.md) (`tool:python`): skills/render-box-benchmark-environments/families.md:365 names python
- uses [robosuite](../tool/robosuite.md) (`tool:robosuite`): skills/render-box-benchmark-environments/SKILL.md:3 names robosuite
- uses [scipy](../tool/scipy.md) (`tool:scipy`): skills/render-box-benchmark-environments/families.md:142 names scipy
- uses [torch](../tool/torch.md) (`tool:torch`): skills/render-box-benchmark-environments/examples/vmas/README.md:3 names PyTorch

## Linked from

- [Example package: Adroit AdroitHandDoor-v1](../example/adroit.md) (`example:adroit`) serves this
- [Example package: a ProcTHOR kitchen, native house JSON and MuJoCo equivalent, with the task 'apple in the fridge'](../example/ai2-thor.md) (`example:ai2-thor`) serves this
- [Example package: ALFRED pick_heat_then_place_in_recep with an object-state layer](../example/alfred.md) (`example:alfred`) serves this
- [Example package: ALOHA sim (ACT) AlohaTransferCube-v0](../example/aloha-sim-act.md) (`example:aloha-sim-act`) serves this
- [Example package: BEHAVIOR-1K bag_groceries](../example/behavior-1k.md) (`example:behavior-1k`) serves this
- [Example package: Brax inverted_pendulum](../example/brax.md) (`example:brax`) serves this
- [Example package: CALVIN open_drawer (environment D)](../example/calvin.md) (`example:calvin`) serves this
- [Example package: D4RL maze2d-umaze-v1 (offline data and its normalized score)](../example/d4rl.md) (`example:d4rl`) serves this
- [Example package: DeepMind Control Suite cartpole swingup](../example/dm-control-suite.md) (`example:dm-control-suite`) serves this
- [Example package: Franka Kitchen, microwave sub-task](../example/franka-kitchen.md) (`example:franka-kitchen`) serves this
- [Example package: Gymnasium MuJoCo Hopper-v5](../example/gymnasium-mujoco.md) (`example:gymnasium-mujoco`) serves this
- [Example package: Gymnasium-Robotics PointMaze_UMaze-v3](../example/gymnasium-robotics.md) (`example:gymnasium-robotics`) serves this
- [Example package: a Habitat one-object rearrangement episode as a package and as native files](../example/habitat.md) (`example:habitat`) serves this
- [Example package: HumanoidBench h1-walk-v0](../example/humanoidbench.md) (`example:humanoidbench`) serves this
- [Example package: Isaac Lab cartpole, manager-based](../example/isaac-lab.md) (`example:isaac-lab`) serves this
- [Example package: IsaacGymEnvs Ant](../example/isaacgymenvs.md) (`example:isaacgymenvs`) serves this
- [Example package: LIBERO-Goal "open the middle drawer of the cabinet"](../example/libero.md) (`example:libero`) serves this
- [Example package: LocoMuJoCo UnitreeH1 walking imitation](../example/loco-mujoco.md) (`example:loco-mujoco`) serves this
- [Example package: ManiSkill PickCube-v1](../example/maniskill.md) (`example:maniskill`) serves this
- [Example package: Meta-World reach-v3](../example/metaworld.md) (`example:metaworld`) serves this
- [Example package: MuJoCo Playground Go1JoystickFlatTerrain](../example/mujoco-playground.md) (`example:mujoco-playground`) serves this
- [Example package: RoboCasa PickPlaceCounterToCabinet](../example/robocasa.md) (`example:robocasa`) serves this
- [Example package: robomimic Square (robosuite NutAssemblySquare)](../example/robomimic.md) (`example:robomimic`) serves this
- [Example package: robosuite Lift](../example/robosuite.md) (`example:robosuite`) serves this
- [Example package: RoboTwin 2.0 handover_block](../example/robotwin.md) (`example:robotwin`) serves this
- [Example package: RoboVerse stack_cube (MetaSim task; also the native bundle form)](../example/roboverse.md) (`example:roboverse`) serves this
- [Example package: SimplerEnv PutCarrotOnPlateInScene-v0 (WidowX, Bridge setup)](../example/simplerenv.md) (`example:simplerenv`) serves this
- [Gymnasium registration exporter](../exporter/gymnasium-registration.md) (`exporter:gymnasium-registration`) serves this
- [ManiSkill task class exporter](../exporter/maniskill.md) (`exporter:maniskill`) serves this
- [PDDL exporter](../exporter/pddl.md) (`exporter:pddl`) serves this
