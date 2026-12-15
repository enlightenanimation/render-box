"""Writes input_script.json for the catch game: a run that reaches the goal for the given seed.

Run with sandbox.run (runtime python, entry make_script.py, argv: seed). It replays the game's own
rules in Python so the script is computed, not guessed. Keep the constants equal to index.html.
"""
import json

W, H, DT, GOAL = 320, 180, 1 / 60, 3
seed = 1  # the page uses this fixed seed for its own generator; keep equal to index.html


def mulberry32(a):
    a &= 0xFFFFFFFF

    def imul(x, y):
        return (x * y) & 0xFFFFFFFF

    def nxt():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = imul(a ^ (a >> 15), 1 | a)
        t = ((t + imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    return nxt


rand = mulberry32(seed)
paddle, score, tick = W / 2, 0, 0
dot_x, dot_y = 40 + rand() * (W - 80), -10.0
held, steps = None, []
while score < GOAL and tick < 60 * 60:
    tick += 1
    want = "right" if dot_x > paddle + 4 else "left" if dot_x < paddle - 4 else None   # steer under the dot
    if want != held:
        if held:
            steps.append({"tick": tick, "action": held, "down": False})
        if want:
            steps.append({"tick": tick, "action": want, "down": True})
        held = want
    paddle += ((1 if held == "right" else 0) - (1 if held == "left" else 0)) * 140 * DT
    paddle = max(20, min(W - 20, paddle))
    dot_y += 70 * DT
    if dot_y >= H - 14:
        if abs(dot_x - paddle) <= 22:
            score += 1
        dot_x, dot_y = 40 + rand() * (W - 80), -10.0
# studio.input_script.v1, as the live interactive.play row describes it (read 13 Dec).
inputs = [{"tick": st["tick"], "action": st["action"], "down": st["down"]} for st in steps]
script = {"fps": 60, "ticks": tick + 30, "stall_ticks": 240, "hold_ticks": 12, "inputs": inputs,
          "milestones": [{"name": "three_caught", "key": "score", "at_least": GOAL}], "goal": "three_caught",
          "assertions": [{"tick": tick, "key": "score", "equals": GOAL}, {"tick": tick, "key": "missed", "equals": 0}],
          "checkpoints": [{"tick": 1, "name": "start"}, {"tick": tick // 2, "name": "middle"}, {"tick": tick, "name": "goal"}],
          "viewport": [640, 360]}
with open("input_script.json", "w") as fh:
    json.dump(script, fh, indent=1)
