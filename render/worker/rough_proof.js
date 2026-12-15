// The measured proof of the vendored Rough.js (vendor/rough.js, MIT), done by node with no browser when the image is
// made (images/render_cpu.sh) and by a contract test given a copy of the library:
//   node rough_proof.js <path to rough.js>
// It asks the library's own generator (no canvas, no DOM) for one 400 x 200 px rectangle at several roughness
// settings, samples every drawn curve and measures how far the hand-drawn outline strays from the true one. The
// stray must be zero at roughness 0, grow with roughness and stay inside the bound the library's own maths gives
// (roughness x (maxRandomnessOffset + bowing x maxRandomnessOffset x longest side / 200)); the same seed must give
// the same strokes and another seed other strokes. It prints one ROUGH_PROOF line of JSON and exits 1 on any fault.
'use strict';
const fs = require('fs');
const vm = require('vm');

const RECT = [20, 20, 400, 200]; // x, y, width, height in px
const LEVELS = [0, 0.5, 1, 2, 3];
const MAX_OFFSET = 2; // Rough.js's default maxRandomnessOffset
const BOWING = 1;

function load(file) {
  const sandbox = { console };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(file, 'utf8') + '\n;this.rough = rough;', sandbox);
  return sandbox.rough;
}

// Distance from a point to the rectangle's outline (inside or outside it).
function stray(px, py) {
  const [x, y, w, h] = RECT;
  const [x0, y0, x1, y1] = [x, y, x + w, y + h];
  if (px >= x0 && px <= x1 && py >= y0 && py <= y1) return Math.min(px - x0, x1 - px, py - y0, y1 - py);
  const dx = Math.max(x0 - px, 0, px - x1);
  const dy = Math.max(y0 - py, 0, py - y1);
  return Math.hypot(dx, dy);
}

// Every point the strokes pass through: cubic curves sampled at 24 steps, lines at their two ends.
function points(drawable) {
  const out = [];
  for (const set of drawable.sets) {
    let cur = null;
    for (const { op, data } of set.ops) {
      if (op === 'move') { cur = [data[0], data[1]]; out.push(cur); }
      else if (op === 'lineTo') { cur = [data[0], data[1]]; out.push(cur); }
      else if (op === 'bcurveTo') {
        const [c1x, c1y, c2x, c2y, ex, ey] = data;
        for (let i = 1; i <= 24; i++) {
          const t = i / 24, u = 1 - t;
          out.push([u * u * u * cur[0] + 3 * u * u * t * c1x + 3 * u * t * t * c2x + t * t * t * ex,
                    u * u * u * cur[1] + 3 * u * u * t * c1y + 3 * u * t * t * c2y + t * t * t * ey]);
        }
        cur = [ex, ey];
      }
    }
  }
  return out;
}

function main() {
  const rough = load(process.argv[2]);
  const gen = rough.generator();
  const draw = (roughness, seed) => gen.rectangle(...RECT, { roughness, seed, bowing: BOWING, maxRandomnessOffset: MAX_OFFSET });
  const faults = [];
  const levels = LEVELS.map((roughness) => {
    const pts = points(draw(roughness, 7));
    const max = Math.max(...pts.map(([x, y]) => stray(x, y)));
    const bound = roughness * (MAX_OFFSET + BOWING * MAX_OFFSET * Math.max(RECT[2], RECT[3]) / 200);
    if (!(max <= bound + 1e-9)) faults.push(`roughness ${roughness}: stray ${max.toFixed(3)} px over the bound ${bound} px`);
    return { roughness, points: pts.length, max_stray_px: Number(max.toFixed(3)), bound_px: bound };
  });
  if (levels[0].max_stray_px > 1e-6) faults.push('roughness 0 is not the true outline');
  for (let i = 1; i < levels.length; i++) {
    if (!(levels[i].max_stray_px > levels[i - 1].max_stray_px)) faults.push(`stray does not grow from roughness ${levels[i - 1].roughness} to ${levels[i].roughness}`);
  }
  const same = JSON.stringify(draw(1, 7).sets) === JSON.stringify(draw(1, 7).sets);
  const other = JSON.stringify(draw(1, 7).sets) !== JSON.stringify(draw(1, 8).sets);
  if (!same) faults.push('the same seed drew other strokes');
  if (!other) faults.push('another seed drew the same strokes');
  console.log('ROUGH_PROOF ' + JSON.stringify({ levels, same_seed_same_strokes: same, other_seed_other_strokes: other, faults }));
  process.exit(faults.length ? 1 : 0);
}

main();
