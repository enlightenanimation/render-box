"""A benchmark's own environment, run by its own code, behind the face ``env_controllers`` drives.

``world`` makes the one a run file names. ``Farama`` (Gymnasium-Robotics), ``MetaWorld``, ``Control`` (dm_control) and ``OGBench`` come from
the released packages the run file lists; the image does not carry them. ``Gym`` is a Gymnasium id (Farama, MIT; ``Hopper-v5``, ``CartPole-v1``) and ``Robosuite`` one of robosuite's tasks (ARISE, MIT;
``Lift``): their reward, reset, episode length and success check, untouched. The image carries both for their models, without a few
packages they import at load and use only for windows, videos or speed, so ``stand_ins`` puts empty modules in those names:
``imageio``, ``cv2``, ``termcolor`` and ``numba`` (whose decorator then compiles nothing: the same arithmetic, slower). MuJoCo 4.1's
enum values no longer equal NumPy integers, which robosuite 1.5.2 compares, so it is given plain integers. Every result says so
(``shims``). Import this file only in a process of its own: the stand-ins stay.
"""
from __future__ import annotations

import copy
import importlib.util
import logging
import sys
import types
from typing import Any, Mapping

import mujoco
import numpy as np


def stand_ins(robosuite: bool = False) -> list[str]:
    """Puts the missing names in place and lists them."""
    made = []
    for name in ("imageio", "cv2", "termcolor", "numba"):
        if name in sys.modules or importlib.util.find_spec(name) or (name != "imageio" and not robosuite):
            continue
        module = types.ModuleType(name)
        module.jit = module.njit = lambda *a, **k: a[0] if a and callable(a[0]) else (lambda f: f)
        module.colored = lambda text, *a, **k: text
        sys.modules[name] = module
        made.append(f"{name}: empty")
    if robosuite and not isinstance(getattr(mujoco.mjtJoint, "mjJNT_FREE"), int):
        for kind in ("mjtJoint", "mjtObj", "mjtGeom", "mjtTrn"):
            old = getattr(mujoco, kind)
            setattr(mujoco, kind, types.SimpleNamespace(**{n: int(v) for n, v in old.__members__.items()}))
        made.append("mujoco enums: plain integers")
        full = mujoco.mj_fullM

        def older(model: Any, out: Any, data: Any) -> None:         # robosuite passes data.qM, which 4.1 no longer has
            try:
                full(model, data, out)
            except TypeError:
                full(model, out, data.M)

        mujoco.mj_fullM = older
        import robosuite.utils.binding_utils as binding  # noqa: PLC0415

        binding.MjData.qM = property(lambda self: self._data)
        made.append("mj_fullM: called as in 4.1")
    return made


def _version(package: str) -> str:
    import importlib.metadata  # noqa: PLC0415

    return importlib.metadata.version(package)


def world(env: Mapping[str, Any]) -> Any:
    """The suite's own world that ``env`` of a run file names."""
    for key, kind in (("gymnasium_robotics", Farama), ("metaworld", MetaWorld), ("dm_control", Control), ("ogbench", OGBench), ("gymnasium", Gym)):
        if key in env:
            return kind(env[key], env["options"]) if env.get("options") else kind(env[key])
    return Robosuite(env["robosuite"], env.get("options"))


class _World:
    """What ``env_controllers`` asks of a world, over a MuJoCo ``model`` and ``data``."""

    mode, controller, hand, task_scale = "torque", {}, -1, 1.0

    def _id(self, kind: str, name: str) -> int:
        found = mujoco.mj_name2id(self.model, int(getattr(mujoco.mjtObj, f"mjOBJ_{kind.upper()}")), name)
        if found < 0:
            raise ValueError(f"the environment holds no {kind} {name!r}")
        return found

    def _pos(self, ref: str) -> np.ndarray:
        kind, _, name = ref.partition(":")
        return (self.data.xpos if kind == "body" else self.data.site_xpos)[self._id(kind, name)]


class Gym(_World):
    """``success`` is the return at or above the threshold Gymnasium registers for the task (None when it registers none)."""

    def __init__(self, name: str, options: Mapping[str, Any] | None = None) -> None:
        self.shims = stand_ins()
        import gymnasium  # noqa: PLC0415 - the gfx interpreter's

        self.env = gymnasium.make(name, **(options or {}))
        self.raw, self.horizon = self.env.unwrapped, self.env.spec.max_episode_steps
        self.threshold, self.version = self.env.spec.reward_threshold, f"gymnasium {gymnasium.__version__}"
        space = self.env.action_space
        self.choices = int(space.n) if hasattr(space, "n") else 0
        self.low = np.array([-1.0]) if self.choices else np.asarray(space.low, dtype=float)
        self.high = np.array([1.0]) if self.choices else np.asarray(space.high, dtype=float)
        self.physics = hasattr(self.raw, "data")
        self.model, self.data = (self.raw.model, self.raw.data) if self.physics else (None, None)
        self.control_s = float(getattr(self.raw, "dt", getattr(self.raw, "tau", 0.05)))
        self.actuators = list(range(len(self.low)))
        self.robot = {"actuators": self.actuators}

    def reset(self, seed: int) -> None:
        self.env.reset(seed=seed)
        self.model, self.data = (self.raw.model, self.raw.data) if self.physics else (None, None)
        self.total = 0.0

    def _ask(self, action: np.ndarray) -> Any:
        if self.choices:
            return min(int((float(np.clip(action[0], -1, 1)) + 1) / 2 * self.choices), self.choices - 1)
        return np.clip(action, self.low, self.high).astype(self.env.action_space.dtype)

    def snapshot(self) -> Any:
        if not self.physics:
            return {k: copy.deepcopy(v) for k, v in vars(self.raw).items() if k in ("state", "steps_beyond_terminated", "last_u")}
        state = np.empty(mujoco.mj_stateSize(self.model, int(mujoco.mjtState.mjSTATE_INTEGRATION)))
        mujoco.mj_getState(self.model, self.data, state, int(mujoco.mjtState.mjSTATE_INTEGRATION))
        return state

    def restore(self, held: Any, settle: bool = False) -> None:
        if not self.physics:
            vars(self.raw).update(copy.deepcopy(held))
            return
        mujoco.mj_setState(self.model, self.data, held, int(mujoco.mjtState.mjSTATE_INTEGRATION))
        mujoco.mj_forward(self.model, self.data)       # the tasks read body positions before they step

    def advance(self, action: np.ndarray) -> tuple[float, bool]:
        _, reward, ended, _, _ = self.raw.step(self._ask(action))
        return float(reward), bool(ended)

    def step(self, action: np.ndarray) -> tuple[float, bool]:
        reward, ended = self.advance(action)
        self.total += reward
        return reward, ended

    def success(self) -> bool | None:
        return None if self.threshold is None else self.total >= self.threshold


class Farama(Gym):
    """An id of Gymnasium-Robotics (Farama, MIT): ``success`` is the suite's own word in ``info``, where a maze is done once its goal is
    reached, the kitchen once its named tasks are done, and any other task is judged by its last step. Fetch takes ``[dx, dy, dz, grip]``,
    5 cm a unit; the kitchen's arm takes joint speeds, two radians a second a unit."""

    task_scale = 0.05

    def __init__(self, name: str, options: Mapping[str, Any] | None = None) -> None:
        import gymnasium  # noqa: PLC0415
        import gymnasium_robotics  # noqa: PLC0415 - from the released package the run names

        gymnasium.register_envs(gymnasium_robotics)
        super().__init__(name, options)
        self.version = f"gymnasium-robotics {gymnasium_robotics.__version__}, MuJoCo {mujoco.__version__}"
        self.kitchen = "Kitchen" in name
        self.ever, self.word = "Maze" in name or self.kitchen, False
        self.fetch = "Fetch" in name
        inner = getattr(self.raw, "point_env", None) or getattr(self.raw, "ant_env", None)
        if inner is not None:
            self.control_s = float(inner.model.opt.timestep * inner.frame_skip)
        if self.kitchen:
            self.mode, self.control_s = "joint_velocity", float(self.raw.robot_env.dt)
            names = [mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_ACTUATOR, k) for k in range(self.model.nu)]
            self.robot = {"actuators": names}
        if self.fetch:
            self.mode, self.actuators, self.robot = "osc_pose", [], {"actuators": []}
        self.reset(0)

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.word = False
        if self.fetch:
            self.hand = self._id("site", "robot0:grip")
            self.raw._render_callback()                # the suite puts its goal mark in place only when it draws

    @property
    def target(self) -> np.ndarray:
        return self.data.site_xpos[self.hand]          # its steps are counted from where the hand is

    def cells(self) -> np.ndarray:
        """The open cells of the suite's own maze."""
        maze = self.raw.maze
        return np.array([maze.cell_rowcol_to_xy(np.array([i, j])) for i, line in enumerate(maze.maze_map) for j, cell in enumerate(line) if cell != 1])

    def advance(self, action: np.ndarray) -> tuple[float, bool]:
        _, reward, ended, _, info = self.raw.step(self._ask(action))
        if self.kitchen:
            self.word = set(self.raw.goal) <= set(info["episode_task_completions"])
        else:
            self.word = bool(info.get("is_success", info.get("success", False)))
        return float(reward), bool(ended) or (self.ever and self.word)

    def success(self) -> bool:
        return self.word


class MetaWorld(_World):
    """One of Meta-World's tasks (Farama, MIT) at its ``seed``-th goal of the 50 its benchmark draws. ``expert`` is the scripted policy
    the suite ships for the task; it reads the suite's observation. Success at any step counts, as in its paper."""

    def __init__(self, name: str) -> None:
        self.shims = stand_ins()
        import metaworld  # noqa: PLC0415 - from the released package the run names
        from metaworld import policies  # noqa: PLC0415

        self.name = name
        words = "".join(part.capitalize() for part in name.removesuffix("-v3").split("-"))
        told = {"PegInsertSide": "PegInsertionSide"}
        self.policy = getattr(policies, f"Sawyer{told.get(words, words)}V3Policy")
        self.bench = metaworld.MT1(name, seed=0)
        self.env = self.bench.train_classes[name]()
        self.version = f"metaworld {_version('metaworld')}, MuJoCo {mujoco.__version__}"
        self.threshold, self.horizon, self.control_s = None, int(self.env.max_path_length), float(self.env.dt)
        self.low, self.high = -np.ones(4), np.ones(4)
        self.actuators, self.robot = [], {"actuators": []}
        self.reset(0)

    def reset(self, seed: int) -> None:
        self.env.set_task(self.bench.train_tasks[seed % len(self.bench.train_tasks)])
        self.env.seed(seed)
        self.seen, _ = self.env.reset()
        self.model, self.data = self.env.model, self.env.data
        self.own, self.total, self.word = self.policy(), 0.0, False

    def expert(self) -> np.ndarray:
        return np.clip(self.own.get_action(self.seen), self.low, self.high)

    def step(self, action: np.ndarray) -> tuple[float, bool]:
        self.seen, reward, _, _, info = self.env.step(np.asarray(action, dtype=np.float32))
        self.total += float(reward)
        self.word = self.word or float(info["success"]) > 0
        return float(reward), self.word

    def success(self) -> bool:
        return self.word


class Control(_World):
    """A task of dm_control's suite (Google DeepMind, Apache-2.0), ``cartpole/swingup``. Its measure is the return of an episode, at
    most 1000; it has no success check."""

    def __init__(self, name: str) -> None:
        self.shims = stand_ins()
        from dm_control import suite  # noqa: PLC0415 - from the released package the run names

        domain, _, task = name.partition("/")
        self.make = lambda seed: suite.load(domain, task, task_kwargs={"random": seed})
        self.version, self.threshold = f"dm_control {_version('dm_control')}, MuJoCo {mujoco.__version__}", None
        self.reset(0)
        spec = self.env.action_spec()
        self.low, self.high = np.asarray(spec.minimum, dtype=float), np.asarray(spec.maximum, dtype=float)
        self.control_s, self.horizon = float(self.env.control_timestep()), int(round(self.env._step_limit))
        self.actuators = list(range(len(self.low)))
        self.robot = {"actuators": self.actuators}

    def reset(self, seed: int) -> None:
        self.env = self.make(seed)
        self.env.reset()
        self.physics, self.task = self.env.physics, self.env.task
        self.model, self.data = self.physics.model.ptr, self.physics.data.ptr
        self.total = 0.0

    snapshot = Gym.snapshot
    restore = Gym.restore

    def advance(self, action: np.ndarray) -> tuple[float, bool]:
        """The suite's own step without its bookkeeping: a plan is tried, not counted."""
        self.task.before_step(np.clip(action, self.low, self.high), self.physics)
        self.physics.step(self.env._n_sub_steps)
        self.task.after_step(self.physics)
        return float(self.task.get_reward(self.physics)), self.task.get_termination(self.physics) is not None

    def step(self, action: np.ndarray) -> tuple[float, bool]:
        reward, ended = self.advance(action)
        self.total += reward
        return reward, ended

    def success(self) -> None:
        return None


class OGBench(_World):
    """An environment of OGBench (MIT) at one of its five evaluation goals (``seed`` counts through them, and draws the start).
    ``expert`` is the suite's own way of making its data: its cube oracle, or its maze's next cell on the way to the goal."""

    def __init__(self, name: str) -> None:
        self.shims = stand_ins()
        import ogbench  # noqa: PLC0415 - from the released package the run names

        self.env = ogbench.make_env_and_datasets(name, env_only=True)
        self.raw, self.horizon = self.env.unwrapped, int(self.env.spec.max_episode_steps)
        self.version, self.threshold = f"ogbench {_version('ogbench')}, MuJoCo {mujoco.__version__}", None
        space = self.env.action_space
        self.low, self.high = np.asarray(space.low, dtype=float), np.asarray(space.high, dtype=float)
        self.cube = "cube" in name
        self.actuators, self.robot = [], {"actuators": []}
        self.reset(0)
        self.control_s = float(getattr(self.raw, "_control_timestep", 0) or getattr(self.raw, "dt", 0.05))

    def reset(self, seed: int) -> None:
        np.random.seed(seed)
        self.seen, self.info = self.env.reset(seed=seed, options={"task_id": seed % 5 + 1})
        self.model, self.data = (self.raw._model, self.raw._data) if self.cube else (self.raw.model, self.raw.data)
        self.total, self.word = 0.0, False
        if self.cube:
            from ogbench.manipspace.oracles.markov.cube_markov import CubeMarkovOracle  # noqa: PLC0415

            self.own = CubeMarkovOracle(env=self.env, min_norm=0.4)
            self.own.reset(self.seen, self.info)

    def expert(self) -> np.ndarray:
        if not self.cube:
            here = self.raw.get_xy()
            to, _ = self.raw.get_oracle_subgoal(here, self.raw.cur_goal_xy)
            way = np.asarray(to) - here
            return way / max(float(np.linalg.norm(way)), 1e-6) if np.linalg.norm(way) > 0.2 else way / 0.2
        goal = self.data.mocap_pos[self.raw._cube_target_mocap_ids[0]]
        turn = self.data.mocap_quat[self.raw._cube_target_mocap_ids[0]]
        yaw = 2 * np.arctan2(turn[3], turn[0])
        told = {**self.info, "privileged/target_block": 0, "privileged/target_block_pos": goal, "privileged/target_block_yaw": np.array([yaw])}
        return np.clip(self.own.select_action(self.seen, told), self.low, self.high)

    def step(self, action: np.ndarray) -> tuple[float, bool]:
        self.seen, reward, ended, _, self.info = self.env.step(np.asarray(action, dtype=np.float32))
        self.total += float(reward)
        self.word = self.word or bool(self.info.get("success"))
        return float(reward), bool(ended) or self.word

    def success(self) -> bool:
        return self.word


class Robosuite(_World):
    """robosuite's task with its default arm controller (operational space, a step of 5 cm a unit). The action here is ``[dx, dy, dz, grip]``;
    the hand's turn is held as it began, turned about the vertical to ``yaw_of``'s nearest side when that body is named."""

    mode, task_scale = "osc_pose", 0.05

    def __init__(self, name: str, options: Mapping[str, Any] | None = None) -> None:
        self.shims = stand_ins(robosuite=True)
        logging.disable(logging.CRITICAL)
        import robosuite  # noqa: PLC0415

        options = dict(options or {})
        self.yaw_of, self.horizon = options.pop("yaw_of", None), int(options.pop("horizon", 500))
        self.make = lambda seed: robosuite.make(name, robots="Panda", has_renderer=False, has_offscreen_renderer=False, use_camera_obs=False,
                                                control_freq=20, horizon=self.horizon, ignore_done=True, seed=seed, **options)
        self.version, self.threshold, self.control_s = f"robosuite {robosuite.__version__}", None, 0.05
        self.low, self.high = -np.ones(4), np.ones(4)
        self.actuators, self.robot, self.env = [], {"actuators": []}, None
        self.reset(0)

    def reset(self, seed: int) -> None:
        self.env = self.make(seed)
        self.env.reset()
        self.model, self.data = self.env.sim.model._model, self.env.sim.data._data
        self.hand = self._id("site", "gripper0_right_grip_site")
        self.turn = self.data.site_xmat[self.hand].reshape(3, 3).copy()
        if self.yaw_of:
            side = self.data.xmat[self._id("body", self.yaw_of)].reshape(3, 3)
            flat = [side[:2, k] / np.linalg.norm(side[:2, k]) for k in range(3) if np.linalg.norm(side[:2, k]) > 0.7][0]
            have = np.arctan2(self.turn[1, 1], self.turn[0, 1])
            off = (np.arctan2(flat[1], flat[0]) - have + np.pi / 4) % (np.pi / 2) - np.pi / 4
            c, s = np.cos(off), np.sin(off)
            self.turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ self.turn
        self.total, self.ever = 0.0, False

    @property
    def target(self) -> np.ndarray:
        return self.data.site_xpos[self.hand]          # its steps are counted from where the hand is

    def step(self, action: np.ndarray) -> tuple[float, bool]:
        have = self.data.site_xmat[self.hand].reshape(3, 3)
        bend = 0.5 * sum(np.cross(have[:, k], self.turn[:, k]) for k in range(3))
        _, reward, _, _ = self.env.step(np.concatenate([action[:3], np.clip(bend / 0.5, -1, 1), action[3:]]))
        self.total += float(reward)
        self.ever = self.ever or bool(self.env._check_success())
        return float(reward), self.ever

    def success(self) -> bool:
        return self.ever
