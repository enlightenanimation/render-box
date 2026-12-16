// The measured proof of the vendored opentype.js (vendor/opentype.min.js, MIT), run by node with no browser when the
// image is made (images/render_cpu.sh) and by a contract test given a copy of the library:
//   node opentype_proof.js <path to opentype.min.js>
// It builds a two-glyph font whose outlines and metrics are known, writes it as OpenType bytes, reads those bytes
// back, lays out a string and checks the outlines against the font's own metrics: each glyph's bounding box, the
// string's advance width with and without kerning, and the path commands of the laid-out text. It prints one
// OPENTYPE_PROOF line of JSON and exits 1 on any fault.
'use strict';
const fs = require('fs');
const vm = require('vm');

const UPM = 1000;
const SIZE = 100; // px a line: one font unit is SIZE / UPM px
const BOX = { A: [100, 0, 500, 700, 600], V: [50, -200, 450, 500, 500] }; // xMin, yMin, xMax, yMax, advance
const KERN = -80; // font units between A and V

function load(file) {
  const sandbox = { console, TextDecoder, TextEncoder, Uint8Array, ArrayBuffer, DataView };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(file, 'utf8') + '\n;this.opentype = opentype;', sandbox);
  return sandbox.opentype;
}

function box(opentype, name, unicode) {
  const [x0, y0, x1, y1, advance] = BOX[name];
  const path = new opentype.Path();
  path.moveTo(x0, y0); path.lineTo(x1, y0); path.lineTo(x1, y1); path.lineTo(x0, y1); path.close();
  return new opentype.Glyph({ name, unicode, advanceWidth: advance, path });
}

function main() {
  const opentype = load(process.argv[2]);
  const faults = [];
  const notdef = new opentype.Glyph({ name: '.notdef', advanceWidth: 500, path: new opentype.Path() });
  const made = new opentype.Font({ familyName: 'Proof', styleName: 'Regular', unitsPerEm: UPM, ascender: 800,
    descender: -200, glyphs: [notdef, box(opentype, 'A', 65), box(opentype, 'V', 86)] });
  const bytes = made.toArrayBuffer();
  const font = opentype.parse(bytes);
  // Kerning is read from a kern table opentype.js writes on no font; set the pair on the parsed font's table.
  font.kerningPairs = { [`${font.charToGlyphIndex('A')},${font.charToGlyphIndex('V')}`]: KERN };
  const scale = SIZE / UPM;
  for (const name of ['A', 'V']) {
    const glyph = font.charToGlyph(name);
    const [x0, y0, x1, y1, advance] = BOX[name];
    const got = glyph.getBoundingBox();
    if ([got.x1, got.y1, got.x2, got.y2].join() !== [x0, y0, x1, y1].join()) {
      faults.push(`${name}: bounding box ${[got.x1, got.y1, got.x2, got.y2]} is not ${[x0, y0, x1, y1]}`);
    }
    if (glyph.advanceWidth !== advance) faults.push(`${name}: advance ${glyph.advanceWidth} is not ${advance}`);
  }
  const plain = font.getAdvanceWidth('AV', SIZE, { kerning: false });
  const kerned = font.getAdvanceWidth('AV', SIZE, { kerning: true });
  const wantPlain = (BOX.A[4] + BOX.V[4]) * scale;
  if (Math.abs(plain - wantPlain) > 1e-9) faults.push(`advance of AV ${plain} px is not ${wantPlain} px`);
  if (Math.abs(kerned - (wantPlain + KERN * scale)) > 1e-9) {
    faults.push(`kerned advance of AV ${kerned} px is not ${wantPlain + KERN * scale} px`);
  }
  // The laid-out outline: baseline at y=SIZE, y flipped as on a canvas, V placed after A's advance and the kern.
  const path = font.getPath('AV', 0, SIZE, SIZE, { kerning: true });
  const bb = path.getBoundingBox();
  const want = [BOX.A[0] * scale, SIZE - BOX.A[3] * scale, (BOX.A[4] + KERN + BOX.V[2]) * scale, SIZE - BOX.V[1] * scale];
  if ([bb.x1, bb.y1, bb.x2, bb.y2].some((v, i) => Math.abs(v - want[i]) > 1e-6)) {
    faults.push(`laid-out bounding box ${[bb.x1, bb.y1, bb.x2, bb.y2]} is not ${want}`);
  }
  const moves = path.commands.filter((c) => c.type === 'M').length;
  if (moves !== 2) faults.push(`the laid-out text has ${moves} contours, not 2`);
  console.log('OPENTYPE_PROOF ' + JSON.stringify({ bytes: bytes.byteLength,
    glyphs: font.glyphs.length, advance_px: plain, kerned_px: kerned, bbox_px: [bb.x1, bb.y1, bb.x2, bb.y2],
    faults }));
  process.exit(faults.length ? 1 : 0);
}

main();
