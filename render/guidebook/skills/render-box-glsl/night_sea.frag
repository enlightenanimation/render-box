// Night sea under a moon, in Shadertoy form for glsl.render: sky (far), horizon haze (mid), water (near).
// Loops every LOOP seconds: every moving term turns a whole number of times per loop.
// Add "#define DEBUG_NAN" as the first line for the NaN check: white where a value is NaN or infinite.
const float LOOP = 8.0;
const float T0 = 0.0;          // stills: glsl.render's still is t = 0, so a still at 3 s is a copy with T0 = 3.0
const float TAU = 6.2831853;
const float HORIZON = 0.42;    // share of the frame height, from the bottom

float hash21(vec2 p) {         // integer-lattice hash: a star cell keeps its value on every frame
  uvec2 q = uvec2(ivec2(floor(p))) * uvec2(1597334673u, 3812015801u);
  uint n = (q.x ^ q.y) * 1597334673u;
  return float(n) / 4294967295.0;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
  float t = iTime + T0;
  float ph = TAU * t / LOOP;                        // one turn per loop
  vec2 uv = fragCoord / iResolution.xy;             // 0..1, y up
  vec3 col;
  if (uv.y > HORIZON) {                             // far: sky, stars, moon
    float h = (uv.y - HORIZON) / (1.0 - HORIZON);
    col = mix(vec3(0.10, 0.13, 0.22), vec3(0.02, 0.03, 0.08), h);
    float s = hash21(fragCoord / 3.0);
    col += step(0.9985, s) * (0.6 + 0.4 * sin(2.0 * ph + s * TAU)) * vec3(0.90, 0.90, 1.00);
    float d = length((fragCoord - vec2(0.68, 0.74) * iResolution.xy) / iResolution.y);
    col += (1.0 - smoothstep(0.055, 0.060, d)) * vec3(0.95, 0.92, 0.80) + exp(-9.0 * d) * 0.18 * vec3(0.90, 0.85, 0.70);
  } else {                                          // near: water; rows near the horizon are far away
    float depth = (HORIZON - uv.y) / HORIZON;      // 0 at the horizon, 1 at the bottom edge
    float z = 1.0 / max(depth, 0.02);               // guarded: never divide by zero
    float w = 0.5 * sin(3.0 * z - 3.0 * ph) + 0.25 * sin(7.3 * z + 9.0 * uv.x - 5.0 * ph);
    col = mix(vec3(0.05, 0.07, 0.12), vec3(0.01, 0.015, 0.03), depth);
    float a = (uv.x - 0.68) * (6.0 + 10.0 * depth); // squared by multiplying: pow() of a negative base is undefined
    col += exp(-a * a) * smoothstep(0.2, 0.75, w) * (1.0 - 0.6 * depth) * vec3(0.90, 0.85, 0.70);
  }
  col = mix(col, vec3(0.16, 0.18, 0.24), 0.6 * exp(-40.0 * abs(uv.y - HORIZON)));   // mid: horizon haze
#ifdef DEBUG_NAN
  fragColor = vec4(vec3((any(isnan(col)) || any(isinf(col))) ? 1.0 : 0.0), 1.0);
  return;
#endif
  fragColor = vec4(col, 1.0);
}
