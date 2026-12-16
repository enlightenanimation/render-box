# Worked source: Channel and broadcast package, smallest useful version

Written, not run. One lower third from the kit: line, name, role and plate; 6 seconds at 1920x1080. The other pieces (opener, transition, end screen) reuse `kit.js` and the same reversed-entrance rule.

World files: `index.html`, `kit.js`, `timeline.js` (a copy of `../timeline.js`), `fonts/Inter.woff2`, and a `layout.json` written after step 1.

Calls in order:
1. `web.snapshot`, items `{at: 0.6}`, `{at: 3}`, `{at: 5.8}`, once with the longest name and once with the shortest (two calls started together, each with its own `kit.js`).
2. `measure.layout` on a `layout.json` holding the name and role boxes at t = 3 for the longest name, with `safe_margin: 0.05` and `expect` both strings.
3. `web.capture` with `fps: 30` for a preview MP4 over the page's transparent (black in H.264) background.
4. For delivery with transparency: `web.snapshot` items at every frame time (180 items at 30 fps, sent in calls of 64) to get PNG frames.

The three checks: the longest name sits inside the safe area with nothing clipped (`measure.layout`); frame 0 and the last frame are empty (a `sandbox.run` that tests the PNGs for any non-transparent pixel); the exit mirrors the entrance (frame at 0.2 + x equals frame at 6.0 - x * 0.5 / 0.8 within SSIM 0.98, `measure.visual`).

Unverified:
- Whether `web.snapshot` keeps the page's transparent background in its PNG. If it does not, alpha needs the two-capture matte route another thread noted (graphic and white-on-black matte, joined with `ffmpeg.run`).
- The `web.snapshot` row gives no limit on items in one call and does not say whether the PNG keeps transparency; both stay open after reading it.
- The text width is measured in the browser, so `layout.json` must be filled from a first snapshot run; no exporter writes it yet.
