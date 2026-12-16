// interactive.play's ink driver and story.compile's compile check (worker/play.py's docstring). inkjs (MIT) is the
// image's /opt/tools/inkjs, named by INKJS. Prints one JSON line.
//   node ink_play.mjs compile story.ink   -> {ok, errors, warnings}
//   node ink_play.mjs play job.json       -> {policy, complete, knots, visited, states: [...]} or {compile_errors}
// A state is {id, parent, via: {index, text, tags}, lines: [{text, tags}], choices: [{text, tags}], ended, error,
// open (not expanded), edges (choices that came back to a state already seen)}.
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import { readFileSync, writeSync } from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const done = (doc) => { writeSync(1, JSON.stringify(doc) + "\n"); process.exit(0); };
let ink;
try {
  const root = process.env.INKJS || "/opt/tools/inkjs";
  ink = require(require.resolve("inkjs/full", { paths: [root, path.join(root, "node_modules")] }));
} catch (e) {
  done({ ok: false, reason: `no inkjs: ${e.message}` });
}
const RAN_OUT = "ran out of content";

function compileText(text) {
  const errors = [], warnings = [];
  const opts = new ink.CompilerOptions(null, [], true, (msg, type) => {
    (type === 2 ? errors : warnings).push(String(msg));
  });
  let story = null;
  try {
    story = new ink.Compiler(text, opts).Compile();
  } catch (e) {
    if (!errors.length) errors.push(String(e && e.message || e));
  }
  return { json: story && !errors.length ? story.ToJson() : null, errors, warnings };
}

function load(file) {
  const text = readFileSync(file, "utf8").replace(/^﻿/, "");
  if (file.toLowerCase().endsWith(".json")) return { json: text, errors: [], warnings: [] };
  return compileText(text);
}

const [mode, arg] = process.argv.slice(2);
if (mode === "compile") {
  const r = compileText(readFileSync(arg, "utf8"));
  done({ ok: !r.errors.length && !!r.json, errors: r.errors, warnings: r.warnings });
}
if (mode !== "play") done({ ok: false, reason: "mode is compile or play" });

const job = JSON.parse(readFileSync(arg, "utf8"));
const compiled = load(job.project);
if (!compiled.json) done({ compile_errors: compiled.errors.length ? compiled.errors : ["the story did not compile"] });

function fresh() {
  const story = new ink.Story(compiled.json);
  story.state.storySeed = job.seed | 0;
  story.state.previousRandom = 0;
  story.onError = (msg) => { story.__errors.push(String(msg)); };
  story.__errors = [];
  return story;
}

// The state's key: its saved JSON without turn and thread counters (which grow on every pass round a loop), the
// choice threads as a sorted list, and visit counts capped at 3.
const DROP = new Set(["turnIdx", "turnIndices", "turnIdxInFlow", "threadIndex", "threadCounter", "originalThreadIndex"]);
function key(story) {
  const doc = JSON.parse(story.state.ToJson());
  const strip = (o) => {
    if (Array.isArray(o)) return o.map(strip);
    if (o && typeof o === "object") {
      const out = {};
      for (const k of Object.keys(o).sort()) {
        if (DROP.has(k)) continue;
        if (k === "choiceThreads") { out[k] = Object.values(o[k]).map((v) => JSON.stringify(strip(v))).sort(); continue; }
        out[k] = k === "visitCounts" ? Object.fromEntries(Object.entries(o[k]).map(([p, n]) => [p, Math.min(n, 3)])) : strip(o[k]);
      }
      return out;
    }
    return o;
  };
  return createHash("sha256").update(JSON.stringify(strip(doc))).digest("hex");
}

const knots = (() => {
  const s = fresh();
  return [...s.mainContentContainer.namedContent.keys()].filter((k) => k !== "global decl");
})();
const visited = new Set();
function knotOf(story) {
  const p = story.state.previousPointer;
  const s = p && p.path ? p.path.toString() : null;
  if (!s) return null;
  const parts = s.split(".");
  return parts[0];
}

// Run the story on until it asks for a choice or stops: the lines, the choices, and how it stopped.
function advance(story) {
  const lines = [];
  story.__errors.length = 0;
  let guard = 0;
  try {
    while (story.canContinue && guard++ < 10000) {
      const text = story.Continue();
      const knot = knotOf(story);
      if (knot) visited.add(knot);
      lines.push({ text: text.replace(/\n$/, ""), tags: story.currentTags || [] });
    }
  } catch (e) {
    story.__errors.push(String(e && e.message || e));
  }
  for (const k of knots) {
    try { if (story.state.VisitCountAtPathString(k) > 0) visited.add(k); } catch (e) { /* a knot without counts */ }
  }
  const errors = [...story.__errors, ...(story.state.currentErrors || [])];
  const choices = story.currentChoices.map((c) => ({ text: c.text, tags: c.tags || [] }));
  const ranOut = errors.some((m) => m.includes(RAN_OUT));
  return { lines, choices, ended: !choices.length && !errors.length, error: errors.length ? errors.join("; ").slice(0, 500) : (ranOut ? RAN_OUT : null) };
}


const states = [];
let complete = true;

function explore() {
  const root = fresh();
  const first = advance(root);
  const index = new Map();
  states.push({ id: 0, parent: null, via: null, ...first, open: false, edges: [] });
  index.set(key(root), 0);
  const saved = [root.state.ToJson()];
  const queue = first.choices.length ? [0] : [];
  while (queue.length) {
    const i = queue.shift();
    for (let c = 0; c < states[i].choices.length; c++) {
      const story = fresh();
      story.state.LoadJson(saved[i]);
      story.ChooseChoiceIndex(c);
      const step = advance(story);
      const k = key(story);
      if (index.has(k)) { states[i].edges.push(index.get(k)); continue; }
      if (states.length >= job.max_states) { complete = false; states[i].open = true; continue; }
      const id = states.length;
      index.set(k, id);
      states.push({ id, parent: i, via: { index: c, ...states[i].choices[c] }, ...step, open: false, edges: [] });
      saved.push(story.state.ToJson());
      if (step.choices.length) queue.push(id);
    }
  }
}

function rng(seed) {
  let a = (seed >>> 0) || 1;
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// One playthrough: picks from the script (an index or a choice's text) or the seeded random source.
function playthrough(pick) {
  const story = fresh();
  let step = advance(story);
  let parent = null;
  for (let n = 0; n <= job.max_steps; n++) {
    const id = states.length;
    states.push({ id, parent, via: parent === null ? null : states[parent].__via, ...step, open: false, edges: [] });
    if (!step.choices.length) return;
    const c = pick(step.choices, n);
    if (c === null) { states[id].open = true; return; }
    if (c < 0 || c >= step.choices.length) { states[id].error = `the script's choice ${n} names no offered choice`; return; }
    states[id].__via = { index: c, ...step.choices[c] };
    story.ChooseChoiceIndex(c);
    step = advance(story);
    parent = id;
  }
  complete = false;
}

if (job.policy === "explore") {
  explore();
} else if (job.policy === "script") {
  playthrough((choices, n) => {
    if (n >= job.choices.length) return null;
    const want = job.choices[n];
    return typeof want === "number" ? want : choices.findIndex((c) => c.text === want);
  });
  complete = false;
} else {
  const r = rng(job.seed);
  for (let run = 0; run < Math.max(1, job.runs); run++) playthrough((choices) => Math.floor(r() * choices.length));
  complete = false;
}
for (const s of states) delete s.__via;
done({ policy: job.policy, complete, knots, visited: [...visited].sort(), states, warnings: compiled.warnings });
