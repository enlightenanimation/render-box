"""Scripted policy: push the point straight at the goal (it does not plan around walls)."""
import numpy as np


def act(obs, step):
    return np.clip(4.0 * (obs["desired_goal"] - obs["achieved_goal"]) - 1.0 * obs["velocity"], -1.0, 1.0)
