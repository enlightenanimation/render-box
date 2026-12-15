# render-box-motion-planning-and-inverse-kinematics

Render Box skill · `skill:render-box-motion-planning-and-inverse-kinematics`

Find a pose or a path that respects geometry: joint angles that put a hand, foot or tool at a target, a collision-free motion, a timed trajectory inside speed and acceleration limits, a route around obstacles, a human motion fitted onto a robot. Use it for "joint angles to reach this point", "a path from the shelf to the bin without hitting the table". Not for the feedback law that follows the path, grasp choice or a learned planner.

- Source: skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md
- Also called: IK solver, Motion planning and inverse kinematics, collision-free path, inverse kinematics, motion planning

## Links

- uses [crowd.flow](../op/crowd.flow.md) (`op:crowd.flow`): skills/render-box-motion-planning-and-inverse-kinematics/planners.md:32 names crowd.flow
- uses [crowd.run](../op/crowd.run.md) (`op:crowd.run`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:14 names crowd.run
- uses [measure.trajectory](../op/measure.trajectory.md) (`op:measure.trajectory`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:56 names measure.trajectory
- uses [mesh.collision](../op/mesh.collision.md) (`op:mesh.collision`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:40 names mesh.collision
- uses [motion.retarget](../op/motion.retarget.md) (`op:motion.retarget`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:76 names motion.retarget
- uses [nav.map](../op/nav.map.md) (`op:nav.map`): skills/render-box-motion-planning-and-inverse-kinematics/planners.md:32 names nav.map
- uses [physics.control](../op/physics.control.md) (`op:physics.control`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:42 names physics.control
- uses [physics.measure](../op/physics.measure.md) (`op:physics.measure`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:57 names physics.measure
- uses [physics.run](../op/physics.run.md) (`op:physics.run`): skills/render-box-motion-planning-and-inverse-kinematics/planners.md:18 names physics.run
- uses [plan.motion](../op/plan.motion.md) (`op:plan.motion`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:141 names plan.motion
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:43 names sandbox.run
- uses [vehicle.run](../op/vehicle.run.md) (`op:vehicle.run`): skills/render-box-motion-planning-and-inverse-kinematics/planners.md:13 names vehicle.run
- uses [coal](../tool/coal.md) (`tool:coal`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:46 names coal
- uses [daqp](../tool/daqp.md) (`tool:daqp`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:130 names daqp
- uses [mink](../tool/mink.md) (`tool:mink`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:43 names mink
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:48 names mujoco
- uses [numpy](../tool/numpy.md) (`tool:numpy`): skills/render-box-motion-planning-and-inverse-kinematics/planners.md:3 names numpy
- uses [pd](../tool/pd.md) (`tool:pd`): skills/render-box-motion-planning-and-inverse-kinematics/lessons.md:51 names pd
- uses [pin](../tool/pin.md) (`tool:pin`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:45 names pin
- uses [qpsolvers](../tool/qpsolvers.md) (`tool:qpsolvers`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:130 names qpsolvers
- uses [scipy](../tool/scipy.md) (`tool:scipy`): skills/render-box-motion-planning-and-inverse-kinematics/SKILL.md:130 names scipy

## In each style

- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`): fit works. Route: plan.motion (ik then rrt_connect with constraints on_circle for a hinge or on_line for a drawer, projected each node and edge) > physics.run (follow the path; joint angle of the object). Gap: none. Motion along an object's joint is a constrained plan; constraint_error_max is checked.
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`): fit core. Route: plan.motion (ik and rrt_connect with a hold constraint between the two hand sites: the closed chain stays closed) > physics.run (both hands holding the object). Gap: none. Closed-chain planning with the hold kept within constraint_tol.
- [Boat and underwater vehicle](../system/boat-and-underwater-vehicle.md) (`system:boat-and-underwater-vehicle`): fit works. Route: plan.motion (grid with flow: a current-aware route) > vehicle.run (system boat, los guidance along it). Gap: none. Survey patterns and docking approaches.
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`): fit rare. Route: cloth.sim (scripted grip paths as scene anchors; vary over candidate paths) > world_compare (rank by sag_m, strain, penetration). Gap: not a practice: planning over cloth states is research-grade; scripted grip paths are judged. Folding plans are learned or scripted, not planned geometrically.
- [Crowds, traffic and agents](../system/crowds-traffic-and-agents.md) (`system:crowds-traffic-and-agents`): fit works. Route: plan.motion (grid: a global route each agent) > crowd.run (the route as goals). Gap: none. Route choice for agents.
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`): fit works. Route: plan.motion (ik with coincide or hold constraints closing the linkage loop; rrt_connect on the constraint manifold) > physics.run (equality-closed model). Gap: none. Loop-closure IK as constraints on the chain.
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`): fit works. Route: ik.coupled (fingertip targets, coupled joints exact, joint ranges) > plan.motion (arm reach around obstacles) > physics.control session > physics.measure contacts. Gap: none. Fingertip IK and human-hand retargeting.
- [Drone and aerial vehicle](../system/drone-and-aerial-vehicle.md) (`system:drone-and-aerial-vehicle`): fit core. Route: plan.motion (min_snap with thrust_max_total and tilt_max_deg) > vehicle.run (system drone, trajectory). Gap: none. Differential flatness makes a smooth path flyable; check thrust.
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`): fit core. Route: plan.motion (grid, several robots: space-time A*; rrt_connect for the arm). Gap: none. Plan to a moving target by planning to where the carton will be.
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`): fit core. Route: plan.motion (rrt_connect with goal_site and retime: clearance at resolution). Gap: none. The reference case for this row.
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`): fit no. Route: none. Gap: this system has no joints, workspace or path to plan; its behaviour is a simulation study, not a motion plan..
- [Granular material and powders](../system/granular-material-and-powders.md) (`system:granular-material-and-powders`): fit rare. Route: plan.motion (excavate: bucket passes over the pile heightmap to the target level, slump to the angle of repose; tip path and final ground) > particles.cpu (replay the bucket path through the grains; measured fill against the planned volume). Gap: none. Names from other rounds: particles.cpu.
- [Heat transfer and thermal management](../system/heat-transfer-and-thermal-management.md) (`system:heat-transfer-and-thermal-management`): fit no. Route: none. Gap: this system has no joints, workspace or path to plan; its behaviour is a simulation study, not a motion plan..
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`): fit works. Route: plan.motion (ik over frames of marker targets) > physics.run (replay). Gap: none. Inverse kinematics from motion capture.
- [Humanoid](../system/humanoid.md) (`system:humanoid`): fit core. Route: plan.motion (gait: footholds on the terrain heightmap, ZMP preview centre-of-mass path, leg IK to out/policy.json pd_targets); plan.motion (ik over frames with scale for retargeting) > physics.run (track the policy). Gap: none. Footsteps and contact sequence from gait; whole-body poses and retargeting from ik.
- [Liquids](../system/liquids.md) (`system:liquids`): fit no. Route: none. Gap: this system has no joints, workspace or path to plan; its behaviour is a simulation study, not a motion plan..
- [Molecules and particles](../system/molecules-and-particles.md) (`system:molecules-and-particles`): fit no. Route: none. Gap: a molecule has no joints or workspace to plan in: reaction paths and conformer searches are chemistry methods, run through chem.run in Single simulation study. Nearest system that can: Fixed-base arm and gripper.. Not a use of this task type.
- [Orbits and many-body gravity](../system/orbits-and-many-body-gravity.md) (`system:orbits-and-many-body-gravity`): fit works. Route: orbit.transfer (Lambert, tof_values scan, rendezvous) > orbit.run with the written burns > measures (min_separation to the target). Gap: none. Transfer planning;
- [Quadruped and legged robot](../system/quadruped-and-legged-robot.md) (`system:quadruped-and-legged-robot`): fit core. Route: plan.motion (gait robot quadruped, command or body path: footholds on the terrain heightmap, ZMP preview centre-of-mass path, leg IK to out/policy.json pd_targets) > physics.run (track the policy). Gap: none. Foothold and body-path planning over terrain.
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`): fit works. Route: plan.motion (rrt_connect with a free joint: an SE(3) body). Gap: none. Assembly and disassembly paths.
- [Road vehicle and driving](../system/road-vehicle-and-driving.md) (`system:road-vehicle-and-driving`): fit core. Route: plan.motion (method frenet: a lattice in the lane's frame over vehicle.run's road.lanes, around traffic cars and obstacles; path and speed out) > vehicle.run (system road, the same road.lanes and traffic, ego following the path with pure_pursuit or mpc) > read back. Gap: none. Parking and lane-change planning; all script today. Roads come as road.lanes polylines; an OpenDRIVE file is converted to them in sandbox.run first.
- [Smoke, gas and aerodynamics](../system/smoke-gas-and-aerodynamics.md) (`system:smoke-gas-and-aerodynamics`): fit no. Route: none. Gap: this system has no joints, workspace or path to plan; its behaviour is a simulation study, not a motion plan..
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`): fit no. Route: none. Gap: a soft body has no rigid joints for inverse kinematics; steering a soft robot is Scripted controller and trajectory..
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`): fit no. Route: none. Gap: this system has no joints, workspace or path to plan; its behaviour is a simulation study, not a motion plan..
- [Waves, optics and fields](../system/waves-optics-and-fields.md) (`system:waves-optics-and-fields`): fit no. Route: none. Gap: this system has no joints, workspace or path to plan; its behaviour is a simulation study, not a motion plan..
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`): fit core. Route: plan.motion (grid) > vehicle.run (system wheeled, pure_pursuit along it). Gap: none. Planar navigation;
