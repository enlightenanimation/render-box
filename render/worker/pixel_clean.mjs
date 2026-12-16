// image.pixel_clean's engine: @xprite/pixelate (MIT), the winner of a 10 Dec 2026 bake-off against pixel-art-fixer,
// Pixel Snapper and fast-pixelizer on pixel-bench. tool_run.py's verb_pixel_clean decodes the call's pictures to
// raw RGBA, runs `node pixel_clean.mjs <job.json>` and encodes what this writes.
//
// job: {xprite: <the package folder>, mode: "recover"|"convert", frames: [{in, out, width, height}],
//       colors?: n, palette?: [[r, g, b], ...], cells?: n (convert: columns)}
// prints one JSON line: {ok: true, cols, rows, palette: [[r, g, b, a], ...], grid: {...}, frames: [{reliable, confidence,
//   cols, rows}]} or {ok: false, code: "PIXEL_GRID_UNRELIABLE" | "BAD_INPUT", message}.
//
// recover: every frame's grid is detected (Auto). The frames vote by the native size their own grid gives; the size more
// than half of all frames agree on wins, and the most confident of those frames' grids is applied to every frame, so all
// frames share one grid. With no such majority, or no reliable frame, the call refuses PIXEL_GRID_UNRELIABLE.
// convert: every frame is pixelated at `cells` columns (rows by the aspect), which is one grid by construction.
// Then one palette: the recovered frames are laid side by side and snapped together (adaptive merging by default, `colors`
// k-means, or the caller's `palette`), and the sheet is cut back into frames. One frame is a sheet of one.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

export function sheetOf(frames) {
  const height = frames[0].height, width = frames.reduce((sum, f) => sum + f.width, 0);
  const data = new Uint8ClampedArray(width * height * 4);
  let x0 = 0;
  for (const f of frames) {
    for (let y = 0; y < height; y++) {
      data.set(f.data.subarray(y * f.width * 4, (y + 1) * f.width * 4), (y * width + x0) * 4);
    }
    x0 += f.width;
  }
  return { width, height, data };
}

export function cutSheet(sheet, widths) {
  const out = [];
  let x0 = 0;
  for (const width of widths) {
    const data = new Uint8ClampedArray(width * sheet.height * 4);
    for (let y = 0; y < sheet.height; y++) {
      data.set(sheet.data.subarray((y * sheet.width + x0) * 4, (y * sheet.width + x0 + width) * 4), y * width * 4);
    }
    out.push({ width, height: sheet.height, data });
    x0 += width;
  }
  return out;
}

function paletteOf(images) {
  const seen = new Map();
  for (const image of images) {
    const d = image.data;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i + 3] === 0) continue;
      const key = (d[i] << 24 | d[i + 1] << 16 | d[i + 2] << 8 | d[i + 3]) >>> 0;
      seen.set(key, (seen.get(key) || 0) + 1);
    }
  }
  return [...seen.entries()].sort((a, b) => b[1] - a[1]).map(([key]) => [key >>> 24, key >>> 16 & 255, key >>> 8 & 255, key & 255]);
}

function snapOptions(job) {
  if (job.palette) return { palette: job.palette.map(([r, g, b]) => ({ r, g, b, a: 255 })) };
  if (job.colors) return { colors: job.colors };
  return job.mode === "convert" ? { colors: 16 } : { adaptive: true };
}

/** The cleaned frames and what was found, or a refusal: {refused: code, message}. */
export function clean(px, images, job) {
  const frames = [];
  let natives, grid = null;
  if (job.mode === "recover") {
    const found = images.map((image) => {
      const g = px.detectWithAlgorithm(image, px.PixelationAlgorithm.Auto);
      if (!g.reliable) return { g, reliable: false, confidence: g.confidence };
      const art = px.pixelateImage(image, { mode: px.PixelationMode.RecoverGrid, grid: g, colorPicker: px.CellColorPicker.TwoStage });
      return { g, reliable: true, confidence: g.confidence, cols: art.width, rows: art.height };
    });
    const votes = new Map();
    for (const f of found.filter((f) => f.reliable)) {
      const key = `${f.cols}x${f.rows}`;
      votes.set(key, [...(votes.get(key) || []), f]);
    }
    const [size, agree] = [...votes.entries()].sort((a, b) => b[1].length - a[1].length)[0] || ["", []];
    for (const f of found) frames.push({ reliable: f.reliable, confidence: f.confidence, cols: f.cols ?? null, rows: f.rows ?? null });
    if (agree.length * 2 <= images.length) {
      const why = agree.length ? `only ${agree.length} of ${images.length} frames agree on one grid (${size})`
        : `no frame of ${images.length} has a consistent pixel grid`;
      return { refused: "PIXEL_GRID_UNRELIABLE", message: `${why}: it is not pixel art at a recoverable grid; use mode convert`, frames };
    }
    grid = agree.reduce((best, f) => (f.confidence > best.confidence ? f : best)).g;
    natives = images.map((image) => px.pixelateImage(image, { mode: px.PixelationMode.RecoverGrid, grid, colorPicker: px.CellColorPicker.TwoStage }));
  } else {
    const cols = job.cells, rows = Math.max(1, Math.round(cols * images[0].height / images[0].width));
    natives = images.map((image) => px.pixelateImage(image, { mode: px.PixelationMode.Convert, targetSize: { width: cols, height: rows } }));
    for (const n of natives) frames.push({ reliable: true, confidence: null, cols: n.width, rows: n.height });
  }
  const sheet = px.snapPalette(sheetOf(natives), snapOptions(job));
  const out = cutSheet(sheet, natives.map((n) => n.width));
  return {
    out, frames, cols: out[0].width, rows: out[0].height, palette: paletteOf(out),
    grid: grid && { cellWidth: grid.cellWidth, cellHeight: grid.cellHeight, offsetX: grid.offsetX, offsetY: grid.offsetY,
      cutsX: grid.cutsX ? [...grid.cutsX] : null, cutsY: grid.cutsY ? [...grid.cutsY] : null,
      rotation: grid.rotation ?? 0, confidence: grid.confidence, algorithm: grid.algorithm ?? null },
  };
}

export async function load(folder) {
  const px = await import(pathToFileURL(join(folder, "dist", "index.js")).href);
  await px.preloadWasm();
  return px;
}

async function main(path) {
  const job = JSON.parse(readFileSync(path, "utf8"));
  const px = await load(job.xprite);
  const images = job.frames.map((f) => ({ width: f.width, height: f.height, data: new Uint8ClampedArray(readFileSync(f.in)) }));
  const done = clean(px, images, job);
  if (done.refused) {
    console.log(JSON.stringify({ ok: false, code: done.refused, message: done.message, frames: done.frames }));
    return;
  }
  done.out.forEach((art, i) => writeFileSync(job.frames[i].out, Buffer.from(art.data.buffer, art.data.byteOffset, art.data.byteLength)));
  console.log(JSON.stringify({ ok: true, cols: done.cols, rows: done.rows, palette: done.palette, grid: done.grid, frames: done.frames }));
}

if (import.meta.url === pathToFileURL(process.argv[1] || "").href) {
  main(process.argv[2]).then(() => process.exit(0), (error) => {
    console.log(JSON.stringify({ ok: false, code: "BAD_INPUT", message: String(error?.message ?? error).slice(0, 400) }));
    process.exit(0);
  });
}
