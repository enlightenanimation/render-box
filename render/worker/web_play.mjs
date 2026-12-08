// interactive.play's web driver (worker/play.py's docstring): the image's Chrome (CHROME) through the puppeteer in its
// HyperFrames install (HYPERFRAMES), headless.
//   node web_play.mjs <site>/index.html job.json
// The page exposes window.__game = {step(dt), sendAction(name, down), getState(), actions}. Before the page's own
// scripts run, Math.random is seeded from the job and Date.now and performance.now follow a game clock that only step
// moves; requestAnimationFrame never fires, so the game advances only when this driver steps it. Each tick sends that
// tick's inputs (or a seeded random action every hold_ticks), steps one 1/fps, and writes {tick, hash, input, state?,
// error?} to the job's log. A thrown step or a page error is that tick's error.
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

const rows = [];
const browser = await puppeteer.launch({
  executablePath: process.env.CHROME, headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--mute-audio"],
});
try {
  const page = await browser.newPage();
  const pageErrors = [];
  page.on("pageerror", (e) => pageErrors.push(String(e && e.message || e)));
  await page.evaluateOnNewDocument((seed) => {
    let a = (seed >>> 0) || 1;
    Math.random = () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    window.__renderClock = 0;
    const epoch = 1767225600000;
    Date.now = () => epoch + window.__renderClock;
    performance.now = () => window.__renderClock;
    window.requestAnimationFrame = () => 0;
    window.cancelAnimationFrame = () => {};
  }, job.seed | 0);
  await page.goto(pathToFileURL(index).href, { waitUntil: "load", timeout: 60000 });
  await page.waitForFunction("window.__game && typeof window.__game.step === 'function' && typeof window.__game.getState === 'function'",
    { timeout: 30000 });
  const actions = (await page.evaluate(() => Array.isArray(window.__game.actions) ? window.__game.actions.map(String) : []))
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
    const row = { tick, input: inputs.length > 0 || down.size > 0 };
    try {
      const state = await page.evaluate(async (ins, step) => {
        for (const i of ins) await window.__game.sendAction(i.action, i.down);
        window.__renderClock += step * 1000;
        await window.__game.step(step);
        return window.__game.getState();
      }, inputs, dt);
      const text = stable(state);
      row.hash = createHash("sha256").update(text).digest("hex");
      if (text.length <= MAX_STATE_CHARS) row.state = state;
    } catch (e) {
      row.hash = "";
      row.error = String(e && e.message || e).slice(0, 300);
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
