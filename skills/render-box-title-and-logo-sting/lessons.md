# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Compare the hold frame with the supplied logo using `measure.visual` and refuse a mismatch. Otherwise: the final frame is not quite the client's logo.
- Land by 60% of the length and hold at least one second. Otherwise: build-up that eats the whole length. Source: https://videohive.net/category/after-effects-project-files/logo-stings
- Flatten the logo to plain filled paths first. Otherwise: animating an SVG full of strokes, transforms and clip paths. Source: https://github.com/googlefonts/picosvg
- Key the effect off entirely by the landing. Otherwise: glitch or grain still on the hold frame. Source: https://www.youtube.com/watch?v=bbv9ILqdC4k
- Place the transient on the landing frame; a frame late reads as a mistake. Otherwise: the sound hit lands off the move.
- End on a readable version or a flat overlay. Otherwise: glass or heavy 3D that hides the shape. Source: https://www.youtube.com/watch?v=Czh7wbRtv2Y

## Common failures and their fixes

- The mark is redrawn, stretched or recoloured. Fix: animate the real paths and compare the hold frame with the reference.
- No hold, or the hold has drifting motion. Fix: at least 1 second with every transform at rest.
- Motion fights the sound: the hit lands before or after the move. Fix: place the transient on the landing frame from `plan.json`.
- Too many ideas in 5 seconds. Fix: one idea and one accent.
- Alpha version with a fringe of ground colour. Fix: capture on a transparent page and export straight alpha; check the edge pixels.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From nexu-io/open-design, plugins/_official/examples/frame-logo-outro/SKILL.md (Apache-2.0).**
- Canvas 1920x1080 on a near-black or brand-dark ground with a faint radial vignette so the centre is brighter.
- Entrance: each part slides in from about 100 px in a different direction, scale 1.4 to 1.0, opacity 0 to 1, staggered 80 ms; whole entrance 1.2 s.
- After assembly: a glow bloom (about 24 px in the accent at low alpha) and one shimmer sweep across the mark through a mask, about 500 ms. Then the tagline and a small two-line footer at about 11 px, upper case, 0.16em tracking, 40% opacity.
- Starting palettes: indigo `#7c5cff` on `#08090c`; amber `#ffb547` on `#0e0a08`; mint `#5fb38a` on `#0a1410`; a light editorial one, `#0a0a0b` on `#f1efea`, where glow becomes shadow.
- Agent loop: **define the look** (palette choice), **write source**. The source's free-running CSS delays do not carry over: hang the same beats on a seekable timeline, and use the real brand mark, not invented blocks.

**From vibe-motion/skills, pixel2motion/SKILL.md (no licence stated: studied, nothing copied).**
- Raster logo to motion in two stages. First rebuild the logo as clean SVG from simple geometry; tracing (`svg.trace`) is the fallback for irregular silhouettes, and a trace is a starting mask, not the deliverable.
- Fit by iterations: render the SVG (`svg.render`), overlay it on the source, and record per iteration the overlap score and the pixels present in only one of the two.
- Structure for motion: one element or group per semantic part with stable ids (mark, wordmark, each letter, dot, swoosh); animation targets ids. A wordmark that will stagger needs one element per letter; strokes that draw on get `pathLength="1"`.
- Final frame contract: the last captured frame equals the verified static logo, and a static view of the page equals the end of the animation.
- Pitfalls: CSS keyframes need fill-mode both or forwards or time-addressed capture is unreliable; an easing given through a CSS variable inside keyframes silently becomes linear in Chromium, so write easings literally.
- Agent loop: **define the look** (every later parameter traces back to the brief), **judge and compare**: fit stills and the final `web.capture` frame against the static mark with `measure.visual`.
- A wordmark made from a font through opentype.js uses the font's advances and kerning, but a browser may apply OpenType features it does not (contextual alternates, some ligatures), so the drawn letters can differ from the same text set live. Prove the path line against a live text snapshot of the same font and size before animating its points. Source: opentype.js README and API.
- Line art drawn on as strokes reveals in path order: order it with vpype (linesort) first, so the pen does not jump across the logo. (Source: vpype's documentation, 14 Dec 2026; not yet run here.)
- Keep a distance-field font's screen pixel range at or above 1 (drawn size over field size times pxrange). Otherwise: edges alias and thin strokes vanish as the type shrinks. Source: msdfgen README, shader section; font.msdf's draw-back report.
