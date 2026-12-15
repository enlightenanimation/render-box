// The measured proof of the vendored JsBarcode (vendor/JsBarcode.all.min.js, MIT), done by node with no browser when
// the image is made (images/render_cpu.sh) and by a contract test given a copy of the library:
//   node barcode_proof.js <path to JsBarcode.all.min.js>
// JsBarcode draws an EAN-13 for twelve digits into a small stand-in SVG document (no browser). The proof then reads
// the drawn bars back with its own EAN-13 decoder, written from the GS1 tables and independent of the library: the
// guards must sit where the standard puts them, every digit must decode, the check digit the library added must be
// the one the GS1 sum gives, and the printed digits must equal the decoded ones. A Code 128 label must print its text,
// and a malformed EAN-13 must be refused. It prints one BARCODE_PROOF line of JSON and exits 1 on any fault.
'use strict';
const fs = require('fs');
const vm = require('vm');

const MODULE_PX = 2;
const DIGITS = '590123412345'; // twelve digits; the library adds the check digit

class Node {
  constructor(name, text) { this.nodeName = name; this.attrs = {}; this.childNodes = []; this.parentNode = null; this.text = text; }
  get firstChild() { return this.childNodes[0] || null; }
  setAttribute(k, v) { this.attrs[k] = String(v); }
  getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; }
  hasAttribute(k) { return k in this.attrs; }
  appendChild(c) { c.parentNode = this; this.childNodes.push(c); return c; }
  removeChild(c) { this.childNodes = this.childNodes.filter((n) => n !== c); c.parentNode = null; return c; }
}
const doc = {
  createElementNS: (_ns, name) => new Node(name),
  createTextNode: (text) => new Node('#text', String(text)),
  // The library sizes its caption with a canvas; a fixed 6 px a character stands in (only the layout width moves).
  createElement: () => ({ getContext: () => ({ font: '', measureText: (s) => ({ width: 6 * String(s).length }) }) }),
};

function load(file) {
  const sandbox = { console, document: doc };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(file, 'utf8'), sandbox);
  return sandbox.JsBarcode;
}

function walk(node, dx, inBars, out) {
  const m = /translate\(\s*([-\d.]+)/.exec(node.attrs.transform || '');
  const x0 = dx + (m ? Number(m[1]) : 0);
  const bars = inBars || (node.nodeName === 'g' && node.attrs.fill === '#000000');
  if (node.nodeName === 'rect' && bars) out.rects.push([x0 + Number(node.attrs.x), Number(node.attrs.width)]);
  if (node.nodeName === '#text') out.text.push(node.text);
  for (const c of node.childNodes) walk(c, x0, bars, out);
  return out;
}

// GS1 EAN-13 tables: the L codes; R is L inverted; G is R reversed; the first digit sets the L/G parity of the left six.
const L = ['0001101', '0011001', '0010011', '0111101', '0100011', '0110001', '0101111', '0111011', '0110111', '0001011'];
const R = L.map((c) => [...c].map((b) => (b === '1' ? '0' : '1')).join(''));
const G = R.map((c) => [...c].reverse().join(''));
const PARITY = ['LLLLLL', 'LLGLGG', 'LLGGLG', 'LLGGGL', 'LGLLGG', 'LGGLLG', 'LGGGLG', 'LGLGGL', 'LGLGLG', 'LGGLGL'];

function decode(bits, faults) {
  if (bits.length !== 95) { faults.push(`${bits.length} modules, EAN-13 has 95`); return null; }
  if (bits.slice(0, 3) !== '101' || bits.slice(45, 50) !== '01010' || bits.slice(92) !== '101') faults.push('a guard is not where GS1 puts it');
  let parity = '', left = '', right = '';
  for (let i = 0; i < 6; i++) {
    const code = bits.slice(3 + 7 * i, 10 + 7 * i);
    if (L.includes(code)) { left += L.indexOf(code); parity += 'L'; }
    else if (G.includes(code)) { left += G.indexOf(code); parity += 'G'; }
    else faults.push(`left digit ${i + 1} does not decode`);
    const rcode = bits.slice(50 + 7 * i, 57 + 7 * i);
    if (R.includes(rcode)) right += R.indexOf(rcode); else faults.push(`right digit ${i + 1} does not decode`);
  }
  const first = PARITY.indexOf(parity);
  if (first < 0) faults.push('the left parity names no first digit');
  return `${first}${left}${right}`;
}

function gs1Check(twelve) {
  const sum = [...twelve].reduce((s, d, i) => s + Number(d) * (i % 2 ? 3 : 1), 0);
  return String((10 - (sum % 10)) % 10);
}

function main() {
  const JsBarcode = load(process.argv[2]);
  const faults = [];
  const svg = doc.createElementNS('http://www.w3.org/2000/svg', 'svg');
  JsBarcode(svg, DIGITS, { format: 'EAN13', width: MODULE_PX, height: 60, xmlDocument: doc });
  const seen = walk(svg, 0, false, { rects: [], text: [] });
  const start = Math.min(...seen.rects.map(([x]) => x));
  const end = Math.max(...seen.rects.map(([x, w]) => x + w));
  const bits = Array(Math.round((end - start) / MODULE_PX)).fill('0');
  for (const [x, w] of seen.rects) {
    for (let i = Math.round((x - start) / MODULE_PX); i < Math.round((x + w - start) / MODULE_PX); i++) bits[i] = '1';
  }
  const decoded = decode(bits.join(''), faults);
  const expected = DIGITS + gs1Check(DIGITS);
  if (decoded !== expected) faults.push(`decoded ${decoded}, GS1 gives ${expected}`);
  const printed = seen.text.join('');
  if (printed !== expected) faults.push(`printed ${printed}, decoded ${decoded}`);

  const label = doc.createElementNS('http://www.w3.org/2000/svg', 'svg');
  JsBarcode(label, 'BOX-0042', { format: 'CODE128', xmlDocument: doc });
  const labelSeen = walk(label, 0, false, { rects: [], text: [] });
  if (labelSeen.text.join('') !== 'BOX-0042' || labelSeen.rects.length < 10) faults.push('the Code 128 label lost its text or bars');

  let refused = null;
  JsBarcode(doc.createElementNS('http://www.w3.org/2000/svg', 'svg'), '59012341234X', { format: 'EAN13', xmlDocument: doc, valid: (ok) => { refused = !ok; } });
  if (refused !== true) faults.push('a malformed EAN-13 was not refused');

  console.log('BARCODE_PROOF ' + JSON.stringify({ decoded, expected, printed, modules: bits.length, code128_bars: labelSeen.rects.length, malformed_refused: refused, faults }));
  process.exit(faults.length ? 1 : 0);
}

main();
