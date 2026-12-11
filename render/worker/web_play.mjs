// interactive.play's web driver (worker/play.py's docstring): the image's Chrome (CHROME) through the puppeteer in its
// HyperFrames install (HYPERFRAMES), headless.
//   node web_play.mjs <site>/index.html job.json
// Two drives. game: the page exposes window.__game = {step(dt), sendAction(name, down), getState(), actions}. Before
// the page's own scripts run, Math.random is seeded from the job and Date.now and performance.now follow a game clock
// that only step moves; requestAnimationFrame never fires, so the game advances only when this driver steps it. Each
// tick sends that tick's inputs (or a seeded random action every hold_ticks), steps one 1/fps, and writes {tick, hash,
// input, state?, error?} to the job's log. A thrown step or a page error is that tick's error.
// page: any page, driven by the job's steps (click, hover, type, press, select, scroll) on its DOM. The same seeded
// Math.random and clock; the page's setTimeout, setInterval and requestAnimationFrame run on that clock, so each tick
// fires what falls due in its 1/fps and then one animation frame; CSS transitions and animations are cut to their end
// state (as Playwright's animations: "disabled"); only file:, data: and blob: requests load. The state is the
// document's hash, its scroll and its title.
// Everything else a page could read off the real clock or the machine is pinned too (two runs of one input give the
// same frames): new Date() with no arguments, crypto.getRandomValues and randomUUID (seeded apart from Math.random),
// requestIdleCallback (on the player's clock in the page drive, never in the game drive), element.animate (held and
// moved only by the player's clock), smooth scrolling (instant), the overlay scrollbar (hidden), image decoding (done
// before raster and awaited before a screenshot), the compositor (every stage before a frame, no threaded animation or
// scrolling), font hinting (none) and the colour profile (sRGB). A screenshot is the viewport alone.
// Both drives read the job's dom selectors at their ticks ({count, text, visible, attrs} of the first match) and take
// its checkpoints' screenshots, each diffed against its reference PNG in a blank page's canvas; both go in the row and
// its hash.
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const [index, jobFile] = process.argv.slice(2);
const job = JSON.parse(readFileSync(jobFile, "utf8"));
const MAX_STATE_CHARS = 16384;
const quit = (code, why) => { if (why) process.stderr.write(why + "\n"); process.exit(code); };

const hf = process.env.HYPERFRAMES || "/opt/tools/hf/node_modules/hyperframes";
const where = [hf, path.join(hf, "node_modules"), path.dirname(hf)];
let puppeteer = null;
for (const name of ["puppeteer-core", "puppeteer"]) {
  try { puppeteer = require(require.resolve(name, { paths: where })); break; } catch (e) { /* next */ }
}
if (!puppeteer) quit(4, "no puppeteer in the HyperFrames install");

const stable = (v) => {
  if (Array.isArray(v)) return `[${v.map(stable).join(",")}]`;
  if (v && typeof v === "object") return `{${Object.keys(v).sort().map((k) => `${JSON.stringify(k)}:${stable(v[k])}`).join(",")}}`;
  return JSON.stringify(v === undefined ? null : v);
};

function rng(seed) {
  let a = (seed >>> 0) || 1;
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

const byTick = new Map();
for (const row of job.inputs || []) {
  if (!byTick.has(row.tick)) byTick.set(row.tick, []);
  byTick.get(row.tick).push({ action: row.action, down: row.down !== false });
}
const PAGE = job.drive === "page";
const group = (rows) => {
  const m = new Map();
  (rows || []).forEach((r, index) => { if (!m.has(r.tick)) m.set(r.tick, []); m.get(r.tick).push({ ...r, index }); });
  return m;
};
const stepsAt = group(job.steps), domAt = group(job.dom), shotsAt = group(job.checkpoints);
const sha = (bytes) => createHash("sha256").update(bytes).digest("hex");

async function doStep(page, s) {
  if (s.do === "click") await page.click(s.selector);
  else if (s.do === "hover") await page.hover(s.selector);
  else if (s.do === "type") await page.type(s.selector, s.text);
  else if (s.do === "press") await page.keyboard.press(s.key);
  else if (s.do === "select") { const got = await page.select(s.selector, s.value); if (!got.length) throw new Error(`no option ${s.value} in ${s.selector}`); }
  else if (s.do === "scroll") await page.evaluate((dx, dy) => window.scrollBy(dx, dy), s.dx, s.dy);
  else throw new Error(`no step ${s.do}`);
}

const readDom = (page, list) => page.evaluate((list) => list.map(({ selector, attr }) => {
  let all;
  try { all = document.querySelectorAll(selector); } catch (e) { return { count: 0, bad_selector: true }; }
  const el = all[0];
  if (!el) return { count: 0 };
  const box = el.getBoundingClientRect(), css = getComputedStyle(el);
  return { count: all.length, text: String(el.innerText ?? el.textContent ?? "").slice(0, 4000),
    visible: box.width > 0 && box.height > 0 && css.visibility !== "hidden" && css.display !== "none" && Number(css.opacity) > 0,
    attrs: attr ? { [attr]: el.getAttribute(attr) } : {} };
}), list);

async function diff(diffPage, shot, reference) {
  return diffPage.evaluate(async (a, b, tol) => {
    const load = async (b64) => createImageBitmap(await (await fetch("data:image/png;base64," + b64)).blob(),
      { colorSpaceConversion: "none", premultiplyAlpha: "none" });
    const [x, y] = await Promise.all([load(a), load(b)]);
    const res = { width: x.width, height: x.height, ref_width: y.width, ref_height: y.height };
    if (x.width !== y.width || x.height !== y.height) return res;
    const pixels = (img) => { const c = new OffscreenCanvas(img.width, img.height);
      const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(img, 0, 0);
      return g.getImageData(0, 0, img.width, img.height).data; };
    const p = pixels(x), q = pixels(y);
    let off = 0, sum = 0;
    for (let i = 0; i < p.length; i += 4) {
      let worst = 0;
      for (let k = 0; k < 4; k++) { const d = Math.abs(p[i + k] - q[i + k]); sum += d; if (d > worst) worst = d; }
      if (worst > tol) off++;
    }
    return { ...res, mismatch: off / (p.length / 4), mean_abs: sum / p.length };
  }, shot.toString("base64"), reference.toString("base64"), 16);
}

const rows = [];
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME, headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--mute-audio", "--hide-scrollbars",
    "--font-render-hinting=none", "--disable-lcd-text", "--force-color-profile=srgb", "--disable-smooth-scrolling",
    "--run-all-compositor-stages-before-draw", "--disable-threaded-animation", "--disable-threaded-scrolling",
    "--disable-checker-imaging", "--disable-image-animation-resync", "--disable-new-content-rendering-timeout"],
});
try {
  const page = await browser.newPage();
  const pageErrors = [];
  page.on("pageerror", (e) => pageErrors.push(String(e && e.message || e)));
  const [vw, vh] = job.viewport || [1280, 720];
  await page.setViewport({ width: vw, height: vh, deviceScaleFactor: 1 });
  const diffPage = (job.checkpoints || []).some((c) => c.reference) ? await browser.newPage() : null;
  await page.evaluateOnNewDocument((seed, pageDrive) => {
    let a = (seed >>> 0) || 1;
    Math.random = () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    window.__renderClock = 0;
    const epoch = 1767225600000;
    const RealDate = Date;
    function PlayerDate(...args) {
      const at = epoch + window.__renderClock;
      if (!new.target) return new RealDate(at).toString();
      return args.length ? new RealDate(...args) : new RealDate(at);
    }
    PlayerDate.prototype = RealDate.prototype;
    PlayerDate.parse = RealDate.parse;
    PlayerDate.UTC = RealDate.UTC;
    PlayerDate.now = () => epoch + window.__renderClock;
    window.Date = PlayerDate;
    performance.now = () => window.__renderClock;
    // crypto's randomness from its own seeded stream, so a page's ids do not move Math.random's sequence
    let c = ((seed ^ 0x9E3779B9) >>> 0) || 1;
    const byte = () => { c |= 0; c = (c + 0x6D2B79F5) | 0; let t = Math.imul(c ^ (c >>> 15), 1 | c);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) & 0xff; };
    if (window.crypto) {
      crypto.getRandomValues = (array) => {
        const bytes = new Uint8Array(array.buffer, array.byteOffset, array.byteLength);
        for (let i = 0; i < bytes.length; i++) bytes[i] = byte();
        return array;
      };
      crypto.randomUUID = () => {
        const b = crypto.getRandomValues(new Uint8Array(16));
        b[6] = (b[6] & 0x0f) | 0x40; b[8] = (b[8] & 0x3f) | 0x80;
        const h = [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
        return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
      };
    }
    // element.animate is held and moved only by the player's clock (CSS animations are cut to their end state)
    const held = new Set();
    const animate = Element.prototype.animate;
    if (animate) {
      Element.prototype.animate = function (...args) {
        const a = animate.apply(this, args);
        a.pause();
        a.currentTime = 0;
        held.add(a);
        return a;
      };
    }
    window.__renderAnimations = (ms) => {
      for (const a of held) {
        if (a.playState === "finished" || a.playState === "idle") { held.delete(a); continue; }
        a.currentTime = (Number(a.currentTime) || 0) + ms;
      }
    };
    // scrolling is instant, whatever the page asks
    const instant = (fn) => function (...args) {
      if (args.length === 1 && args[0] && typeof args[0] === "object") args = [{ ...args[0], behavior: "instant" }];
      return fn.apply(this, args);
    };
    for (const target of [window, Element.prototype]) {
      for (const name of ["scroll", "scrollTo", "scrollBy"]) if (target[name]) target[name] = instant(target[name]);
    }
    const into = Element.prototype.scrollIntoView;
    Element.prototype.scrollIntoView = function (arg) {
      return into.call(this, arg && typeof arg === "object" ? { ...arg, behavior: "instant" } : arg);
    };
    if (!pageDrive) {
      window.requestAnimationFrame = () => 0;
      window.cancelAnimationFrame = () => {};
      window.requestIdleCallback = () => 0;
      window.cancelIdleCallback = () => {};
      return;
    }
    // The page's timers and frames on the player's clock: __renderAdvance(ms) fires every timer due, in time order,
    // then one animation frame.
    let next = 1, frames = new Map();
    const timers = new Map();
    window.__renderErrors = [];
    const call = (fn, args) => { try { typeof fn === "function" ? fn(...args) : (0, eval)(String(fn)); }
      catch (e) { window.__renderErrors.push(String(e && e.message || e)); } };
    window.setTimeout = (fn, ms, ...args) => { const id = next++;
      timers.set(id, { at: window.__renderClock + Math.max(0, Number(ms) || 0), fn, args, every: 0 }); return id; };
    window.setInterval = (fn, ms, ...args) => { const id = next++; const every = Math.max(1, Number(ms) || 0);
      timers.set(id, { at: window.__renderClock + every, fn, args, every }); return id; };
    window.clearTimeout = window.clearInterval = (id) => { timers.delete(id); };
    window.requestAnimationFrame = (fn) => { const id = next++; frames.set(id, fn); return id; };
    window.cancelAnimationFrame = (id) => { frames.delete(id); };
    window.requestIdleCallback = (fn) => window.setTimeout(() => fn({ didTimeout: false, timeRemaining: () => 0 }), 0);
    window.cancelIdleCallback = (id) => window.clearTimeout(id);
    window.__renderAdvance = (ms) => {
      const end = window.__renderClock + ms;
      for (let fired = 0; fired < 100000; fired++) {
        let due = null;
        for (const [id, t] of timers) if (t.at <= end && (!due || t.at < due[1].at)) due = [id, t];
        if (!due) break;
        const [id, t] = due;
        window.__renderClock = Math.max(window.__renderClock, t.at);
        if (t.every) t.at += t.every; else timers.delete(id);
        call(t.fn, t.args);
      }
      window.__renderClock = end;
      window.__renderAnimations(ms);
      const now = frames; frames = new Map();
      for (const fn of now.values()) call(fn, [end]);
      return window.__renderErrors.splice(0);
    };
  }, job.seed | 0, PAGE);
  if (PAGE) {
    await page.setRequestInterception(true);
    page.on("request", (r) => (/^(file|data|blob):/.test(r.url()) ? r.continue() : r.abort()));
  }
  await page.goto(pathToFileURL(index).href, { waitUntil: "load", timeout: 60000 });
  if (PAGE) {
    await page.addStyleTag({ content: "*,*::before,*::after{transition-duration:0s!important;transition-delay:0s!important;"
      + "animation-duration:0s!important;animation-delay:0s!important;animation-iteration-count:1!important;"
      + "caret-color:transparent!important;scroll-behavior:auto!important}" });
    await page.evaluate(() => (document.fonts ? document.fonts.ready.then(() => true) : true));
  } else {
    await page.waitForFunction("window.__game && typeof window.__game.step === 'function' && typeof window.__game.getState === 'function'",
      { timeout: 30000, polling: 100 });   // the page's requestAnimationFrame never fires: poll on a timer
  }
  const actions = PAGE ? [] : (await page.evaluate(() => Array.isArray(window.__game.actions) ? window.__game.actions.map(String) : []))
    .filter(Boolean).sort();
  const pick = rng(job.seed | 0);
  const dt = 1 / job.fps;
  let held = null;
  const down = new Set();
  for (let tick = 0; tick < job.ticks; tick++) {
    let inputs = [];
    if (job.policy === "random") {
      if (tick % job.hold_ticks === 0 && actions.length) {
        if (held) inputs.push({ action: held, down: false });
        held = actions[Math.floor(pick() * actions.length)];
        inputs.push({ action: held, down: true });
      }
    } else {
      inputs = byTick.get(tick) || [];
    }
    for (const i of inputs) { if (i.down) down.add(i.action); else down.delete(i.action); }
    const steps = stepsAt.get(tick) || [];
    const row = { tick, input: PAGE ? steps.length > 0 : inputs.length > 0 || down.size > 0 };
    try {
      let state;
      if (PAGE) {
        const failed = [];
        for (const s of steps) {
          try { await doStep(page, s); } catch (e) { failed.push(`steps[${s.index}] ${s.do}: ${String(e && e.message || e)}`); }
        }
        failed.push(...await page.evaluate((ms) => window.__renderAdvance(ms), dt * 1000));
        if (failed.length) row.error = failed.join("; ").slice(0, 300);
        state = await page.evaluate(() => {
          let h = 0x811c9dc5;
          const fold = (text) => { for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193); } };
          fold(document.documentElement.outerHTML);
          for (const el of document.querySelectorAll("input, textarea, select")) fold(`|${el.value}|${el.checked}`);
          // No focus: Chrome blurs a hidden element on its own clock, after __renderAdvance returns, so focus
          // would make two runs of the same steps differ (8 Dec 2026 read of web.play).
          return { dom: (h >>> 0).toString(16), title: document.title, scroll: [window.scrollX, window.scrollY] };
        });
      } else {
        state = await page.evaluate(async (ins, step) => {
          for (const i of ins) await window.__game.sendAction(i.action, i.down);
          window.__renderClock += step * 1000;
          window.__renderAnimations(step * 1000);
          await window.__game.step(step);
          return window.__game.getState();
        }, inputs, dt);
      }
      let text = stable(state);
      if (text.length <= MAX_STATE_CHARS) row.state = state;
      const asked = domAt.get(tick) || [];
      if (asked.length) {
        const seen = await readDom(page, asked);
        row.dom = Object.fromEntries(asked.map((a, k) => [String(a.index), seen[k]]));
        text += stable(row.dom);
      }
      if ((shotsAt.get(tick) || []).length) {
        // every font and image the frame shows, decoded before it is taken
        await page.evaluate(() => Promise.all([document.fonts ? document.fonts.ready : null,
          ...[...document.images].map((img) => (img.decode ? img.decode().catch(() => null) : null))]));
      }
      for (const c of shotsAt.get(tick) || []) {
        const shot = Buffer.from(await page.screenshot({ path: c.path, type: "png", captureBeyondViewport: false }));
        const entry = { sha256: sha(shot) };
        if (c.reference) entry.diff = await diff(diffPage, shot, readFileSync(c.reference));
        row.shots = { ...(row.shots || {}), [c.name]: entry };
        text += `|${c.name}:${entry.sha256}`;
      }
      row.hash = sha(text);
    } catch (e) {
      row.hash = "";
      row.error = [row.error, String(e && e.message || e)].filter(Boolean).join("; ").slice(0, 300);
    }
    if (pageErrors.length) row.error = [row.error, ...pageErrors.splice(0)].filter(Boolean).join("; ").slice(0, 300);
    rows.push(row);
    if (row.error && !row.hash) break;
  }
} catch (e) {
  rows.push({ tick: rows.length, hash: "", error: String(e && e.message || e).slice(0, 300) });
} finally {
  await browser.close();
}
writeFileSync(job.log, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
quit(0);
