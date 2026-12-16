// Pen-and-ink, first test: a lit sphere drawn as two-value hatching with a contour ring.
// Runs with glsl.render {shader: "hatch.frag", width: 512, height: 512, still: true}.
// Shadertoy-style entry (mainImage, iResolution), GLSL ES 3.0, as glsl.render describes.

const float SPACING = 8.0;      // hatch pitch in pixels (the second check changes this to 16.0)
const vec3 PAPER = vec3(0.96, 0.94, 0.88);
const vec3 INK = vec3(0.08, 0.07, 0.07);

// One family of parallel lines at angle a; width grows as tone falls.
float hatch(vec2 px, float a, float tone, float threshold) {
    if (tone > threshold) return 0.0;                 // this family only appears in darker areas
    float coord = px.x * cos(a) + px.y * sin(a);
    float phase = abs(fract(coord / SPACING) - 0.5) * SPACING;   // distance to line centre, px
    float width = mix(0.6, 2.2, clamp((threshold - tone) / threshold, 0.0, 1.0));
    return 1.0 - smoothstep(width - 0.5, width + 0.5, phase);
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;   // centred, height = 1
    float r = length(uv) / 0.38;                                     // sphere radius 0.38

    float ink = 0.0;
    if (r < 1.0) {
        // Analytic sphere normal and a simple lambert tone.
        vec3 n = vec3(uv / 0.38, sqrt(1.0 - r * r));
        vec3 l = normalize(vec3(-0.5, 0.6, 0.6));
        float tone = clamp(dot(n, l), 0.0, 1.0);
        // Three hatch directions switch on at falling tone: 0.70, 0.45, 0.20.
        ink = max(ink, hatch(fragCoord, radians(35.0), tone, 0.70));
        ink = max(ink, hatch(fragCoord, radians(95.0), tone, 0.45));
        ink = max(ink, hatch(fragCoord, radians(155.0), tone, 0.20));
    } else {
        // Cast shadow: an ellipse of single-direction hatching under the sphere.
        vec2 s = (uv - vec2(0.16, -0.40)) / vec2(0.42, 0.07);
        if (dot(s, s) < 1.0) ink = hatch(fragCoord, radians(35.0), 0.3, 0.70);
    }
    // Contour: a 2 px ring at the silhouette.
    float edge = abs(length(uv) - 0.38) * iResolution.y;
    ink = max(ink, 1.0 - smoothstep(1.0, 2.0, edge));

    fragColor = vec4(mix(PAPER, INK, ink), 1.0);
}
