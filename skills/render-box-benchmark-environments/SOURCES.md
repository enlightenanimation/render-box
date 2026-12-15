# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Only facts were taken (file
names, formats, thresholds, counts), and no asset or data is re-hosted. Licences are as each source states them.
The full list of 298 benchmarks, with each one's code link and licences, is `docs/benchmarks/catalogue.json`.

## The package form

- **LIBERO**, https://github.com/Lifelong-Robot-Learning/LIBERO, MIT (code): BDDL task files, named regions, the
  seven predicates, frozen initial states, the drawer threshold in the object class.
- **robosuite**, https://github.com/ARISE-Initiative/robosuite, MIT: placement samplers, controller configuration,
  MJCF robot and object models.
- **Meta-World**, https://github.com/Farama-Foundation/Metaworld, MIT: a reset box and a distance threshold a task,
  50 goal variants, a scripted policy a task.
- **ManiSkill**, https://github.com/haosulab/ManiSkill, Apache-2.0: uniform reset draws and an evaluate function.
- **DeepMind Control Suite**, https://github.com/google-deepmind/dm_control, Apache-2.0: reward terms with a
  tolerance and a horizon.
- **Habitat**, https://github.com/facebookresearch/habitat-lab, MIT: a frozen episode file apart from the scene.
- **robomimic**, https://github.com/ARISE-Initiative/robomimic, MIT: demonstrations that carry states, actions and
  the model, which the open-loop replay check uses.
- **Gymnasium**, https://github.com/Farama-Foundation/Gymnasium, MIT: the reset and step interface.
- **MuJoCo**, https://github.com/google-deepmind/mujoco, Apache-2.0: MJCF, the state vector, sites and keyframes.
- **Agents' Last Exam task base**, https://github.com/agentslastexam/ale-tasks-base, unstated (facts only): the
  task folder the export writes.

## Household scenes and agent-written tasks

- **MolmoSpaces**, https://github.com/allenai/molmospaces, Apache-2.0: a scene test before tasks are sampled.
- **PARTNR**, https://github.com/facebookresearch/partnr-planner, MIT: predicates over lists and counts.
- **BEHAVIOR-1K BDDL**, https://github.com/StanfordVL/BEHAVIOR-1K, MIT: an engine-free goal language.
- **MuJoCo spec editing skill**, https://github.com/google-deepmind/mujoco (doc/skills/spec_editing), Apache-2.0:
  attaching sub-models under a prefix.
- **GenSim**, https://github.com/liruiw/GenSim, MIT: acceptance by run and oracle.

## The major suites (one page each in `docs/benchmarks/`)

- **CARLA Autonomous Driving Leaderboard**, https://github.com/carla-simulator/leaderboard, MIT (code), facts only.
- **Gymnasium MuJoCo (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, ...)**, https://github.com/Farama-Foundation/Gymnasium, MIT (code), facts only.
- **DeepMimic**, https://github.com/xbpeng/DeepMimic, MIT (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **dm_control locomotion**, https://github.com/google-deepmind/dm_control, Apache-2.0 (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Genesis**, https://github.com/Genesis-Embodied-AI/Genesis, Apache-2.0 (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Gymnasium classic control and Box2D**, https://github.com/Farama-Foundation/Gymnasium, MIT (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Humanoid-Gym**, https://github.com/roboterax/humanoid-gym, no licence declared to the host, facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **ASAP**, https://github.com/LeCAR-Lab/ASAP, MIT (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **mjlab**, https://github.com/mujocolab/mjlab, Apache-2.0 (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **MuJoCo MPC**, https://github.com/google-deepmind/mujoco_mpc, Apache-2.0 (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Newton**, https://github.com/newton-physics/newton, Apache-2.0 (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **OGBench**, https://github.com/seohongpark/ogbench, MIT (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Extreme Parkour**, https://github.com/chengxuxin/extreme-parkour, licence file not recognised by the host, facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **PHC**, https://github.com/ZhengyiLuo/PHC, licence file not recognised by the host, facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **SMPLOlympics**, https://github.com/SMPLOlympics/SMPLOlympics, licence file not recognised by the host, facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **ProtoMotions**, https://github.com/NVlabs/ProtoMotions, Apache-2.0 (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **TD-MPC2**, https://github.com/nicklashansen/tdmpc2, MIT (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Unitree RL Gym**, https://github.com/unitreerobotics/unitree_rl_gym, BSD-3-Clause (code), facts only (licence as the host reports it, 14 Dec 2026; files not read).
- **Isaac Lab task set**, https://github.com/isaac-sim/IsaacLab, BSD-3-Clause (isaaclab_mimic Apache-2.0) (code), facts only.
- **Infinigen (Indoors and Articulated)**, https://github.com/princeton-vl/infinigen, BSD-3-Clause (code), facts only.
- **DeepMind Control Suite**, https://github.com/google-deepmind/dm_control, Apache-2.0 (code), facts only.
- **ManiSkill 3**, https://github.com/mani-skill/ManiSkill, Apache-2.0 (code), facts only.
- **Brax environments**, https://github.com/google/brax, Apache-2.0 (code), facts only.
- **Eureka**, https://github.com/eureka-research/Eureka, MIT (code), facts only.
- **legged_gym**, https://github.com/leggedrobotics/legged_gym, BSD-3-Clause (code), facts only.
- **Habitat 2.0/3.0 (Home Assistant Benchmark, rearrangement, social navigation)**, https://github.com/facebookresearch/habitat-lab, MIT (code), facts only.
- **RoboTwin 2.0**, https://github.com/RoboTwin-Platform/RoboTwin, MIT (code), facts only.
- **RoboTwin 2.0 task and code generator**, https://github.com/RoboTwin-Platform/RoboTwin, MIT (code), facts only.
- **IsaacGymEnvs**, https://github.com/isaac-sim/IsaacGymEnvs, BSD-3-Clause (code), facts only.
- **robosuite**, https://github.com/ARISE-Initiative/robosuite, MIT (code), facts only.
- **LIBERO**, https://github.com/Lifelong-Robot-Learning/LIBERO, MIT (code), facts only.
- **MuJoCo Playground**, https://github.com/google-deepmind/mujoco_playground, Apache-2.0 (code), facts only.
- **ALOHA sim (ACT) / gym-aloha**, https://github.com/huggingface/gym-aloha, Apache-2.0 (gym-aloha), MIT (act) (code), facts only.
- **gym-pybullet-drones**, https://github.com/learnsyslab/gym-pybullet-drones, MIT (code), facts only.
- **Franka Kitchen**, https://github.com/Farama-Foundation/Gymnasium-Robotics, MIT (Farama); original Apache-2.0 (code), facts only.
- **Gymnasium-Robotics (Fetch, Shadow Hand, Adroit, Franka Kitchen, Ant and Point Maze, MaMuJoCo)**, https://github.com/Farama-Foundation/Gymnasium-Robotics, MIT (code), facts only.
- **Meta-World**, https://github.com/Farama-Foundation/Metaworld, MIT (code), facts only.
- **RoboCasa / RoboCasa365**, https://github.com/robocasa/robocasa, MIT (code), facts only.
- **RoboVerse (MetaSim)**, https://github.com/RoboVerseOrg/RoboVerse, Apache-2.0 (code), facts only.
- **AI2-THOR (iTHOR, RoboTHOR, ManipulaTHOR, ArchitecTHOR)**, https://github.com/allenai/ai2thor, Apache-2.0 (code), facts only.
- **RLBench**, https://github.com/stepjam/RLBench, custom Imperial licence, non-commercial research only (BSD parts excepted) (code), facts only.
- **BEHAVIOR-1K (OmniGibson, BEHAVIOR Challenge 2025)**, https://github.com/StanfordVL/BEHAVIOR-1K, MIT (code), facts only.
- **D4RL locomotion and Minari**, https://github.com/Farama-Foundation/D4RL, Apache-2.0 (code), facts only.
- **robomimic**, https://github.com/ARISE-Initiative/robomimic, MIT (code), facts only.
- **LocoMuJoCo**, https://github.com/robfiras/loco-mujoco, MIT (code), facts only.
- **MyoSuite and MyoChallenge**, https://github.com/MyoHub/myosuite, Apache-2.0 (code), facts only.
- **MetaDrive and ScenarioNet**, https://github.com/metadriverse/metadrive, Apache-2.0 (code), facts only.
- **RoboGen**, https://github.com/Genesis-Embodied-AI/RoboGen, Apache-2.0 (code), facts only.
- **SimplerEnv (SIMPLER)**, https://github.com/simpler-env/SimplerEnv, MIT (envs fork Apache-2.0) (code), facts only.
- **CALVIN**, https://github.com/mees/calvin, MIT (code), facts only.
- **CaP-X (CaP-Gym, CaP-Bench)**, https://github.com/capgym/cap-x, MIT (code), facts only.
- **ALFWorld**, https://github.com/alfworld/alfworld, MIT (code), facts only.
- **VLN-CE (R2R-CE, RxR-CE)**, https://github.com/jacobkrantz/VLN-CE, MIT (code), facts only.
- **HumanoidBench**, https://github.com/carlosferrazza/humanoid-bench, MIT (code), facts only.
- **Room-to-Room (R2R) and Matterport3D Simulator**, https://github.com/peteanderson80/Matterport3DSimulator, MIT (code), facts only.
- **VirtualHome (and Watch-And-Help, C-WAH)**, https://github.com/xavierpuigf/virtualhome, MIT (code), facts only.
- **Safety-Gymnasium**, https://github.com/PKU-Alignment/safety-gymnasium, Apache-2.0 (code), facts only.
- **Holodeck**, https://github.com/allenai/Holodeck, Apache-2.0 (code), facts only.
- **MolmoSpaces (MS-Bench, MolmoBot benchmarks)**, https://github.com/allenai/molmospaces, Apache-2.0 (code), facts only.
- **BOP Challenge (6D pose)**, https://github.com/thodan/bop_toolkit, MIT (code), facts only.
- **ALFRED**, https://github.com/askforalfred/alfred, MIT (code), facts only.
- **ProcTHOR (ProcTHOR-10K)**, https://github.com/allenai/procthor, Apache-2.0 (code), facts only.
- **PARTNR**, https://github.com/facebookresearch/partnr-planner, MIT (code), facts only.
- **Embodied First Exam (EFE)**, https://github.com/mll-lab-nu/embodied-first-exam, MIT (code), facts only.
- **EmbodiedBench**, https://github.com/EmbodiedBench/EmbodiedBench, none stated in repo (code), facts only.
- **GenSim**, https://github.com/liruiw/GenSim, MIT (code), facts only.
- **Habitat Challenge ObjectNav / HM3D-OVON**, https://github.com/facebookresearch/habitat-challenge, MIT (code), facts only.
- **SoftGym**, https://github.com/Xingyu-Lin/softgym, BSD-3-Clause (code), facts only.
- **SurRoL**, https://github.com/med-air/SurRoL, MIT (code), facts only.
- **Articulate-Anything**, https://github.com/vlongle/articulate-anything, none stated (code), facts only.
- **PlasticineLab**, https://github.com/hzaskywalker/PlasticineLab, no SPDX licence detected by GitHub (none) (code), facts only.
- **GenSim2**, https://github.com/GenSim2/GenSim2, MIT (code), facts only.
- **Agents' Last Exam (ALE)**, https://github.com/AgentsLastExam/orbit, none stated on orbit (code), facts only.
- **Adroit (hand manipulation suite)**, https://github.com/Farama-Foundation/Gymnasium-Robotics, MIT (code), facts only.
- **Code as Policies (RoboCodeGen)**, https://github.com/google-research/google-research, Apache-2.0 (code), facts only.
- **Gym-Anything for Robotics (RoboWorld)**, https://github.com/gym-anything/robotics, MIT (code), facts only.
- **PartNet-Mobility**, https://github.com/haosulab/SAPIEN, SAPIEN engine MIT-style (repo reports NOASSERTION) (code), facts only.
- **RLE-Bench**, https://github.com/RLE-Bench/RLE-Bench, licence not read; THIRD_PARTY_NOTICES.md present (code), facts only.
- **RoboARCade**, none found, not read (code), facts only.
- **RobotWorld**, https://github.com/robotworldai/robotworld, not read (code), facts only.
