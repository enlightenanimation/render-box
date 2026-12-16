// First test for "Glitch, CRT and Y2K screen": a test card seen through a CRT.
// Runs as the `shader` input of glsl.render: one fragment shader, no buffers, no textures.
// Shadertoy-style entry point and uniforms (mainImage with iTime, iResolution, iFrame: confirmed in the operation's row; GLSL ES 3.0).
// Order matters: signal faults first, then tube faults, then glow. Written, not run.

const float CURVE = 0.08;      // barrel curve (setting under test)
const float SHIFT_PX = 2.0;    // red/blue offset in pixels (setting under test)
const float ROWS = 240.0;      // scan-line rows (setting under test)

// Repeatable noise from the pixel and the frame number, never from the clock.
float hash(vec2 p, float f) {
    return fract(sin(dot(p + f * 0.37, vec2(127.1, 311.7))) * 43758.5453);
}

// The picture under the effect: colour bars, a grey ramp and a moving white bar.
vec3 card(vec2 uv, float t) {
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) return vec3(0.0);
    vec3 c;
    if (uv.y > 0.35) {
        float i = floor(uv.x * 7.0);
        c = vec3(mod(i, 2.0), step(3.5, 6.0 - i) , mod(floor(i / 2.0), 2.0));
        c = mix(vec3(0.75), c, 0.9);
    } else {
        c = vec3(uv.x);
    }
    float bar = smoothstep(0.02, 0.0, abs(uv.x - fract(t * 0.5)));
    return clamp(c + bar, 0.0, 1.0);
}

// Barrel distortion about the screen centre.
vec2 curve(vec2 uv) {
    vec2 c = uv * 2.0 - 1.0;
    c *= 1.0 + CURVE * dot(c, c);
    return c * 0.5 + 0.5;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 res = iResolution.xy;
    vec2 uv = curve(fragCoord / res);
    float t = iTime;
    float f = float(iFrame);

    // 1. Signal: channels slide apart, plus a little line jitter and noise.
    float jitter = (hash(vec2(0.0, floor(uv.y * ROWS)), f) - 0.5) * 0.002;
    vec2 off = vec2(SHIFT_PX / res.x, 0.0);
    vec3 col;
    col.r = card(uv + off + vec2(jitter, 0.0), t).r;
    col.g = card(uv + vec2(jitter, 0.0), t).g;
    col.b = card(uv - off + vec2(jitter, 0.0), t).b;
    col += (hash(fragCoord, f) - 0.5) * 0.06;

    // 2. Tube: scan lines sized to whole output pixels, then an RGB stripe mask.
    float linePx = max(2.0, floor(res.y / ROWS));
    float scan = 0.75 + 0.25 * step(1.0, mod(fragCoord.y, linePx));
    float m = mod(fragCoord.x, 3.0);
    vec3 mask = vec3(m < 1.0 ? 1.0 : 0.8, (m >= 1.0 && m < 2.0) ? 1.0 : 0.8, m >= 2.0 ? 1.0 : 0.8);
    col *= scan * mask;

    // 3. Glass: vignette, and black outside the curved picture.
    vec2 v = uv * (1.0 - uv);
    col *= pow(clamp(v.x * v.y * 16.0, 0.0, 1.0), 0.25);
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) col = vec3(0.0);

    // A real glow needs a blur pass, which one shader cannot do; lift bright areas instead.
    col += 0.08 * smoothstep(0.6, 1.0, col);

    fragColor = vec4(pow(clamp(col, 0.0, 1.0), vec3(1.0 / 1.1)), 1.0);
}
