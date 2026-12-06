/* One nominal constant everywhere. Every tool and table on the site uses
   m = 0.006165 x d^2 kg/m, with kg/m shown to three decimals, so a visitor
   who compares pages sees the same figure (18 mm = 1.997 kg/m, not 1.998). */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { isLocalOnly } = require('./local-only');

const ROOT = path.join(__dirname, '..');
const SKIP = new Set(['.git', 'node_modules', 'pagefind', 'motion', 'tests', 'scripts', 'notes', '.github', '.claude']);
const KGM = { 8: 0.395, 10: 0.617, 12: 0.888, 14: 1.208, 16: 1.578, 18: 1.997, 20: 2.466, 22: 2.984, 25: 3.853, 28: 4.833, 32: 6.313 };

function pages(dir = ROOT, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (!SKIP.has(e.name) && !isLocalOnly(p)) pages(p, out); }
    else if (e.name.endsWith('.html')) out.push(p);
  }
  return out;
}

test('the expected kg/m figures are 0.006165 x d^2 to three decimals', () => {
  for (const [d, m] of Object.entries(KGM)) assert.equal(Math.round(0.006165 * d * d * 1000) / 1000, m, `${d} mm`);
});

test('weight tables on every page use the site-wide figures', () => {
  const bad = [];
  for (const f of pages()) {
    const h = fs.readFileSync(f, 'utf8');
    for (const m of h.matchAll(/<td class="num">(\d+)<\/td><td class="num">(\d\.\d{3})<\/td>/g)) {
      const d = Number(m[1]), kg = Number(m[2]);
      if (KGM[d] !== undefined && kg !== KGM[d]) bad.push(`${path.relative(ROOT, f)}: ${d} mm shows ${kg}, expected ${KGM[d]}`);
    }
  }
  assert.deepEqual(bad, []);
});

test('the rebar weight calculator computes with 0.006165', () => {
  const js = fs.readFileSync(path.join(ROOT, 'assets/calc.js'), 'utf8');
  assert.match(js, /var K = 0\.006165;/);
  assert.doesNotMatch(js, /Math\.PI \/ 4 \* RHO/);
});
