// Shared by the page examples in this folder: copy it beside each index.html as timeline.js.
// The capture seeks window.__timelines[id] to a time and reads one frame, so draw(t)
// must be a pure function of t (no requestAnimationFrame, no timers).
function registerTimeline(id, seconds, draw) {
  window.__timelines = window.__timelines || {};
  let now = 0;
  const tl = {
    seek(v) { now = Math.max(0, Math.min(Number(v) || 0, seconds)); draw(now); return tl; },
    time(v) { return v === undefined ? now : tl.seek(v); },
    duration() { return seconds; },
    pause() { return tl; }, play() { return tl; }, paused() { return true; },
  };
  window.__timelines[id] = tl;
  draw(0);
}
// Easing and helpers used by every example.
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const easeOut = (x) => 1 - Math.pow(1 - clamp01(x), 3);
const span = (t, start, dur) => clamp01((t - start) / dur);   // 0..1 progress of one move
