# Benchmarks by family

Generated from `docs/benchmarks/catalogue.json` (298 benchmarks, read 13 Dec 2026, nothing run). A verdict with * is provisional. A name in bold has a page in `docs/benchmarks/`.

## Manipulation (64)

today 9, with small additions 49, needs an engine 4, blocked 2.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **ManiSkill 3** (`maniskill`) | SAPIEN (PhysX 5, GPU) | with small additions | MJCF to URDF and USD writer with convex pieces, for SAPIEN, PyBullet and Isaac loaders |
| **RoboTwin 2.0** (`robotwin`) | SAPIEN (+ cuRobo planner) | with small additions | Scripted expert for demonstrations: waypoint and grasp skills with collision-free planning under an open licence |
| **robosuite** (`robosuite`) | MuJoCo | with small additions | End-effector action layer on physics.control: operational-space and IK controllers matching suite gains |
| **LIBERO** (`libero`) | MuJoCo (robosuite 1.4) | with small additions | Harness image holding robosuite, LIBERO, Meta-World, Gymnasium-Robotics, dm_control to import-test emitted files and write start states; Exporter: rob |
| **ALOHA sim (ACT) / gym-aloha** (`aloha-sim-act`) | MuJoCo (dm_control) | today | nothing |
| **Franka Kitchen** (`franka-kitchen`) | MuJoCo | today | nothing |
| **Meta-World** (`metaworld`) | MuJoCo | today | nothing |
| **RoboCasa / RoboCasa365** (`robocasa`) | MuJoCo (robosuite) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **RoboVerse (MetaSim)** (`roboverse`) | multi-engine: Isaac Lab, MuJoCo, SAPIEN, Genesis, PyBullet,  | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **RLBench** (`rlbench`) | CoppeliaSim via PyRep | blocked | Rebuild 107 CoppeliaSim tasks as MJCF from task code; .ttm is binary and licence-gated |
| **robomimic** (`robomimic`) | MuJoCo (robosuite) | with small additions | Trace to dataset writers: robomimic HDF5, LeRobot, RLDS, Minari from rows.npz and actions |
| **SimplerEnv (SIMPLER)** (`simplerenv`) | SAPIEN (ManiSkill2 fork; ManiSkill3 GPU port exists) | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **CALVIN** (`calvin`) | PyBullet | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **Adroit (hand manipulation suite)** (`adroit`) | MuJoCo | today | nothing |
| **AutoMate** (`automate`) | Isaac Lab (licence-gated) | with small additions | No controller layer: operational-space, impedance or mocap end-effector control; No environment runtime: reset sampler, step loop and success predicat |
| **Genie Sim (AgiBot)** (`genie-sim`) | Isaac Sim (licence-gated) | needs an engine | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **D4RL manipulation sets (kitchen, adroit)** (`d4rl-manip`) | MuJoCo | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **Bi-DexHands** (`bi-dexhands`) | Isaac Gym | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **MimicGen** (`mimicgen`) | MuJoCo (robosuite) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **RoboHive** (`robohive`) | MuJoCo | today | nothing |
| **Ravens / CLIPort tasks** (`ravens`) | PyBullet | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **OGBench manipulation (cube, scene, puzzle)** (`ogbench-manip`) | MuJoCo | today | nothing |
| **LIBERO-Plus** (`libero-plus`) | MuJoCo (LIBERO) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **PerAct 18-task RLBench protocol** (`peract-rlbench18`) | CoppeliaSim (RLBench) | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **DexGraspNet / grasp benchmarks** (`dexgraspnet`) | Isaac Gym validation (licence-gated) | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **VLABench** (`vlabench`) | MuJoCo (dm_control composer) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| LIBERO-PRO | MuJoCo (LIBERO) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| **Language-Table** (`language-table`) | PyBullet | today | nothing |
| **VIMA-Bench** (`vima-bench`) | PyBullet (Ravens) | with small additions | Suction pick-and-place primitive on MuJoCo |
| Aloha Sim (Google DeepMind) | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| **DexMimicGen** (`dexmimicgen`) | MuJoCo (robosuite) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **FurnitureBench / FurnitureSim** (`furniturebench`) | real robot + Isaac Gym (FurnitureSim) | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **BiGym** (`bigym`) | MuJoCo | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| VLA-Arena | MuJoCo (LIBERO/robosuite fork) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| **Push-T** (`pusht`) | pymunk 2-D | today | nothing |
| RoboCasa GR1 Tabletop Tasks | MuJoCo (robosuite/RoboCasa) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| **THE COLOSSEUM** (`colosseum`) | CoppeliaSim via PyRep (RLBench) | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **Factory / IndustReal** (`industreal`) | Isaac Gym / Isaac Lab (licence-gated), SDF contact | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **Gymnasium-Robotics Fetch and Shadow Hand** (`gymnasium-robotics-fetch-hand`) | MuJoCo | today | nothing |
| dm_control manipulation | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| panda-gym | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| IKEA Furniture Assembly Environment | MuJoCo + Unity renderer | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| Assistive Gym | PyBullet | needs an engine* | deformable or fluid solver coupled to the robot in one world |
| CausalWorld | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| GenManip | Isaac Sim (licence-gated) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RoboFactory | SAPIEN (ManiSkill3) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| DexArt | SAPIEN 2 | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| MIKASA-Robo | SAPIEN (ManiSkill3) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RGB-Stacking | MuJoCo (dm_control) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| PerAct2 / RLBench2 bimanual | CoppeliaSim (RLBench fork) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| Continual World | MuJoCo (Meta-World) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| HandoverSim | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| VLMbench | CoppeliaSim (RLBench fork) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| FMB Functional Manipulation Benchmark | real (no official sim) | blocked* | real-robot evaluation: only a simulated twin can be made (real2sim.* + MuJoCo) |
| BulletArm | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RoboDesk | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| RoboCerebra | MuJoCo (LIBERO) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| gym-xarm | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| OCRTOC | Gazebo + SAPIEN (2020), PyBullet/MuJoCo later | needs an engine* | large outdoor or underwater world with its sensors |
| Open6DOR | Isaac Gym / LIBERO variants | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RoboEval | MuJoCo (BiGym lineage) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| TriFinger / Real Robot Challenge sim | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| ClevrSkills | SAPIEN (ManiSkill2) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| GemBench | CoppeliaSim (RLBench) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |

## Agentic and generative (63)

today 7, with small additions 48, needs an engine 4, blocked 4.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **Infinigen (Indoors and Articulated)** (`infinigen`) | Blender procedural generation; exports to MuJoCo, Isaac Sim, | with small additions | cad.build / Blender / measure.mesh_match + ALE task export |
| **Eureka** (`eureka`) | Isaac Gym | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp |
| **RoboTwin 2.0 task and code generator** (`robotwin-generator`) | SAPIEN | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **RoboGen** (`robogen`) | PyBullet in the released code (the paper names Genesis) | with small additions | Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; Open object library to retrieve from, wit |
| **CaP-X (CaP-Gym, CaP-Bench)** (`cap-x`) | robosuite (MuJoCo), LIBERO-PRO (MuJoCo), BEHAVIOR (Isaac Sim | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **Holodeck** (`holodeck-generator`) | AI2-THOR (Unity) | with small additions | Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement; MolmoSpaces exporter: house MJCF with ass |
| **Embodied First Exam (EFE)** (`embodied-first-exam`) | MuJoCo for the original suites; others per wrapped suite | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **GenSim** (`gensim`) | PyBullet (Ravens / CLIPort) | with small additions | Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world; Reset distribution as data: placeme |
| **Articulate-Anything** (`articulate-anything`) | SAPIEN for checking; URDF out | with small additions | Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; MJCF to URDF and USD writer with convex p |
| **GenSim2** (`gensim2`) | SAPIEN | with small additions | Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; PartNet-Mobility is research-only: an ope |
| **Agents' Last Exam (ALE)** (`ale`) | any the task image carries; MuJoCo for Render Box exports | today | nothing |
| **Code as Policies (RoboCodeGen)** (`code-as-policies`) | PyBullet tabletop in the released notebooks | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **Gym-Anything for Robotics (RoboWorld)** (`gym-anything-robotics`) | Newton physics; Isaac Sim renders cameras | needs an engine | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **PartNet-Mobility** (`partnet-mobility`) | any URDF loader | blocked | PartNet-Mobility is research-only: an open articulated set with the same folder manifest is needed; Articulated-object maker: parts to joints, limits  |
| **RLE-Bench** (`rle-bench`) | MuJoCo C and MuJoCo Warp; others per task | with small additions | Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier); Per-row model randomization and timed p |
| **RoboARCade** (`roboarcade`) | MuJoCo | with small additions | Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world; Reset distribution as data: placeme |
| **RobotWorld** (`robotworld`) | 20 simulator integrations, MuJoCo among them | with small additions | Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier); Environment object: generated Gymnasium |
| **DrEureka** (`dreureka`) | Isaac Gym | with small additions | GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Per-row model randomization and timed pu |
| **VoxPoser** (`voxposer`) | CoppeliaSim (RLBench) | with small additions | Manipulation primitive layer as operations: pick, place, grasp proposal, inverse kinematics, collision-free planning |
| **Fusion 360 Gallery (reconstruction, assembly)** (`fusion360-gallery`) | Fusion 360 Gym (needs Autodesk Fusion, licence-gated) | today | the gym needs Fusion 360 and the data is non-commercial; the answer package rebuilds a target made anew on the open kernel (cad.build) |
| **Text2CAD / DeepCAD family** (`text2cad`) | CAD kernel (OCC) for eval; no physics | today | nothing |
| **PHYRE** (`phyre`) | Box2D | with small additions | No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class |
| **CADBench (BlenderLLM)** (`cadbench`) | Blender (bpy scripts) | today | The verifier is a vision-language judge over renders, which no operation provides; the answer package scores object count and collision |
| **CAD-Recode / cadrille** (`cad-recode`) | CadQuery (OCC) | today | nothing |
| **RoCoBench** (`rocobench`) | MuJoCo | with small additions | No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class; No multi-agent interface: several policies acting in one  |
| **PhyScene** (`physcene`) | diffusion model; scenes loaded in Isaac or AI2-THOR-style vi | with small additions | Constraint layout solver: the model writes relations (near, facing, on, against wall), a solver writes poses; Procedural house builder to MJCF: floor  |
| **Text2Reward** (`text2reward`) | SAPIEN (ManiSkill2), MuJoCo (Meta-World, Gym locomotion) | with small additions | GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Environment object: generated Gymnasium  |
| **URDFormer** (`urdformer`) | PyBullet for viewing; URDF out | with small additions | Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; MJCF to URDF and USD writer with convex p |
| **Infinite Mobility** (`infinite-mobility`) | Blender procedural generation; URDF out | with small additions | Infinigen is not in the Blender image: procedural rooms and 18 articulated categories; MJCF to URDF and USD writer with convex pieces, for SAPIEN, PyB |
| **Language to Rewards** (`language-to-rewards`) | MuJoCo with MuJoCo MPC | with small additions | Model-predictive controller as an operation, with cost terms a model can set |
| **Eurekaverse** (`eurekaverse`) | Isaac Gym | with small additions | GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Terrain generator to MJCF: height fields |
| **Real2Code** (`real2code`) | MuJoCo (MJCF out) | with small additions | Articulated-object maker: parts to joints, limits and MJCF or URDF, with a joint sweep and axis-error check; PartNet-Mobility is research-only: an ope |
| **BuildArena** (`buildarena`) | Besiege (a commercial Unity game) | with small additions | Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world |
| **OMNI-EPIC** (`omni-epic`) | PyBullet | with small additions | Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world; GPU for a training script: MJX, War |
| **Gen2Sim** (`gen2sim`) | Isaac Gym | with small additions | GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Articulated-object maker: parts to joint |
| **BlenderGym** (`blendergym`) | Blender | today | Infinigen is not in the Blender image: procedural rooms and 18 articulated categories |
| **SceneEval** (`sceneeval`) | Blender for rendering and geometry checks | with small additions | Scene exporters for layout scorers: ProcTHOR house JSON and SceneEval scene JSON; Constraint layout solver: the model writes relations (near, facing,  |
| **CADAgentBench** (`cadagentbench`) | CAD kernel with an in-loop structural solver | with small additions | Structural solver beside CAD for load, stress and deflection checks |
| **CodeActionBench** (`codeactionbench`) | SAPIEN (RoboTwin backend) | with small additions | Manipulation primitive layer as operations: pick, place, grasp proposal, inverse kinematics, collision-free planning |
| **ControlHarbor** (`controlharbor`) | MuJoCo for hopper, walker, humanoid; other plants in code | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); Harbor task export with a simulator  |
| **Embodied Playground** (`embodied-playground`) | ManiSkill (SAPIEN) and Isaac Lab | with small additions | Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world |
| **Frontier-Eng** (`frontier-eng`) | task-specific simulators and verifiers | with small additions | Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier) |
| **Real2SimLab** (`real2simlab`) | per benchmark: Blender, ManiSkill, Matplotlib, PyBullet runt | with small additions | Harbor task export with a simulator service and robot tools over MCP (compose sidecar, live-episode verifier) |
| **RoboUniverse-10K** (`robouniverse-10k`) | not read | with small additions | Batch driver and quality gate for the real-to-sim chain over many videos; Environment object: generated Gymnasium reset, step, reward and termination  |
| **Robot Daily Exam** (`robot-daily-exam`) | not read | with small additions | Multi-episode task form with state carried across episodes (days) and a user simulator; Procedural house builder to MJCF: floor plan, walls, doors, re |
| **Text2Sim** (`text2sim`) | Genesis | needs an engine | Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold) |
| **VABAR** (`vabar`) | Newton through RoboSimStudio; Isaac Lab Arena variant in rep | needs an engine | Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; Environment object: generated G |
| StableText2Brick (BrickGPT) | own stability analysis (Gurobi optional) | today* | cad.build / Blender / measure.mesh_match + ALE task export |
| ERQA | none (question answering) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RobotAgentBench | not read | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| x-as-policies | not read | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| Text2Robot | Isaac Gym | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| Physion / Physion++ | ThreeDWorld (Unity, PhysX/Flex) | needs an engine* | deformable or fluid solver coupled to the robot in one world |
| CADPrompt (CADCodeVerify) | CadQuery | today | cad.build makes solids from build123d code; no sketch-and-extrude sequence or CadQuery dialect check |
| BesiegeField (compositional machine design) | Besiege (commercial Unity game) | blocked* | commercial software in the loop; an equivalent needs an open solver |
| EngDesign | task-specific evaluators (control, structures, robotics and  | with small additions | Some verifiers need MATLAB or SPICE, which the image lacks |
| FEABench | COMSOL Multiphysics (commercial, licence-gated) | blocked* | commercial software in the loop; an equivalent needs an open solver |
| RoboBuilder | not read | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| LLM_LIBERO | MuJoCo (LIBERO) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| LLMPhy / TraySim | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| PhySimCode | SciPy and PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| SceneBloom | not read | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| SimBench (ChronoBench) | Project Chrono | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |

## Locomotion and control (53)

today 4, with small additions 44, needs an engine 3, blocked 2.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **Gymnasium MuJoCo (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, ...)** (`gymnasium-mujoco`) | MuJoCo | today | nothing |
| **Isaac Lab task set** (`isaac-lab`) | Isaac Sim PhysX; Newton and others on the 2026 main branch | with small additions | Isaac Lab exporter: env cfg classes and robot USD from MJCF, for native Isaac loading; Closed-loop rollouts at scale: policy, reward and termination i |
| **DeepMind Control Suite** (`dm-control-suite`) | MuJoCo | with small additions | dm_control output (Task over MJCF, dm_env TimeStep) in a second interpreter; the image refuses dm-control beside MuJoCo; Closed-loop rollouts at scale |
| **Brax environments** (`brax`) | Brax pipelines (generalized, positional, spring) and MJX, in | with small additions | Functional JAX environment output (pure reset and step on MJX) for Brax and Playground trainers; GPU for a training script: MJX, Warp and torch are re |
| **legged_gym** (`legged-gym`) | Isaac Gym Preview (binary, NVIDIA licence) | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp |
| **IsaacGymEnvs** (`isaacgymenvs`) | Isaac Gym Preview (binary, NVIDIA licence, discontinued) | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp |
| **MuJoCo Playground** (`mujoco-playground`) | MuJoCo MJX and MuJoCo Warp | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp |
| **Gymnasium-Robotics (Fetch, Shadow Hand, Adroit, Franka Kitchen, Ant and Point Maze, MaMuJoCo)** (`gymnasium-robotics`) | MuJoCo | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **D4RL locomotion and Minari** (`d4rl`) | MuJoCo | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **LocoMuJoCo** (`loco-mujoco`) | MuJoCo, MJX and MuJoCo Warp | with small additions | Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial; Closed-loop rollouts at scale: policy, reward a |
| **MyoSuite and MyoChallenge** (`myosuite`) | MuJoCo (muscle actuators); mjlab and MJX backends | with small additions | Musculoskeletal model source and muscle-condition wrappers (fatigue, weakness) for muscle-actuated tasks; Closed-loop rollouts at scale: policy, rewar |
| **HumanoidBench** (`humanoidbench`) | MuJoCo | today | Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie); Closed-loop roll |
| **Safety-Gymnasium** (`safety-gymnasium`) | MuJoCo (Isaac Gym for the safe_isaac_gym tasks) | with small additions | Cost signal and constraint budget beside reward in the environment package and verifier (safe RL); Environment object: generated Gymnasium reset, step |
| **Genesis locomotion and manipulation examples** (`genesis`) | Genesis | needs an engine | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **Gymnasium classic control and Box2D (CartPole, Pendulum, BipedalWalker, LunarLander, CarRacing)** (`gymnasium-classic-box2d`) | own equations; Box2D | today | nothing |
| **Newton** (`newton`) | Newton on Warp (MuJoCo Warp solver among others) | with small additions | GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Closed-loop rollouts at scale: policy, r |
| **dm_control locomotion (CMU humanoid, rodent, ant, soccer, mazes)** (`dm-control-locomotion`) | MuJoCo (Composer, PyMJCF) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **Unitree RL Gym and Unitree RL Lab** (`unitree-rl`) | Isaac Gym, with MuJoCo for sim-to-sim; RL Lab on Isaac Lab | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **mjlab** (`mjlab`) | MuJoCo Warp | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp |
| **DeepMimic** (`deepmimic`) | Bullet | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **ProtoMotions** (`protomotions`) | Isaac Gym, Isaac Lab, Genesis, Newton, MuJoCo | with small additions | Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial; Closed-loop rollouts at scale: policy, reward a |
| MimicKit | Isaac Gym, Isaac Lab, Newton | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **ASAP, HumanoidVerse and BeyondMimic (humanoid whole-body tracking for sim-to-real)** (`humanoid-tracking-sim2real`) | Isaac Gym, Isaac Lab, Genesis, MuJoCo | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **Humanoid-Gym** (`humanoid-gym`) | Isaac Gym, MuJoCo for sim-to-sim | with small additions | Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp |
| **MuJoCo MPC task set** (`mujoco-mpc`) | MuJoCo | with small additions | Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie); Closed-loop roll |
| **PHC and SMPLOlympics** (`phc-smplolympics`) | Isaac Gym | blocked | Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial; Closed-loop rollouts at scale: policy, reward a |
| **Extreme Parkour and Robot Parkour Learning** (`parkour`) | Isaac Gym | with small additions | Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid; Batched camera renderin |
| **TD-MPC2 multi-task suite (MT30, MT80)** (`tdmpc2-suite`) | MuJoCo (dm_control, Meta-World, MyoSuite), SAPIEN (ManiSkill | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **OGBench** (`ogbench`) | MuJoCo | with small additions | Offline dataset writer: Minari or HDF5 episodes with the environment spec, from rollouts; Closed-loop rollouts at scale: policy, reward and terminatio |
| Unity ML-Agents locomotion examples (Walker, Crawler, Worm) | Unity (PhysX) | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| Roboschool | Bullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| robot_lab | Isaac Lab | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| Multi-Agent MuJoCo (MaMuJoCo) | MuJoCo | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| Walk These Ways (Go1 gym) | Isaac Gym | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| flybody and dm_control animals (fruit fly, rodent, dog) | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| osim-rl (NeurIPS Learning to Run, AI for Prosthetics) | OpenSim | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| PyBullet Gymperium and pybullet_envs locomotion | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RoboPianist | MuJoCo | today | nothing |
| OpenAI Safety Gym | MuJoCo (mujoco-py) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| FastTD3 benchmark set | MuJoCo Playground, Isaac Lab, HumanoidBench | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| RaiSim examples | RaiSim (closed, activation key) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| URLB and ExORL | MuJoCo (dm_control) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Real-World RL Suite | MuJoCo (dm_control) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Booster Gym | Isaac Gym, MuJoCo for sim-to-sim | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Cassie MuJoCo sim and Cheetah-Software (vendor and lab simulators) | MuJoCo; own simulator | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Evolution Gym | own 2D mass-spring soft-body simulator | needs an engine | No 2D voxel soft-body engine |
| K-Scale ksim | MuJoCo MJX | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| DMControl Generalization Benchmark and Distracting Control Suite | MuJoCo (dm_control) | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Kinesis | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| ROBEL | MuJoCo | blocked* | real-robot evaluation: only a simulated twin can be made (real2sim.* + MuJoCo) |
| HumEnv | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| gym-quadruped | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Bullet-Safety-Gym | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |

## Household and navigation (45)

today 1, with small additions 31, needs an engine 13.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **Habitat 2.0/3.0 (Home Assistant Benchmark, rearrangement, social navigation)** (`habitat`) | Habitat-Sim (Bullet for rigid and articulated bodies; humans | with small additions | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| **AI2-THOR (iTHOR, RoboTHOR, ManipulaTHOR, ArchitecTHOR)** (`ai2-thor`) | Unity (PhysX) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **BEHAVIOR-1K (OmniGibson, BEHAVIOR Challenge 2025)** (`behavior-1k`) | Isaac Sim (OmniGibson on PhysX 5 / Omniverse) | needs an engine | room-scale scenes, navmesh and fast rendering; object-state logic |
| **ALFWorld** (`alfworld`) | TextWorld + AI2-THOR | with small additions | Symbolic home exporters: VirtualHome environment graph JSON and TextWorld PDDL game files; Goal language compiled to a verifier: BDDL/PDDL with quanti |
| **VLN-CE (R2R-CE, RxR-CE)** (`vln-ce`) | Habitat-Sim | with small additions | Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz; Navmesh op for room-scale scenes: geodesic d |
| **Room-to-Room (R2R) and Matterport3D Simulator** (`r2r`) | Matterport3D Simulator (panorama graph, no physics) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **VirtualHome (and Watch-And-Help, C-WAH)** (`virtualhome`) | Unity (animated humanoids, no robot physics) + pure-Python E | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **MolmoSpaces (MS-Bench, MolmoBot benchmarks)** (`molmospaces`) | MuJoCo (also exports to Isaac and ManiSkill) | with small additions | environment runtime (reset, step, predicate) and their format exporter |
| **ALFRED** (`alfred`) | Unity (AI2-THOR 2.1.0) | with small additions | Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules; Discrete skill layer ov |
| **ProcTHOR (ProcTHOR-10K)** (`procthor`) | Unity (AI2-THOR) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **PARTNR** (`partnr`) | Habitat-Sim 3.0 | with small additions | Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz; Object-state layer on MuJoCo: cooked, toggle |
| **EmbodiedBench** (`embodiedbench`) | AI2-THOR + Habitat 2.0 + CoppeliaSim (EB-Manipulation) | with small additions | Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules; Discrete skill layer ov |
| **Habitat Challenge ObjectNav / HM3D-OVON** (`habitat-objectnav`) | Habitat | needs an engine | room-scale scenes, navmesh and fast rendering; object-state logic |
| **InternUtopia / GRUtopia (GRScenes, GRBench)** (`internutopia`) | Isaac Sim | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **HomeRobot OVMM (Open-Vocabulary Mobile Manipulation challenge)** (`homerobot-ovmm`) | Habitat-Sim + real Hello Robot Stretch | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **InternNav (VLN-PE and related navigation benchmarks)** (`internnav`) | Isaac Sim (physical VLN) + Habitat (VLN-CE) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **iGibson 1.0/2.0 (BEHAVIOR-100)** (`igibson`) | PyBullet + own renderer | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RoboLab | Isaac Lab / Isaac Sim | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **ThreeDWorld (TDW; Transport Challenge, TDW-MAT)** (`tdw`) | Unity (PhysX; Obi for fluids and cloth; Flex earlier) | with small additions | deformable or fluid solver coupled to the robot in one world |
| **OpenEQA** (`openeqa`) | none (recorded episodes: HM3D renders via Habitat, ScanNet v | today | Semantic annotation of produced homes: category, room, receptacle surfaces, segmentation ids; Matterport-derived scans (MP3D, HM3D) and HSSD are non-c |
| **C-WAH / TDW-MAT (CoELA cooperative agents)** (`coela`) | VirtualHome (C-WAH) and ThreeDWorld (TDW-MAT) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **Embodied Agent Interface (EAI)** (`embodied-agent-interface`) | symbolic: BEHAVIOR (iGibson) and VirtualHome EvolvingGraph | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **ManiSkill-HAB** (`maniskill-hab`) | SAPIEN (ManiSkill3, GPU PhysX) | with small additions | Checked mobile manipulators as MJCF with base, arm and grasp controllers: Stretch, Fetch, Spot arm, Tiago, R1; Articulated furniture at home scale (fr |
| **RxR (Room-Across-Room)** (`rxr`) | Matterport3D Simulator / Habitat (RxR-CE) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **ARNOLD** (`arnold`) | Isaac Sim (PhysX 5 with particle fluids) | needs an engine | Liquids, powders and cloth coupled to the robot scene (fill, pour, cover, soak, fold); Articulated furniture at home scale (fridge, cabinets, drawers, |
| **GOAT-Bench** (`goat-bench`) | Habitat-Sim | with small additions | Habitat exporter: scene dataset config, GLB stage and objects, URDF furniture, navmesh, episodes.json.gz; Navmesh op for room-scale scenes: geodesic d |
| **REVERIE** (`reverie`) | Matterport3D Simulator | with small additions | Panorama graph exporter: viewpoints, connectivity JSON and skybox renders of a home; Semantic annotation of produced homes: category, room, receptacle |
| **SPOC / CHORES** (`spoc-chores`) | Unity (AI2-THOR, ProcTHOR-Objaverse houses) | with small additions | MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads; Procedural house builder to MJCF: floor plan, wall |
| **Habitat ObjectNav / HM3D-OVON** (`hm3d-ovon`) | Habitat-Sim | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **TEACh** (`teach`) | Unity (AI2-THOR) | with small additions | Object-state layer on MuJoCo: cooked, toggled, sliced, dirty, filled, temperature as tracked attributes with transition rules; Discrete skill layer ov |
| **AI2-THOR Rearrangement Challenge (RoomR)** (`ai2thor-rearrangement`) | Unity (AI2-THOR; ProcTHOR houses from 2022) | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **BARN Challenge / Arena-Rosnav** (`arena-rosnav`) | Gazebo (ROS) | with small additions | large outdoor or underwater world with its sensors |
| LEO / embodied-generalist evaluation (EAI tasks on 3D scenes) | Habitat (ObjNav on MP3D) + CLIPort; mostly offline 3D QA | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| SoundSpaces (AudioNav) | Habitat-Sim with acoustic simulation | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| AerialVLN | Unreal Engine 4 + AirSim | needs an engine* | large outdoor or underwater world with its sensors |
| BEHAVIOR Robot Suite (BRS) | real R1 robot; OmniGibson for sim counterpart | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| Touchdown (street-level VLN) | StreetView panorama graph | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| RoboTHOR ObjectNav Challenge | Unity (AI2-THOR) with real apartment twins | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| LoTa-Bench | AI2-THOR (ALFRED) and VirtualHome (WAH-NL) | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| SafeAgentBench | Unity (AI2-THOR) | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| CVDN / NDH (dialogue navigation) | Matterport3D Simulator | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| Mini-BEHAVIOR | MiniGrid (2D gridworld) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| EmbodiedEval | Unity (LEGENT) | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |
| HAZARD | ThreeDWorld (custom fire, flood, wind effects) | needs an engine* | room-scale scenes, navmesh and fast rendering; object-state logic |

## Driving and flight (33)

with small additions 9, needs an engine 18, blocked 6.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **CARLA Autonomous Driving Leaderboard** (`carla-leaderboard`) | CARLA on Unreal Engine | needs an engine | Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale; Road and scenario writers: OpenDRIVE maps, route or |
| **gym-pybullet-drones** (`gym-pybullet-drones`) | PyBullet | with small additions | Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces; PyBullet in its own interprete |
| **MetaDrive and ScenarioNet** (`metadrive`) | Panda3D with Bullet | needs an engine | No road-scale world: road network, traffic agents and traffic-rule criteria; The image refuses a second simulator in the interpreter; MetaDrive needs  |
| **AirSim (and Colosseum, Project AirSim successors)** (`airsim`) | Unreal Engine or Unity | needs an engine | large outdoor or underwater world with its sensors |
| **highway-env** (`highway-env`) | own 2D kinematics | with small additions | Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale; Environment object: generated Gymnasium reset, step |
| **Bench2Drive** (`bench2drive`) | CARLA | needs an engine | Driving engine: road network, traffic agents, vehicle model and traffic-rule checks at city scale; Road and scenario writers: OpenDRIVE maps, route or |
| **Flightmare and the DodgeDrone challenge** (`flightmare`) | own quadrotor dynamics with Unity rendering | with small additions | room-scale scenes, navmesh and fast rendering; object-state logic |
| **AlpaSim** (`alpasim`) | NuRec neural reconstruction (NVIDIA) microservices | needs an engine | Splat scenes are not rendered inside the simulation loop as camera observations; No road-scale world: road network, traffic agents and traffic-rule cr |
| **NAVSIM** (`navsim`) | none: log replay with a non-reactive 4-second rollout | blocked | Environments are recorded real driving logs under non-commercial licences; Splat scenes are not rendered inside the simulation loop as camera observat |
| **Waymax and the Waymo Sim Agents challenge** (`waymax`) | own JAX simulator | blocked | Environments are recorded real driving logs under non-commercial licences; No road-scale world: road network, traffic agents and traffic-rule criteria |
| **nuPlan** (`nuplan`) | own closed-loop log simulator | blocked | Environments are recorded real driving logs under non-commercial licences; No road-scale world: road network, traffic agents and traffic-rule criteria |
| **safe-control-gym** (`safe-control-gym`) | PyBullet with CasADi symbolic models | with small additions | Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces; Cost signal and constraint bud |
| **Aerial Gym Simulator** (`aerial-gym`) | Isaac Gym with Warp rendering | with small additions | Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces; Batched camera rendering for v |
| **HUGSIM** (`hugsim`) | 3D Gaussian splatting scenes + kinematic sim | needs an engine | Splat scenes are not rendered inside the simulation loop as camera observations; No road-scale world: road network, traffic agents and traffic-rule cr |
| **ScenarioNet** (`scenarionet`) | MetaDrive | needs an engine | No road-scale world: road network, traffic agents and traffic-rule criteria |
| **OpenUAV / TravelUAV** (`travel-uav`) | AirSim + UE4 | needs an engine | No city-scale photoreal outdoor world for flight or driving cameras; No rotor, drag or downwash model as an operation; only MJCF actuators and MuJoCo' |
| **NeuroNCAP** (`neuroncap`) | NeuRF (NeuRAD) rendering of nuScenes | blocked | Splat scenes are not rendered inside the simulation loop as camera observations; Environments are recorded real driving logs under non-commercial lice |
| **CommonRoad** (`commonroad`) | own XML scenario + vehicle models; SUMO coupling | with small additions | commonroad-io and its drivability checker are not in the image |
| DriveLM | none (nuScenes) and CARLA | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| Flow / SUMO-RL traffic | SUMO / Aimsun | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| SMARTS | own, with SUMO traffic and Bullet vehicles | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| DI-drive | CARLA and MetaDrive | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| GPUDrive and Nocturne | Madrona (GPU entity-component engine) | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| OmniDrones | Isaac Sim | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| DriveArena | LimSim traffic + diffusion world renderer | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| Nocturne | own C++ 2D | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| PyFlyt | PyBullet | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| F1TENTH Gym | own 2D single-track dynamics with ray-cast lidar | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| crazyflow | MuJoCo MJX with own drone dynamics in JAX | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| Assetto Corsa Gym | Assetto Corsa (commercial game) | blocked* | commercial software in the loop; an equivalent needs an open solver |
| Learn-to-Race and Assetto Corsa Gym | Arrival racing simulator (closed binary); Assetto Corsa (com | blocked* | commercial software in the loop; an equivalent needs an open solver |
| CityNav | point-cloud/orthophoto replay of SensatUrban (no physics) | needs an engine* | large outdoor or underwater world with its sensors |
| Duckietown Gym and AI Driving Olympics | own OpenGL simulator | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |

## Other (30)

today 1, with small additions 18, needs an engine 7, blocked 4.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **BOP Challenge (6D pose)** (`bop`) | BlenderProc for synthetic data; real test images | today | nothing |
| **SurRoL** (`surrol`) | PyBullet | with small additions | No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class; No controller layer: operational-space, impedance or moca |
| **TacSL (Isaac Lab tactile)** (`tacsl`) | Isaac Gym / Isaac Lab (PhysX) licence-gated | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **Virtual RobotX (VRX)** (`vrx`) | Gazebo Sim (Harmonic) | needs an engine | No water: buoyancy, added mass, waves, sonar and acoustic sensors; No SDF world writer or Gazebo Sim runner |
| **VMAS** (`vmas`) | own vectorised 2D physics (PyTorch) | with small additions | No multi-agent interface: several policies acting in one world each step; Closed-loop rollouts at scale: physics.batch holds ctrl constant for the who |
| **TACTO** (`tacto`) | PyBullet + pyrender | with small additions | No tactile sensor model: elastomer deformation and optical tactile image |
| **PolaRIS** (`polaris`) | Isaac Lab (licence-gated) + 2D Gaussian splat scenes | with small additions | Splat scenes are not rendered inside the simulation loop as camera observations; No environment runtime: reset sampler, step loop and success predicat |
| **Tactile Gym 2.0** (`tactile-gym`) | PyBullet | with small additions | No tactile sensor model: elastomer deformation and optical tactile image; No controller layer: operational-space, impedance or mocap end-effector cont |
| **ORBIT-Surgical** (`orbit-surgical`) | Isaac Lab (licence-gated) | with small additions | No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class; Closed-loop rollouts at scale: physics.batch holds ctrl c |
| **RoboCup Soccer Simulation (2D/3D) and RoboCup@Home sim** (`robocup-sim`) | rcssserver (2D), SimSpark/ODE (3D), Webots (humanoid virtual | with small additions | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| **RoboChallenge (Table30)** (`robochallenge`) | real robots; no simulator | blocked | Scores come from real robots; only a simulated twin can be produced |
| **AccelNet Surgical Robotics Challenge** (`surgical-robotics-challenge`) | AMBF (Bullet soft/rigid) | with small additions | No FEM soft tissue with cutting, grasping and suture thread; No environment runtime: reset sampler, step loop and success predicate as a Gymnasium cla |
| **RoboArena** (`roboarena`) | real robots (DROID platform); no simulator | blocked | Scores come from real robots; only a simulated twin can be produced |
| **LapGym (sofa_env)** (`lapgym`) | SOFA (FEM) | needs an engine | No FEM soft tissue with cutting, grasping and suture thread; Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are no |
| **ManiSkill-ViTac Challenge** (`maniskill-vitac`) | SAPIEN + IPC (FEM elastomer) | with small additions | No tactile sensor model: elastomer deformation and optical tactile image; No environment runtime: reset sampler, step loop and success predicate as a  |
| **HoloOcean** (`holoocean`) | Unreal Engine 4/5 (Holodeck fork) | needs an engine | No water: buoyancy, added mass, waves, sonar and acoustic sensors; No city-scale photoreal outdoor world for flight or driving cameras |
| JaxMARL (MABrax) | JAX, Brax | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| OceanSim | Isaac Sim (licence-gated) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| Multi-Robot Warehouse (RWARE) | own gridworld | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| Stonefish | own (Bullet-based hydrodynamics, OpenGL) | needs an engine* | road network, traffic agents and driving sensors (or log replay); MuJoCo has no road-scale world |
| UUV Simulator / DAVE | Gazebo (ROS) | needs an engine* | large outdoor or underwater world with its sensors |
| TacBench (Sparsh) | real tactile data (DIGIT, GelSight); no simulator | blocked* | real-robot evaluation: only a simulated twin can be made (real2sim.* + MuJoCo) |
| MarineGym | Isaac Sim (licence-gated) with added hydrodynamics | needs an engine* | large outdoor or underwater world with its sensors |
| Isaac for Healthcare | Isaac Lab (licence-gated) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| TacEx | Isaac Lab + GIPC soft body + Taxim/FOTS | needs an engine* | deformable or fluid solver coupled to the robot in one world |
| ObjectFolder Benchmark | offline neural object fields + TACTO; real-object dataset | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| MQE multi-agent quadruped environment | Isaac Gym (licence-gated) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |
| CathSim | MuJoCo | with small additions* | environment runtime (reset, step, predicate) and their format exporter |
| VLATest / RoboArena-sim / AutoEval | real WidowX cells, learned success classifier and reset poli | blocked* | real-robot evaluation: only a simulated twin can be made (real2sim.* + MuJoCo) |
| Surgical Gym | Isaac Gym / Isaac Sim (licence-gated) | with small additions* | equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets |

## Deformable (10)

with small additions 2, needs an engine 8.

| Benchmark | Engine | Verdict | What it needs |
| --- | --- | --- | --- |
| **SoftGym** (`softgym`) | NVIDIA FleX (PyFleX), closed-source binary core | needs an engine | Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; particles.batch takes no caller |
| **PlasticineLab** (`plasticinelab`) | Taichi (DiffTaichi MLS-MPM, differentiable) | needs an engine | particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine; No differentiable simulation path: gradients of t |
| **FluidLab** (`fluidlab`) | Taichi (FluidEngine: MPM/PBD/Stable Fluids, differentiable) | needs an engine | particles.batch takes no caller scene and has no coupling to a robot: pouring, scooping, plasticine |
| **GarmentLab** (`garmentlab`) | Isaac Sim (PhysX FEM/PBD particles) licence-gated | needs an engine | deformable or fluid solver coupled to the robot in one world |
| **DexGarmentLab** (`dexgarmentlab`) | Isaac Sim 4.5 licence-gated | needs an engine | Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; No environment runtime: reset s |
| **Deformable Ravens** (`deformable-ravens`) | PyBullet | with small additions | Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; No environment runtime: reset s |
| **DaXBench** (`daxbench`) | JAX (own MPM + mass-spring cloth, differentiable, batched) | needs an engine | Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; particles.batch takes no caller |
| **DEDO** (`dedo`) | PyBullet (FEM soft body) | with small additions | Cloth, rope and soft solids coupled to a robot are unproven: MuJoCo flex and cable are not exercised by any operation; No environment runtime: reset s |
| SoftZoo | Taichi (differentiable MPM) | needs an engine* | deformable or fluid solver coupled to the robot in one world |
| ThinShellLab | Taichi (differentiable thin-shell FEM + contact) | needs an engine* | deformable or fluid solver coupled to the robot in one world |

## Packages made from templates

39 of the worked packages are made from seven family templates by `ci/benchmark_packages_make.py` (one row a benchmark; add a row, run it,
and it writes, seals, lints, loads and steps the package): [mimicgen](examples/mimicgen/README.md), [libero-plus](examples/libero-plus/README.md), [colosseum](examples/colosseum/README.md), [peract-rlbench18](examples/peract-rlbench18/README.md), [furniturebench](examples/furniturebench/README.md), [arnold](examples/arnold/README.md), [vlabench](examples/vlabench/README.md), [voxposer](examples/voxposer/README.md), [industreal](examples/industreal/README.md), [automate](examples/automate/README.md), [text2reward](examples/text2reward/README.md), [tacsl](examples/tacsl/README.md), [d4rl-manip](examples/d4rl-manip/README.md), [robohive](examples/robohive/README.md), [eureka](examples/eureka/README.md), [ravens](examples/ravens/README.md), [vima-bench](examples/vima-bench/README.md), [code-as-policies](examples/code-as-policies/README.md), [gensim](examples/gensim/README.md), [ogbench-manip](examples/ogbench-manip/README.md), [language-table](examples/language-table/README.md), [surrol](examples/surrol/README.md), [orbit-surgical](examples/orbit-surgical/README.md), [surgical-robotics-challenge](examples/surgical-robotics-challenge/README.md), [gymnasium-robotics-fetch-hand](examples/gymnasium-robotics-fetch-hand/README.md), [pusht](examples/pusht/README.md), [vmas](examples/vmas/README.md), [arena-rosnav](examples/arena-rosnav/README.md), [safe-control-gym](examples/safe-control-gym/README.md), [aerial-gym](examples/aerial-gym/README.md), [flightmare](examples/flightmare/README.md), [dreureka](examples/dreureka/README.md), [eurekaverse](examples/eurekaverse/README.md), [habitat-objectnav](examples/habitat-objectnav/README.md), [hm3d-ovon](examples/hm3d-ovon/README.md), [goat-bench](examples/goat-bench/README.md), [vln-ce](examples/vln-ce/README.md), [homerobot-ovmm](examples/homerobot-ovmm/README.md), [spoc-chores](examples/spoc-chores/README.md).
`ci/benchmark_packages_missing.py` lists the benchmark pages that still have no package, by family and system.

## Second round of template packages, and what the form does not hold

16 more packages come from `ci/benchmark_packages_more.py`, which reuses the templates above and adds four: two arms at one table, the H1
stand-in on a plane, a wheeled car, and a Fetch arm stand-in: [cap-x](examples/cap-x/README.md), [gensim2](examples/gensim2/README.md), [molmospaces](examples/molmospaces/README.md), [partnet-mobility](examples/partnet-mobility/README.md), [tactile-gym](examples/tactile-gym/README.md), [maniskill-hab](examples/maniskill-hab/README.md), [dexmimicgen](examples/dexmimicgen/README.md), [rocobench](examples/rocobench/README.md), [procthor](examples/procthor/README.md), [ai2thor-rearrangement](examples/ai2thor-rearrangement/README.md), [rxr](examples/rxr/README.md), [igibson](examples/igibson/README.md), [travel-uav](examples/travel-uav/README.md), [bigym](examples/bigym/README.md), [internutopia](examples/internutopia/README.md), [highway-env](examples/highway-env/README.md).
Facts read in a benchmark's own source carry the file and line under `native.read`; the 22 most used packages carry such a line too.

## Third round: more stand-ins and scene-graph packages

21 more packages come from `ci/benchmark_packages_third_even.py`. Eighteen reuse the templates above (table, two arms, the H1 stand-in, a quadrotor, rooms, and planar bodies for a soccer player, a boat hull and an underwater vehicle at fixed depth); three are symbolic packages (`engine.name: symbolic`, a scene graph in `env/graph.json`, a goal of `edge` and `state` atoms, the verbs in `env/task.json`): [articulate-anything](examples/articulate-anything/README.md), [urdformer](examples/urdformer/README.md), [gen2sim](examples/gen2sim/README.md), [embodied-playground](examples/embodied-playground/README.md), [gym-anything-robotics](examples/gym-anything-robotics/README.md), [robotworld](examples/robotworld/README.md), [real2simlab](examples/real2simlab/README.md), [bi-dexhands](examples/bi-dexhands/README.md), [controlharbor](examples/controlharbor/README.md), [rle-bench](examples/rle-bench/README.md), [airsim](examples/airsim/README.md), [infinigen](examples/infinigen/README.md), [internnav](examples/internnav/README.md), [r2r](examples/r2r/README.md), [tdw](examples/tdw/README.md), [robocup-sim](examples/robocup-sim/README.md), [vrx](examples/vrx/README.md), [holoocean](examples/holoocean/README.md), [alfworld](examples/alfworld/README.md), [embodied-agent-interface](examples/embodied-agent-interface/README.md), [coela](examples/coela/README.md). `python ci/benchmark_packages_third_even.py --open` prints, for each benchmark of its half the form cannot hold, why and what the loader would need.

32 more come from `ci/benchmark_packages_third.py`, which reuses the templates above and adds two deformable parts written in the scene: a rope of capsule links on ball joints, and a square cloth (a MuJoCo flexcomp, whose vertices are bodies the predicates read by name): [ale](examples/ale/README.md), [embodied-first-exam](examples/embodied-first-exam/README.md), [genie-sim](examples/genie-sim/README.md), [polaris](examples/polaris/README.md), [robochallenge](examples/robochallenge/README.md), [text2sim](examples/text2sim/README.md), [vabar](examples/vabar/README.md), [maniskill-vitac](examples/maniskill-vitac/README.md), [tacto](examples/tacto/README.md), [infinite-mobility](examples/infinite-mobility/README.md), [real2code](examples/real2code/README.md), [robogen](examples/robogen/README.md), [codeactionbench](examples/codeactionbench/README.md), [robotwin-generator](examples/robotwin-generator/README.md), [daxbench](examples/daxbench/README.md), [deformable-ravens](examples/deformable-ravens/README.md), [garmentlab](examples/garmentlab/README.md), [dexgraspnet](examples/dexgraspnet/README.md), [embodiedbench](examples/embodiedbench/README.md), [holodeck-generator](examples/holodeck-generator/README.md), [partnr](examples/partnr/README.md), [physcene](examples/physcene/README.md), [reverie](examples/reverie/README.md), [teach](examples/teach/README.md), [language-to-rewards](examples/language-to-rewards/README.md), [omni-epic](examples/omni-epic/README.md), [alpasim](examples/alpasim/README.md), [bench2drive](examples/bench2drive/README.md), [commonroad](examples/commonroad/README.md), [hugsim](examples/hugsim/README.md), [neuroncap](examples/neuroncap/README.md), [waymax](examples/waymax/README.md). Where the benchmark itself is a generator, a real robot, a dialogue or a neural rendering, the package holds one plain instance of its task and its README says the rest is left out.

The loader's form is a rigid-body scene stepped by control actions, scored by a predicate on its state. It does not hold, and no package
pretends to hold:
- benchmarks where the agent writes the environment, the object, the scene, the CAD part or the program and the artefact is scored (36 pages):
  their form is the task card of [agent-built-tasks.md](agent-built-tasks.md), with a verifier over the files the agent leaves;
- benchmarks whose action is free text, dialogue or an answer (teach, openeqa), and panorama-graph moves (reverie): they need a form with a text
  or graph action and a checker over the transcript, which is not built (symbolic steps on a scene graph are: alfworld, coela, embodied-agent-interface;
  r2r has a continuous stand-in);
  the continuous forms of the same tasks are the vln-ce and rxr packages;
- fluid and soft volumes, garments beyond a square cloth, tactile images, water, and driving that needs a road network, other drivers, logs or neural rendering;
- real-robot benchmarks (roboarena, robochallenge).

10 more come from `ci/benchmark_packages_loader_reads.py`, which uses the loader's body sets, sensors, replayed actors and placement reads: [dedo](examples/dedo/README.md), [dexgarmentlab](examples/dexgarmentlab/README.md), [fluidlab](examples/fluidlab/README.md), [lapgym](examples/lapgym/README.md), [navsim](examples/navsim/README.md), [nuplan](examples/nuplan/README.md), [phyre](examples/phyre/README.md), [plasticinelab](examples/plasticinelab/README.md), [scenarionet](examples/scenarionet/README.md), [softgym](examples/softgym/README.md).

## Answer packages

Eight benchmarks that score an answer are packages in the [answer form](package-form.md#the-answer-form), from
`ci/benchmark_packages_answers.py`: [bop](examples/bop/README.md), [blendergym](examples/blendergym/README.md),
[cad-recode](examples/cad-recode/README.md), [cadagentbench](examples/cadagentbench/README.md), [cadbench](examples/cadbench/README.md)
(object count and collision of the built scene; the suite's vision-language grading is left out),
[fusion360-gallery](examples/fusion360-gallery/README.md) (a sketch-and-extrude rebuild of a target made anew, on the open kernel),
[sceneeval](examples/sceneeval/README.md), [text2cad](examples/text2cad/README.md).

Seven stay without a package, each for a stated reason:
- openeqa: the answer is free text that an LLM scores against a human answer (LLM-Match), and the questions are about scans held
  under Matterport and ScanNet terms; no metric of the answer form reads free text, and no scene of ours stands in for a scan.
- buildarena: the machine the model builds is scored in Besiege, a game under its own licence; no open simulator reproduces its
  blocks, and the code licence is not stated.
- frontier-eng: the score is the improvement over a frozen baseline within a budget, which neither form measures, and the code,
  asset and data licences are unread.
- roboarena: a real-robot protocol: people at seven labs compare two policies on DROID arms, and the ranking is fitted from their
  preferences; nothing simulated stands in for it.
- robot-daily-exam: ten working days with a stateful user simulator and persistent state across days, judged on notes and code
  the agent writes; the form has one episode and no user, and the data licence is unread.
- roboarcade: no release to read (the page waits for it), so no task can be described; when it appears, its MuJoCo packs fit the
  control-loop form.
- robouniverse-10k: the environments are made from real videos under an unread licence; a table-family package needs its task
  list, and freezing its episodes needs MuJoCo, which the machine that wrote these packages lacks.
