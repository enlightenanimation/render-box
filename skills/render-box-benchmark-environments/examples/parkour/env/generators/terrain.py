"""Write a legged_gym-style terrain grid as a MuJoCo height field. Run in sandbox.run. Written, not run."""
import json, sys
import numpy as np
from PIL import Image

ROWS, COLS, TILE_M, RES = 5, 4, 8.0, 0.05      # difficulty levels x terrain kinds, tile edge, metres a cell
MAX_H = 1.5                                    # height the PNG's white maps to (hfield size z)
n = int(TILE_M / RES)

def slope(d, rng):                              # pyramid slope, up to 0.4 rise over run
    g = np.minimum.outer(np.minimum(np.arange(n), n - 1 - np.arange(n)), np.minimum(np.arange(n), n - 1 - np.arange(n)))
    return g * RES * 0.4 * d
def rough(d, rng):                              # uniform noise, up to +-5 cm, on a slope
    return slope(d * 0.5, rng) + rng.uniform(-0.05, 0.05, (n, n)) * d
def stairs(d, rng):                             # pyramid stairs, step 5 to 23 cm, tread 31 cm
    ring = np.minimum.outer(np.minimum(np.arange(n), n - 1 - np.arange(n)), np.minimum(np.arange(n), n - 1 - np.arange(n)))
    return np.floor(ring * RES / 0.31) * (0.05 + 0.18 * d)
def stones(d, rng):                             # stepping stones over a 20 cm pit
    h = np.full((n, n), -0.2); s = int((1.5 - d) / RES / 2); gap = int((0.05 + 0.15 * d) / RES)
    for i in range(0, n, s + gap):
        for j in range(0, n, s + gap): h[i:i + s, j:j + s] = 0.0
    return h + 0.2
KINDS = [slope, rough, stairs, stones]

def main(seed, out):
    rng = np.random.default_rng(seed)
    field = np.zeros((ROWS * n, COLS * n)); origins = []
    for r in range(ROWS):
        for c in range(COLS):
            t = KINDS[c]((r + 1) / ROWS, rng)
            c0 = n // 2 - 10; t[c0:c0 + 20, c0:c0 + 20] = t[n // 2, n // 2]    # 1 m flat start pad
            field[r * n:(r + 1) * n, c * n:(c + 1) * n] = t
            origins.append({"level": r, "kind": KINDS[c].__name__,
                            "xy": [(c + 0.5) * TILE_M - COLS * TILE_M / 2, (r + 0.5) * TILE_M - ROWS * TILE_M / 2],
                            "z": float(t[n // 2, n // 2])})
    field = np.clip(field, 0, MAX_H)
    Image.fromarray((field / MAX_H * 65535).astype(np.uint16)).save(f"{out}/terrain.png")   # unverified: MuJoCo reads 16-bit PNG
    xml = f"""<mujoco model="terrain">
  <asset><hfield name="terrain" file="terrain.png" size="{COLS*TILE_M/2} {ROWS*TILE_M/2} {MAX_H} 0.1"/></asset>
</mujoco>"""                                   # the asset only: scene.xml places the geom named terrain on it; unverified: PNG row order against MuJoCo's y axis
    open(f"{out}/terrain.xml", "w").write(xml)
    json.dump({"seed": seed, "origins": origins}, open(f"{out}/terrain.json", "w"))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0, sys.argv[2] if len(sys.argv) > 2 else "out")
