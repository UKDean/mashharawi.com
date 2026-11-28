/* Related tools and downloadable files.
   - Every tool page ends with a "Related tools" block (scripts/related_tools.py)
     of three rows that link real pages in the same language.
   - The files in assets/downloads/ (scripts/build_downloads.py) exist, are
     linked from the pages that offer them, and the sample bar bending
     schedules open in the BBS Analyzer with no issues. */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const X = require('../assets/bbs/xlsx.js');
const E = require('../assets/bbs/engine.js');

const ROOT = path.join(__dirname, '..');
const read = (url) => fs.readFileSync(path.join(ROOT, url, 'index.html'), 'utf8');

const TOOL_PAGES = [
  ...['rebar-weight', 'steel-sections', 'cutting-optimizer', 'bbs-analyzer', 'steel-weight-verification',
    'construction-dictionary', 'smart-rfq-generator', 'rebarplan'].flatMap((s) => [`/tools/${s}/`, `/ar/tools/${s}/`]),
  '/zh/rebar-cutting-optimizer/', '/zh/bbs-analyzer/', '/zh/steel-weight-verification/',
  '/zh/tools/construction-dictionary/', '/zh/tools/smart-rfq-generator/',
];

test('every tool page ends with three related tools in its own language', () => {
  for (const u of TOOL_PAGES) {
    const h = read(u);
    const m = h.match(/<!-- related-tools:start -->([\s\S]*?)<!-- related-tools:end -->\s*<\/main>/);
    assert.ok(m, `${u}: no related tools block before </main>`);
    const links = [...m[1].matchAll(/class="c-row" href="([^"]+)"/g)].map((x) => x[1]);
    assert.equal(links.length, 3, `${u}: expected 3 related tools`);
    assert.ok(!links.includes(u), `${u}: links to itself`);
    const prefix = u.startsWith('/ar/') ? '/ar/' : u.startsWith('/zh/') ? '/zh/' : '/tools/';
    for (const l of links) {
      assert.ok(l.startsWith(prefix), `${u}: ${l} is in another language`);
      assert.ok(fs.existsSync(path.join(ROOT, l, 'index.html')), `${u}: ${l} has no page`);
    }
  }
});

const FILES = {
  'rebar-weight-table-ar.pdf': ['/writing/rebar-weight-table/', '/ar/tools/rebar-weight/'],
  'rebar-weight-table-en.pdf': ['/writing/rebar-weight-table/', '/tools/rebar-weight/'],
  'bbs-sample-en.xlsx': ['/tools/bbs-analyzer/', '/zh/bbs-analyzer/'],
  'bbs-sample-ar.xlsx': ['/ar/tools/bbs-analyzer/'],
};

test('download files exist and are linked from their pages', () => {
  for (const [file, pages] of Object.entries(FILES)) {
    const buf = fs.readFileSync(path.join(ROOT, 'assets/downloads', file));
    assert.equal(buf.subarray(0, 4).toString('latin1'), file.endsWith('.pdf') ? '%PDF' : 'PK\u0003\u0004', file);
    for (const u of pages) assert.ok(read(u).includes(`/assets/downloads/${file}`), `${u} does not link ${file}`);
  }
});

test('sample bar bending schedules open cleanly in the BBS Analyzer', async () => {
  for (const file of ['bbs-sample-en.xlsx', 'bbs-sample-ar.xlsx']) {
    const wb = await X.open(fs.readFileSync(path.join(ROOT, 'assets/downloads', file)));
    const s = await wb.readSheet(0);
    const det = E.detectHeader(s.rows);
    assert.ok(det, `${file}: header not detected`);
    const r = E.analyze(s.rows, { headerRow: det.headerRow, mapping: det.mapping, units: det.units });
    assert.equal(r.ok, true, file);
    assert.equal(r.summary.totals.bars, 96 + 72 + 48 + 320 + 16 + 120 + 48 + 60 + 4, file);
    assert.deepEqual(r.warnings.filter((w) => w.code === 'weightDiff'), [], `${file}: sheet weights differ from nominal`);
  }
});
