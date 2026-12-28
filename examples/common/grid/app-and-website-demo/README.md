# Worked source: App and website demo, smallest useful version

Written, not run. Three supplied screenshots, one feature per shot, a caption and a cursor press per shot; 12 seconds at 1920x1080.

World files: `index.html`, `timeline.js` (a copy of `../timeline.js`), `layout.json`, `screens/1.png` to `3.png` (supplied), `fonts/Inter.woff2` (from the library, sent as an input).

Calls in order:
1. `web.snapshot`, one call with items `{at: 2}`, `{at: 6}`, `{at: 10}`: look at each shot before any capture.
2. `measure.layout` with `layout: layout.json`, `expect: ["Plan your week in one view", "Drag to reschedule", "Share with one tap"]`, `min_contrast: 4.5`.
3. `web.capture` with `fps: 30` and no `seconds` (the page's `data-duration` sets 12 s). Output `out/capture.mp4`.
4. `media.verify` on the capture.

The three checks: every caption present and inside the 5 % safe margin (`measure.layout`); contrast of caption text at least 4.5; the capture decodes at 12 s (`media.verify`).

Unverified:
- Whether a root with no child compositions (`data-composition-src`) is accepted; the pages skill describes scenes as child compositions.
- `layout.json` is written by hand to mirror the page (`render.layout.v1` as `measure.layout` describes it: `frames` with `elements`). A page that calls `window.__renderLayout` gets this file from `web.snapshot` instead (the pages skill, "Text boxes"); this example does not use it yet.
- Voice and captions timed from `audio.transcribe` are the next layer and are left out here.
