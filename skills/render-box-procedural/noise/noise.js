// The same seeded value-noise fBm as noise.py (the reference) and noise.glsl. Load it as a plain script; it defines
// window.Noise (or module.exports under Node). Every number is a pure function of (x, y, seed, octaves).
(function (root) {
  const pcg = (v) => {                       // PCG hash (Jarzynski and Olano 2020), uint32 in and out
    const state = (Math.imul(v >>> 0, 747796405) + 2891336453) >>> 0;
    const word = Math.imul(((state >>> ((state >>> 28) + 4)) ^ state) >>> 0, 277803737) >>> 0;
    return ((word >>> 22) ^ word) >>> 0;
  };
  const lattice = (ix, iy, seed) => pcg(((ix >>> 0) + pcg(((iy >>> 0) + pcg(seed >>> 0)) >>> 0)) >>> 0) / 4294967296;
  const f32 = Math.fround;                   // match the float32 maths of the shader and the reference
  const quintic = (f) => f32(f * f * f * f32(f * f32(f * 6 - 15) + 10));
  const valueNoise = (x, y, seed) => {
    x = f32(x); y = f32(y);
    const x0 = Math.floor(x), y0 = Math.floor(y);
    const ux = quintic(f32(x - x0)), uy = quintic(f32(y - y0));
    const a = lattice(x0, y0, seed), b = lattice(x0 + 1, y0, seed);
    const c = lattice(x0, y0 + 1, seed), d = lattice(x0 + 1, y0 + 1, seed);
    const top = a + (b - a) * ux, bottom = c + (d - c) * ux;
    return top + (bottom - top) * uy;
  };
  const fbm = (x, y, seed, octaves = 5, lacunarity = 2, gain = 0.5) => {
    let total = 0, amp = 1, norm = 0, freq = 1;
    for (let o = 0; o < octaves; o++) {
      total += amp * valueNoise(f32(x * freq), f32(y * freq), seed + o);
      norm += amp; amp *= gain; freq *= lacunarity;
    }
    return total / norm;
  };
  const api = { pcg, lattice, valueNoise, fbm };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Noise = api;
})(typeof window !== "undefined" ? window : globalThis);
