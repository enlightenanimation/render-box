// glsl.render: shader loop.frag, width 1080, height 1080, fps 30, seconds 6.
// A domain-warped noise field that loops exactly: time enters only as a point on a circle,
// so frame 180 (one past the last) equals frame 0 by construction.
// GLSL ES 3.0, Shadertoy style (mainImage, iTime, iResolution). One pass, no textures.
const float LOOP = 6.0;          // seconds: must equal the call's `seconds`
const float SEED = 1.0;          // change for a new piece; record it beside the output
const float TAU = 6.28318530718;

// Cosine palette (a + b * cos(TAU * (c * t + d))): four constants define the whole colour range.
vec3 palette(float t) {
    vec3 a = vec3(0.55, 0.50, 0.52), b = vec3(0.45, 0.40, 0.38);
    vec3 c = vec3(1.00, 1.00, 1.00), d = vec3(0.00, 0.12, 0.25);
    return a + b * cos(TAU * (c * t + d));
}
// Hash and value noise in 4D, so two of the four axes can carry the time circle.
float hash(vec4 p) {
    p = fract(p * vec4(0.1031, 0.1030, 0.0973, 0.1099) + SEED * 0.013);
    p += dot(p, p.wzxy + 33.33);
    return fract((p.x + p.y) * (p.z + p.w));
}
float noise(vec4 p) {
    vec4 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    float r = 0.0;
    for (int k = 0; k < 16; k++) {                       // the 16 corners of a 4D cell
        vec4 o = vec4(float(k & 1), float((k >> 1) & 1), float((k >> 2) & 1), float((k >> 3) & 1));
        vec4 w = mix(1.0 - f, f, o);
        r += hash(i + o) * w.x * w.y * w.z * w.w;
    }
    return r;
}
float fbm(vec4 p) {
    float v = 0.0, amp = 0.5;
    for (int k = 0; k < 4; k++) { v += amp * noise(p); p *= 2.0; amp *= 0.5; }
    return v;
}
void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;      // centred, square units
    float ang = TAU * iTime / LOOP;                                     // the only use of time
    vec2 circ = 0.6 * vec2(cos(ang), sin(ang));                         // radius sets how much it moves
    // Warp the domain twice; every lookup shares the same time circle, so the whole field loops.
    vec2 q = vec2(fbm(vec4(uv * 2.0, circ)), fbm(vec4(uv * 2.0 + 5.2, circ)));
    vec2 r = vec2(fbm(vec4(uv * 2.0 + 3.0 * q + 1.7, circ)), fbm(vec4(uv * 2.0 + 3.0 * q + 9.2, circ)));
    float v = fbm(vec4(uv * 2.0 + 3.0 * r, circ));
    vec3 col = palette(v + 0.35 * length(q));
    col *= 1.0 - 0.35 * dot(uv, uv);                                    // soft vignette
    fragColor = vec4(col, 1.0);
}
// unverified: iTime at frame n is assumed to be n / fps exactly; if the renderer offsets time by
// half a frame the loop still closes, because only the period matters.
