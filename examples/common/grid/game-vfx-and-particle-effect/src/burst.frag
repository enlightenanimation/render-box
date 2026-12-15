// glsl.render: shader src/burst.frag, width 512, height 512, fps 30, seconds 1.
// A hit burst on black (additive): core flash, expanding ring, 12 sparks. Shadertoy style, one pass, no textures.
const float LIFE = 1.0;            // seconds: equals the call's `seconds`
const float SPARKS = 12.0;
const float TAU = 6.28318530718;
const vec3 HOT = vec3(1.0, 0.95, 0.7), MID = vec3(1.0, 0.55, 0.1);

float hash(float n) { return fract(sin(n * 127.1) * 43758.5453); }

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;      // -0.5..0.5, square
    float t = clamp(iTime / LIFE, 0.0, 1.0);
    float r = length(uv), a = atan(uv.y, uv.x);
    float grow = 1.0 - pow(1.0 - t, 3.0);                               // fast out, slow settle
    float fade = (1.0 - t) * (1.0 - t) * step(0.001, t);                // black at t = 0 and t = 1

    float core = smoothstep(0.10, 0.0, r) * smoothstep(0.0, 0.07, t) * smoothstep(0.35, 0.12, t);
    float ringR = 0.06 + 0.36 * grow;
    float ring = smoothstep(0.02, 0.0, abs(r - ringR)) * fade;

    float k = floor((a / TAU + 0.5) * SPARKS);                          // which of the 12 wedges
    float centre = (k + 0.5) / SPARKS * TAU - TAU * 0.5;
    float reach = (0.18 + 0.24 * hash(k)) * grow;                       // each spark has its own length
    float along = smoothstep(reach, reach - 0.08, r) * smoothstep(reach - 0.16, reach - 0.08, r);
    float across = smoothstep(0.012, 0.0, abs(sin(a - centre)) * r);
    float sparks = along * across * fade;

    vec3 col = HOT * core + MID * ring + mix(MID, HOT, 0.5) * sparks;
    fragColor = vec4(col, 1.0);
}
