"""An equivalent of MetaDrive's default single-agent task on a fixed road, as a Gymnasium environment.
Kinematic bicycle on a lane-following centreline; no traffic, no Panda3D. Reward and end rules follow
metadrive/envs/metadrive_env.py's default config. Written, not run."""
import json
from pathlib import Path

import gymnasium as gym
import numpy as np

CFG = dict(success_reward=10.0, out_of_road_penalty=5.0, driving_reward=1.0, speed_reward=0.1, horizon=1000)
DT, WHEELBASE, MAX_STEER, MAX_ACC, MAX_SPEED = 0.1, 2.5, 0.7, 4.0, 80 / 3.6     # unverified: the vehicle's limits


def centreline(blocks, ds=0.5):
    """Polyline [n, 2] of the reference line (left edge of the drivable lanes) and its headings."""
    p, yaw, pts, yaws = np.zeros(2), 0.0, [np.zeros(2)], [0.0]
    for b in blocks:
        n = int((b["length"] if b["type"] == "straight" else b["radius"] * np.deg2rad(b["angle_deg"])) / ds)
        k = 0.0 if b["type"] == "straight" else (1 if b["turn"] == "left" else -1) / b["radius"]
        for _ in range(n):
            yaw += k * ds
            p = p + ds * np.array([np.cos(yaw), np.sin(yaw)])
            pts.append(p)
            yaws.append(yaw)
    return np.array(pts), np.array(yaws)


class Drive(gym.Env):
    def __init__(self, map_path=Path(__file__).parent / "map.json"):
        m = json.loads(Path(map_path).read_text())
        self.lw, self.lanes = m["lane_width"], m["lanes"]
        self.line, self.yaws = centreline(m["blocks"])
        self.s = np.arange(len(self.line)) * 0.5
        self.action_space = gym.spaces.Box(-1, 1, (2,), np.float32)             # steering, throttle or brake
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (3 + 2 * 10,), np.float32)

    def _frenet(self):
        i = int(np.argmin(np.linalg.norm(self.line - self.p, axis=1)))
        t = np.array([np.cos(self.yaws[i]), np.sin(self.yaws[i])])
        d = self.p - self.line[i]
        lateral = float(t[0] * d[1] - t[1] * d[0])                    # left of the line is positive (NumPy 2 refuses a 2-D cross)
        return i, self.s[i], lateral

    def _obs(self):
        i, _, lat = self._frenet()
        c, s = np.cos(-self.yaw), np.sin(-self.yaw)
        ahead = self.line[np.minimum(i + 10 * np.arange(1, 11), len(self.line) - 1)] - self.p
        local = ahead @ np.array([[c, s], [-s, c]])                            # ours: the original gives lidar and navigation
        err = (self.yaws[i] - self.yaw + np.pi) % (2 * np.pi) - np.pi
        return np.concatenate([[lat / (self.lw * self.lanes), err, self.v / MAX_SPEED], local.ravel() / 50]).astype(np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        lane = int(self.np_random.integers(self.lanes))                        # random_spawn_lane_index
        self.p = np.array([5.0, -(lane + 0.5) * self.lw])                      # lanes lie to the right of the line
        self.yaw, self.v, self.t = 0.0, 0.0, 0
        self.last_s = self._frenet()[1]
        return self._obs(), {}

    def step(self, action):
        steer, throttle = np.clip(action, -1, 1)
        self.v = float(np.clip(self.v + MAX_ACC * throttle * DT, 0, MAX_SPEED))
        self.yaw += self.v / WHEELBASE * np.tan(MAX_STEER * steer) * DT
        self.p = self.p + self.v * DT * np.array([np.cos(self.yaw), np.sin(self.yaw)])
        self.t += 1
        i, s, lat = self._frenet()
        on_road = -self.lanes * self.lw <= lat <= 0.0
        arrived = bool(s >= self.s[-1] - 5.0 and on_road)
        reward = CFG["driving_reward"] * (s - self.last_s) + CFG["speed_reward"] * self.v / MAX_SPEED
        self.last_s = s
        if arrived:
            reward = CFG["success_reward"]
        elif not on_road:
            reward = -CFG["out_of_road_penalty"]
        info = {"arrive_dest": arrived, "out_of_road": not on_road, "route_completion": float(s / self.s[-1])}
        return self._obs(), float(reward), arrived or not on_road, self.t >= CFG["horizon"], info
