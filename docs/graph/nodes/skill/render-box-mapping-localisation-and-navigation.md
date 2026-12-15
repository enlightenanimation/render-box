# render-box-mapping-localisation-and-navigation

Render Box skill · `skill:render-box-mapping-localisation-and-navigation`

Make a mobile robot find its way in simulation: a world with a true floor plan, range and odometry readings, a map, a pose estimate, a path and a drive that reaches the goal, each scored against ground truth. Use it for "test my SLAM on a warehouse loop", "navigate this floor". Not for arm motion planning or for driving on roads.

- Source: skills/render-box-mapping-localisation-and-navigation/SKILL.md
- Also called: Mapping, localisation and navigation, SLAM, localisation, localization, navigate, navigate to a goal, navigating, navigating to a goal, navigation, occupancy map, robot navigation

## Links

- uses [measure.trajectory](../op/measure.trajectory.md) (`op:measure.trajectory`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:43 names measure.trajectory
- uses [nav.map](../op/nav.map.md) (`op:nav.map`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:29 names nav.map
- uses [physics.control](../op/physics.control.md) (`op:physics.control`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:28 names physics.control
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:34 names physics.measure
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:27 names physics.run
- uses [plan.motion](../op/plan.motion.md) (`op:plan.motion`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:70 names plan.motion
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:28 names sandbox.run
- uses [vehicle.run](../op/vehicle.run.md) (`op:vehicle.run`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:29 names vehicle.run
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:27 names boxes
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:70 names mujoco
- uses [open3d](../tool/open3d.md) (`tool:open3d`): skills/render-box-mapping-localisation-and-navigation/SKILL.md:70 names open3d

## In each style

- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`): fit rare. Route: physics.run (the robot or vehicle moving through the scene) > sensor.simulate (range scans from the engine's own ray casts) > nav.map (occupancy mapping, particle-filter localisation) > plan.motion on the map. Gap: none. Doors as obstacles that change the map; replan when one is closed.
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`): fit core. Route: vehicle.run (system wheeled; the base drive, rows.npz trace) > nav.map (scan along the trace; occupancy with scan matching; localise) > plan.motion (grid on the occupancy map for the base; ik with hold constraints for the carried object). Gap: none. Base mapped and localised by nav.map; the arm is carried with plan.motion ik. Scored against the true plan.
- [Boat and underwater vehicle](../system/boat-and-underwater-vehicle.md) (`system:boat-and-underwater-vehicle`): fit rare. Route: physics.run (the robot or vehicle moving through the scene) > sensor.simulate (range scans from the engine's own ray casts) > nav.map (occupancy mapping, particle-filter localisation) > plan.motion on the map. Gap: none. Planar waypoint following under a current.
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`): fit no. Route: none. Gap: a material, not a robot that finds its way. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Crowds, traffic and agents](../system/crowds-traffic-and-agents.md) (`system:crowds-traffic-and-agents`): fit works. Route: crowd.run (pedestrian tracks in the room) > sandbox.run (kinematic robot among the recorded tracks: plan, replan, score) > sandbox.run (evaluate.py) > rl.train or demo.generate on a render.sim_env.v1 crowd (one agent driven; the crowd steers around it and is pushed clear). Gap: none. Report both the collision-free share and the time cost of politeness.
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`): fit works. Route: physics.run (the robot or vehicle moving through the scene) > sensor.simulate (range scans from the engine's own ray casts) > nav.map (occupancy mapping, particle-filter localisation) > plan.motion on the map. Gap: none. Calibrate odometry on a square before blaming the map.
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`): fit no. Route: none. Gap: a hand does not travel: finger paths are Motion planning and inverse kinematics. Nearest system that can: Bimanual and mobile manipulator.. Not a use of this task type.
- [Drone and aerial vehicle](../system/drone-and-aerial-vehicle.md) (`system:drone-and-aerial-vehicle`): fit works. Route: procgen.room or physics.compose (walls) > sensor.simulate (range scans along the flight) > nav.map (occupancy mapping, particle-filter localisation) > plan.motion (path on the map) > vehicle.run (drone flies it) > sandbox.run (pose error, map overlap, goal reached). Gap: none. Start planar at a fixed altitude; go 3D after the planar route passes. Benchmark page: docs/benchmarks/aerial-gym.md.
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`): fit core. Route: physics.run (the robot or vehicle moving through the scene) > sensor.simulate (range scans from the engine's own ray casts) > nav.map (occupancy mapping, particle-filter localisation) > plan.motion on the map. Gap: none. A warehouse loop is the classic test: long corridors that look alike.
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`): fit no. Route: none. Gap: a fixed base does not travel: finding a path for an arm is Motion planning and inverse kinematics. Nearest system that can: Bimanual and mobile manipulator.. Not a use of this task type.
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`): fit no. Route: none. Gap: breaking bodies do not find their way. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Granular material and powders](../system/granular-material-and-powders.md) (`system:granular-material-and-powders`): fit no. Route: none. Gap: a material, not a robot that finds its way; a rover on loose ground belongs to Wheeled and tracked robot. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Heat transfer and thermal management](../system/heat-transfer-and-thermal-management.md) (`system:heat-transfer-and-thermal-management`): fit no. Route: none. Gap: a temperature field has nothing to map or localise. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`): fit no. Route: none. Gap: people finding their way are agents. Nearest system that can: Crowds, traffic and agents.. Not a use of this task type.
- [Humanoid](../system/humanoid.md) (`system:humanoid`): fit works. Route: plan.motion (gait: footholds on the terrain heightmap, ZMP preview centre-of-mass path, leg IK to out/policy.json pd_targets) > physics.run (track the pd_targets policy; body poses as the trace) > nav.map (scan along the body poses; occupancy with scan matching; localise). Gap: none. The walk comes from plan.motion gait and is tracked in physics; nav.map maps and localises from the body path.
- [Liquids](../system/liquids.md) (`system:liquids`): fit no. Route: none. Gap: a medium, not a robot that finds its way; a vessel in it is Boat and underwater vehicle. Nearest system that can: Boat and underwater vehicle.. Not a use of this task type.
- [Molecules and particles](../system/molecules-and-particles.md) (`system:molecules-and-particles`): fit no. Route: none. Gap: molecules do not find their way; this task is for a mobile robot. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Orbits and many-body gravity](../system/orbits-and-many-body-gravity.md) (`system:orbits-and-many-body-gravity`): fit no. Route: none. Gap: transfer design for a spacecraft is in Motion planning and inverse kinematics for this system; way-finding needs a floor plan. Nearest system that can: Drone and aerial vehicle.. Not a use of this task type.
- [Quadruped and legged robot](../system/quadruped-and-legged-robot.md) (`system:quadruped-and-legged-robot`): fit works. Route: plan.motion (gait robot quadruped: footholds on the terrain heightmap, ZMP preview centre-of-mass path, leg IK to out/policy.json pd_targets) > physics.run (track the pd_targets policy) > nav.map (scan; occupancy with scan matching; localise). Gap: none. Rough terrain is the heightmap in the gait spec; footholds respect slope and step limits; nav.map maps and localises.
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`): fit no. Route: none. Gap: loose bodies do not find their way. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Road vehicle and driving](../system/road-vehicle-and-driving.md) (`system:road-vehicle-and-driving`): fit works. Route: vehicle.run (system road; rows.npz trace) > nav.map (scan along the trace against the road plan; occupancy with scan matching; localise). Gap: none. 2D range mapping and Monte Carlo localisation scored against the true plan.
- [Smoke, gas and aerodynamics](../system/smoke-gas-and-aerodynamics.md) (`system:smoke-gas-and-aerodynamics`): fit no. Route: none. Gap: a medium, not a robot that finds its way; wind on a flight route belongs to Drone and aerial vehicle. Nearest system that can: Drone and aerial vehicle.. Not a use of this task type.
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`): fit no. Route: none. Gap: a material, not a robot that finds its way; a soft crawler would be steered, not mapped. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`): fit no. Route: none. Gap: a loaded structure does not travel. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Waves, optics and fields](../system/waves-optics-and-fields.md) (`system:waves-optics-and-fields`): fit no. Route: none. Gap: a field has nothing to localise; range sensing here is an ideal ray cast in the script. Nearest system that can: Wheeled and tracked robot.. Not a use of this task type.
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`): fit core. Route: MJCF walls as boxes from a floor plan with a two- or four-wheel base on velocity actuators > physics.run (settle) > physics.control (drive a control interval at a time) or sandbox.run (kinematic model) > sensor.simulate (lidar_site scans with seeded range noise over the physics.run trace) > sandbox.run (odometry; plan, localise, map) > sandbox.run (evaluate.py against ground truth) > physics.measure (wall contacts) > repeat over seeds; or nav.map (scan > occupancy > localise) > plan.motion (grid A* on the map) > vehicle.run (wheeled or tracked, environment.terrain for loose or rough ground: Bekker sinkage and Janosi-Hanamoto slip). Gap: none. The home column of this task: plan on the true map first, then localise, then map. Benchmark page: docs/benchmarks/arena-rosnav.md.

## Linked from

- [AI2-THOR (iTHOR, RoboTHOR, ManipulaTHOR, ArchitecTHOR)](../benchmark/ai2-thor.md) (`benchmark:ai2-thor`) serves this
- [AI2-THOR Rearrangement Challenge (RoomR)](../benchmark/ai2thor-rearrangement.md) (`benchmark:ai2thor-rearrangement`) serves this
- [ALFRED](../benchmark/alfred.md) (`benchmark:alfred`) serves this
- [ALFWorld](../benchmark/alfworld.md) (`benchmark:alfworld`) serves this
- [BARN Challenge / Arena-Rosnav](../benchmark/arena-rosnav.md) (`benchmark:arena-rosnav`) serves this
- [ARNOLD](../benchmark/arnold.md) (`benchmark:arnold`) serves this
- [BEHAVIOR-1K (OmniGibson, BEHAVIOR Challenge 2025)](../benchmark/behavior-1k.md) (`benchmark:behavior-1k`) serves this
- [C-WAH / TDW-MAT (CoELA cooperative agents)](../benchmark/coela.md) (`benchmark:coela`) serves this
- [Embodied Agent Interface (EAI)](../benchmark/embodied-agent-interface.md) (`benchmark:embodied-agent-interface`) serves this
- [EmbodiedBench](../benchmark/embodiedbench.md) (`benchmark:embodiedbench`) serves this
- [GOAT-Bench](../benchmark/goat-bench.md) (`benchmark:goat-bench`) serves this
- [Habitat 2.0/3.0 (Home Assistant Benchmark, rearrangement, social navigation)](../benchmark/habitat.md) (`benchmark:habitat`) serves this
- [Habitat Challenge ObjectNav / HM3D-OVON](../benchmark/habitat-objectnav.md) (`benchmark:habitat-objectnav`) serves this
- [Habitat ObjectNav / HM3D-OVON](../benchmark/hm3d-ovon.md) (`benchmark:hm3d-ovon`) serves this
- [HomeRobot OVMM (Open-Vocabulary Mobile Manipulation challenge)](../benchmark/homerobot-ovmm.md) (`benchmark:homerobot-ovmm`) serves this
- [iGibson 1.0/2.0 (BEHAVIOR-100)](../benchmark/igibson.md) (`benchmark:igibson`) serves this
- [InternNav (VLN-PE and related navigation benchmarks)](../benchmark/internnav.md) (`benchmark:internnav`) serves this
- [InternUtopia / GRUtopia (GRScenes, GRBench)](../benchmark/internutopia.md) (`benchmark:internutopia`) serves this
- [ManiSkill-HAB](../benchmark/maniskill-hab.md) (`benchmark:maniskill-hab`) serves this
- [MolmoSpaces (MS-Bench, MolmoBot benchmarks)](../benchmark/molmospaces.md) (`benchmark:molmospaces`) serves this
- [OpenEQA](../benchmark/openeqa.md) (`benchmark:openeqa`) serves this
- [PARTNR](../benchmark/partnr.md) (`benchmark:partnr`) serves this
- [ProcTHOR (ProcTHOR-10K)](../benchmark/procthor.md) (`benchmark:procthor`) serves this
- [Room-to-Room (R2R) and Matterport3D Simulator](../benchmark/r2r.md) (`benchmark:r2r`) serves this
- [REVERIE](../benchmark/reverie.md) (`benchmark:reverie`) serves this
- [RxR (Room-Across-Room)](../benchmark/rxr.md) (`benchmark:rxr`) serves this
- [SPOC / CHORES](../benchmark/spoc-chores.md) (`benchmark:spoc-chores`) serves this
- [ThreeDWorld (TDW; Transport Challenge, TDW-MAT)](../benchmark/tdw.md) (`benchmark:tdw`) serves this
- [TEACh](../benchmark/teach.md) (`benchmark:teach`) serves this
- [VirtualHome (and Watch-And-Help, C-WAH)](../benchmark/virtualhome.md) (`benchmark:virtualhome`) serves this
- [VLN-CE (R2R-CE, RxR-CE)](../benchmark/vln-ce.md) (`benchmark:vln-ce`) serves this
