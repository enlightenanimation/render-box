"""Velocity tracking on rough terrain: the legged_gym task as a Gymnasium environment on MuJoCo. Written, not run."""
import json
import numpy as np, mujoco, gymnasium as gym

CFG = dict(sim_dt=0.005, decimation=4, kp=20.0, kd=0.5, action_scale=0.25, episode_s=20.0,
           cmd=dict(vx=(-1.0, 1.0), vy=(-1.0, 1.0), wz=(-1.0, 1.0), resample_s=10.0),
           push=dict(every_s=15.0, max_vel=1.0), friction=(0.5, 1.25), added_mass=(-1.0, 1.0),
           scales=dict(tracking_lin_vel=1.0, tracking_ang_vel=0.5, lin_vel_z=-2.0, ang_vel_xy=-0.05,
                       torques=-2e-4, action_rate=-0.01, feet_air_time=1.0, collision=-1.0), sigma=0.25)

class LeggedVelocity(gym.Env):
    def __init__(self, scene="scene.xml", terrain="terrain.json", cfg=CFG):
        self.cfg = cfg                                   # scene.xml includes the robot (Menagerie go1.xml) and terrain.xml
        self.m = mujoco.MjModel.from_xml_path(scene); self.d = mujoco.MjData(self.m)
        self.m.opt.timestep = cfg["sim_dt"]
        self.origins = json.load(open(terrain))["origins"]
        self.base = self.m.body("trunk").id              # unverified: body name in the chosen model
        self.feet = [self.m.geom(n).id for n in ("FR", "FL", "RR", "RL")]   # unverified: foot geom names
        self.q0 = self.m.key_qpos[0].copy()              # the model's "home" keyframe
        self.nu = self.m.nu; self.mass0 = self.m.body_mass[self.base]; self.fr0 = self.m.geom_friction.copy()
        self.action_space = gym.spaces.Box(-1, 1, (self.nu,), np.float32)
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (9 + 3 * self.nu,), np.float32)
        self.level = 0

    def reset(self, seed=None, options=None):
        super().reset(seed=seed); r = self.np_random; c = self.cfg
        self.m.geom_friction[:, 0] = self.fr0[:, 0] * r.uniform(*c["friction"])      # randomize the model
        self.m.body_mass[self.base] = self.mass0 + r.uniform(*c["added_mass"])
        o = [x for x in self.origins if x["level"] == self.level][r.integers(4)]
        mujoco.mj_resetData(self.m, self.d); self.d.qpos[:] = self.q0
        self.d.qpos[:2] = o["xy"]; self.d.qpos[2] += o["z"]; self.start = np.array(o["xy"])
        self.d.qpos[7:] += r.uniform(-0.1, 0.1, self.nu)
        mujoco.mj_forward(self.m, self.d)
        self.t = 0; self.prev = np.zeros(self.nu); self.air = np.zeros(4); self._cmd()
        return self._obs(), {}

    def _cmd(self):
        c = self.cfg["cmd"]; r = self.np_random
        self.cmd = np.array([r.uniform(*c["vx"]), r.uniform(*c["vy"]), r.uniform(*c["wz"])])

    def _vel(self):                                      # base linear and angular velocity in the base frame
        R = self.d.xmat[self.base].reshape(3, 3)
        return R.T @ self.d.qvel[:3], self.d.qvel[3:6], R   # free-joint angular velocity is already local

    def _obs(self):
        v, w, R = self._vel()
        return np.concatenate([w, R.T @ [0, 0, -1], self.cmd, self.d.qpos[7:] - self.q0[7:], self.d.qvel[6:], self.prev]).astype(np.float32)

    def step(self, action):
        c = self.cfg; target = self.q0[7:] + c["action_scale"] * np.clip(action, -1, 1); tau2 = 0.0
        if self.t and self.t % int(c["push"]["every_s"] / (c["sim_dt"] * c["decimation"])) == 0:
            self.d.qvel[:2] += self.np_random.uniform(-1, 1, 2) * c["push"]["max_vel"]    # the push
        for _ in range(c["decimation"]):                 # unverified: assumes torque actuators in joint order
            tau = c["kp"] * (target - self.d.qpos[7:]) - c["kd"] * self.d.qvel[6:]
            self.d.ctrl[:] = np.clip(tau, self.m.actuator_ctrlrange[:, 0], self.m.actuator_ctrlrange[:, 1])
            mujoco.mj_step(self.m, self.d); tau2 += float(tau @ tau) / c["decimation"]
        self.t += 1; dt = c["sim_dt"] * c["decimation"]
        if self.t % int(c["cmd"]["resample_s"] / dt) == 0: self._cmd()
        v, w, R = self._vel(); s = c["scales"]
        touch = np.zeros(4, bool); hit = False
        for k in range(self.d.ncon):
            con = self.d.contact[k]; g = {con.geom1, con.geom2}
            for i, f in enumerate(self.feet): touch[i] |= f in g
            hit |= any(self.m.geom_bodyid[x] == self.base for x in g)   # base touches anything: fall
        first = touch & (self.air > 0); self.air = np.where(touch, 0.0, self.air + dt)
        terms = dict(tracking_lin_vel=np.exp(-np.sum((self.cmd[:2] - v[:2]) ** 2) / c["sigma"]),
                     tracking_ang_vel=np.exp(-(self.cmd[2] - w[2]) ** 2 / c["sigma"]),
                     lin_vel_z=v[2] ** 2, ang_vel_xy=float(w[:2] @ w[:2]), torques=tau2,
                     action_rate=float(np.sum((action - self.prev) ** 2)),
                     feet_air_time=float(np.sum((self.air - 0.5) * first)) * (np.linalg.norm(self.cmd[:2]) > 0.1),
                     collision=float(hit))
        reward = dt * sum(s[k] * terms[k] for k in s); self.prev = np.asarray(action, float)
        terminated = bool(hit or R[2, 2] < 0.0); truncated = self.t * dt >= c["episode_s"]
        info = dict(terms=terms, track_err=float(np.linalg.norm(self.cmd[:2] - v[:2])),
                    walked=float(np.linalg.norm(self.d.qpos[:2] - self.start)), fell=terminated)
        return self._obs(), float(reward), terminated, truncated, info
