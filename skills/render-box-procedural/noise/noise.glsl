#version 300 es
// The same seeded value-noise fBm as noise.py (the reference) and noise.js, as a plain fragment shader for
// glsl.render: {"shader": "noise.glsl", "still": true, "width": 512, "height": 512}. It writes the height as grey,
// row 0 at the bottom (gl_FragCoord), so compare it with: noise.py --origin bottom --size 512 512 --scale 0.01.
// glsl.render takes no uniforms of yours: the seed and parameters are constants here; send one file per seed.
precision highp float;
precision highp int;
out vec4 outColor;

const uint SEED = 7u;
const float SCALE = 0.01;
const int OCTAVES = 5;

uint pcg(uint v) {                          // PCG hash (Jarzynski and Olano 2020)
  uint state = v * 747796405u + 2891336453u;
  uint word = ((state >> ((state >> 28u) + 4u)) ^ state) * 277803737u;
  return (word >> 22u) ^ word;
}

float lattice(int ix, int iy, uint seed) {   // uint(int) keeps the bit pattern, as >>> 0 does in JS
  return float(pcg(uint(ix) + pcg(uint(iy) + pcg(seed)))) / 4294967296.0;
}

float valueNoise(vec2 p, uint seed) {
  vec2 i = floor(p);
  vec2 f = p - i;
  vec2 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  int ix = int(i.x), iy = int(i.y);
  float a = lattice(ix, iy, seed), b = lattice(ix + 1, iy, seed);
  float c = lattice(ix, iy + 1, seed), d = lattice(ix + 1, iy + 1, seed);
  float top = a + (b - a) * u.x, bottom = c + (d - c) * u.x;
  return top + (bottom - top) * u.y;
}

float fbm(vec2 p, uint seed) {
  float total = 0.0, amp = 1.0, norm = 0.0, freq = 1.0;
  for (int o = 0; o < OCTAVES; o++) {
    total += amp * valueNoise(p * freq, seed + uint(o));
    norm += amp; amp *= 0.5; freq *= 2.0;
  }
  return total / norm;
}

void main() {
  float h = fbm(gl_FragCoord.xy * SCALE, SEED);
  outColor = vec4(vec3(h), 1.0);
}
