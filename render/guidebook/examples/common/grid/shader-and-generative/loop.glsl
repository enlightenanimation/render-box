// Shader and generative first test: domain-warped value noise through a cosine palette,
// looping exactly every LOOP seconds. One fragment shader, no textures, no buffers.
// Shadertoy-style entry (mainImage with iTime and iResolution), as glsl.render accepts.

const float LOOP = 2.0;          // seconds; every time term completes whole cycles in this length
const float SEED = 1.0;          // change for a different picture; written here so it can be redrawn

// Cosine palette: a + b * cos(2 pi (c t + d)), four constants.
vec3 palette(float t) {
    vec3 a = vec3(0.50, 0.50, 0.52);
    vec3 b = vec3(0.45, 0.40, 0.38);
    vec3 c = vec3(1.00, 1.00, 1.00);
    vec3 d = vec3(0.00, 0.18, 0.42);
    return a + b * cos(6.28318 * (c * t + d));
}

float hash(vec2 p) {
    p = fract(p * vec2(123.34, 456.21) + SEED);
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

// Value noise with smooth interpolation; built in the file because there are no texture lookups.
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

// Three octaves: a large form, a medium rhythm, a fine texture.
float fbm(vec2 p) {
    float v = 0.0, amp = 0.5;
    for (int k = 0; k < 3; k++) {
        v += amp * noise(p);
        p = p * 2.03 + 17.0;
        amp *= 0.5;
    }
    return v;
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;
    // Time goes round a circle in noise space, never along a line, so frame LOOP equals frame 0.
    float T = 6.28318 * iTime / LOOP;
    vec2 orbit = 0.35 * vec2(cos(T), sin(T));

    vec2 p = uv * 2.2;
    // Two rounds of domain warping.
    p += 0.5 * vec2(fbm(p + orbit), fbm(p - orbit + 5.2));
    p += 0.3 * vec2(fbm(p * 1.7 - orbit.yx), fbm(p * 1.7 + orbit.yx + 2.8));
    float n = fbm(p);

    vec3 col = palette(n + 0.15 * sin(T));          // one whole cycle of palette drift per loop
    col *= 1.0 - 0.18 * dot(uv, uv);                // vignette, about 15% at the corners
    // Grain 3%, keyed to the pixel and to the loop phase so it also loops.
    float g = hash(fragCoord + floor(mod(iTime, LOOP) * 30.0));
    col += 0.03 * (g - 0.5);
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
