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
  'cutting-schedule-en.xlsx': ['/tools/bbs-analyzer/', '/rebar/'],
  'cutting-schedule-ar.xlsx': ['/ar/tools/bbs-analyzer/', '/ar/rebar/'],
  'cutting-schedule-zh.xlsx': ['/zh/bbs-analyzer/', '/zh/rebar/'],
  'rebar-weight-table-zh.pdf': ['/zh/rebar-weight-table/'],
  'rfq-template-en.xlsx': ['/rebar/', '/tools/smart-rfq-generator/'],
  'rfq-template-ar.xlsx': ['/ar/rebar/', '/ar/tools/smart-rfq-generator/'],
  'rfq-template-zh.xlsx': ['/zh/rebar/', '/zh/tools/smart-rfq-generator/', '/zh/rebar-quotation-guide/'],
};

test('download files exist and are linked from their pages', () => {
  for (const [file, pages] of Object.entries(FILES)) {
    const buf = fs.readFileSync(path.join(ROOT, 'assets/downloads', file));
    assert.equal(buf.subarray(0, 4).toString('latin1'), file.endsWith('.pdf') ? '%PDF' : 'PK\u0003\u0004', file);
    for (const u of pages) assert.ok(read(u).includes(`/assets/downloads/${file}`), `${u} does not link ${file}`);
  }
});

/* The bar lines of the sample, written out by hand: diameter (mm), cut length
   (mm), total number of bars. Checked against what the Analyzer extracts. */
const SAMPLE_LINES = [
  [16, 2350, 96], [16, 1850, 72], [20, 3150, 48], [10, 1480, 320], [16, 6450, 16],
  [12, 1950, 120], [12, 5850, 48], [12, 2875, 60], [25, 12000, 4],
];
const DISCLAIMER = {
  'bbs-sample-en.xlsx': 'Educational example only. Not an approved Bar Bending Schedule for construction execution.',
  'bbs-sample-ar.xlsx': 'مثال تعليمي فقط، وليس جدول تفريد معتمداً للتنفيذ الإنشائي.',
};

async function analyzeSample(file) {
  const wb = await X.open(fs.readFileSync(path.join(ROOT, 'assets/downloads', file)));
  assert.deepEqual(wb.sheets, ['BBS'], file);
  const s = await wb.readSheet(0);
  const det = E.detectHeader(s.rows);
  assert.ok(det, `${file}: header not detected`);
  return { s, det, r: E.analyze(s.rows, { headerRow: det.headerRow, mapping: det.mapping, units: det.units }) };
}

for (const file of Object.keys(DISCLAIMER)) {
  test(`${file}: opens in the BBS Analyzer with no issues and the right bar lines`, async () => {
    const { r } = await analyzeSample(file);
    assert.equal(r.ok, true);
    assert.deepEqual(r.issues, [], 'the Analyzer reports rows it cannot read');
    assert.equal(r.excluded.rows, 0, 'rows excluded from the totals');
    assert.equal(r.excluded.overStock.rows, 0, 'cut lengths over 12 m');
    assert.deepEqual(r.warnings.map((w) => w.code), ['multiGrade'], 'only the expected note: Gr60 and Gr80 together');
    assert.equal(r.rows.length, SAMPLE_LINES.length);
    r.rows.forEach((row, i) => {
      const [d, len, qty] = SAMPLE_LINES[i];
      assert.equal(row.diameter, d, `line ${i + 1} diameter`);
      assert.equal(row.lengthMm, len, `line ${i + 1} cut length`);
      assert.equal(row.qty, qty, `line ${i + 1} bars`);
      const kg = 0.006165 * d * d * len / 1000 * qty;
      assert.ok(Math.abs(row.weightKg - kg) < 1e-6, `line ${i + 1} weight ${row.weightKg} vs ${kg}`);
      assert.deepEqual(row.warnings, [], `line ${i + 1}: sheet weight differs from nominal`);
    });
    assert.equal(r.summary.totals.bars, SAMPLE_LINES.reduce((a, x) => a + x[2], 0));
  });

  test(`${file}: title, disclaimer and formula sit above the header, never as bar lines`, async () => {
    const { s, det, r } = await analyzeSample(file);
    const text = (row) => (row || []).filter((v) => v !== null && v !== undefined && v !== '').join(' ');
    const above = s.rows.slice(0, det.headerRow).map(text);
    assert.ok(above.includes(DISCLAIMER[file]), 'disclaimer missing above the header');
    assert.ok(above.some((t) => /0\.006165/.test(t)), 'formula note missing above the header');
    const after = s.rows.slice(det.headerRow + 1).map(text).filter(Boolean);
    assert.equal(after.length, SAMPLE_LINES.length, 'only bar lines may follow the header');
    assert.ok(after.every((t) => !/0\.006165|Educational|تعليمي/.test(t)), 'a note row follows the header');
    assert.ok(r.rows.every((row) => row.row > det.headerRow + 1), 'a line above the header was read as a bar line');
  });
}

/* The blank cutting schedules (scripts/build_downloads.py, build_templates):
   three sheets, a heading the BBS Analyzer recognises, one example line whose
   stored results are right (so a preview shows them before Excel
   recalculates), the approved supply wording and no delivery promise. */
const TEMPLATES = {
  'cutting-schedule-en.xlsx': ['Supply after payment confirmation or LC approval, subject to company procedures, product availability and the agreed delivery schedule.',
    'Cutting to specified lengths is subject to confirmation, and any bending requirements must be confirmed before quotation.'],
  'cutting-schedule-ar.xlsx': ['التوريد بعد تأكيد الدفع أو اعتماد الاعتماد المستندي (LC)، وفق إجراءات الشركة وتوفر المنتج وجدول التسليم المتفق عليه.',
    'قص حسب المقاسات المطلوبة بعد التأكيد، ومتطلبات الثني تُؤكَّد قبل التسعير.'],
  'cutting-schedule-zh.xlsx': ['付款确认或信用证（LC）批准后安排供货，须符合公司流程、产品库存情况及约定的交货计划。', '按指定长度切割须经确认'],
};
for (const [file, wording] of Object.entries(TEMPLATES)) {
  test(`${file}: a blank schedule the BBS Analyzer reads, with the example line worked out`, async () => {
    const wb = await X.open(fs.readFileSync(path.join(ROOT, 'assets/downloads', file)));
    assert.equal(wb.sheets.length, 3, file);
    const s = await wb.readSheet(0);
    const det = E.detectHeader(s.rows);
    assert.ok(det, `${file}: header not detected`);
    for (const k of ['member', 'mark', 'diameter', 'grade', 'shape', 'length', 'nMembers', 'nEach', 'qty', 'totalLength', 'weight']) {
      assert.ok(det.mapping[k] != null, `${file}: no ${k} column`);
    }
    assert.deepEqual(det.units, { length: 'mm', totalLength: 'm', weight: 'kg' });
    const r = E.analyze(s.rows, { headerRow: det.headerRow, mapping: det.mapping, units: det.units });
    assert.equal(r.ok, true);
    assert.deepEqual(r.issues, []);
    assert.equal(r.rows.length, 1, 'only the example line is filled in');
    const row = r.rows[0];
    assert.deepEqual([row.diameter, row.lengthMm, row.qty], [16, 6450, 16]);
    assert.deepEqual(row.warnings, [], 'stored total length or weight differs from nominal');
    const text = (await Promise.all(wb.sheets.map((_, i) => wb.readSheet(i))))
      .flatMap((sh) => sh.rows.flat()).filter((v) => typeof v === 'string').join('\n');
    for (const w of wording) assert.ok(text.includes(w), `${file}: approved wording missing: ${w}`);
    assert.doesNotMatch(text, /immediate|فوري|فورا|立即|现货/i, `${file}: delivery promise`);
    assert.match(text, /0\.006165/, `${file}: formula note missing`);
  });
}

/* The request for quotation templates (build_rfq): one sheet with the
   customer, project and product fields of the Smart RFQ Generator, the
   approved commercial wording, the sales contact the RFQ generator uses
   (assets/rfq/rfq.js CONTACT), no price and no delivery promise. */
const RFQ_FILES = {
  'rfq-template-en.xlsx': ['Supply after payment confirmation or LC approval, subject to company procedures, product availability and the agreed delivery schedule.',
    'Cutting to specified lengths is subject to confirmation, and any bending requirements must be confirmed before quotation.',
    'This document is a request for quotation only.'],
  'rfq-template-ar.xlsx': ['التوريد بعد تأكيد الدفع أو اعتماد الاعتماد المستندي (LC)، وفق إجراءات الشركة وتوفر المنتج وجدول التسليم المتفق عليه.',
    'قص حسب المقاسات المطلوبة بعد التأكيد، ومتطلبات الثني تُؤكَّد قبل التسعير.', 'هذا المستند طلب عرض سعر فقط'],
  'rfq-template-zh.xlsx': ['付款确认或信用证（LC）批准后安排供货，须符合公司流程、产品库存情况及约定的交货计划。', '按指定长度切割须经确认，弯曲要求须在报价前确认。', '本文件仅为询价请求'],
};
const RfqEngine = require('../assets/rfq/rfq.js');
for (const [file, wording] of Object.entries(RFQ_FILES)) {
  test(`${file}: approved wording, the RFQ generator's contact, no price or delivery promise`, async () => {
    const wb = await X.open(fs.readFileSync(path.join(ROOT, 'assets/downloads', file)));
    assert.equal(wb.sheets.length, 1, file);
    const s = await wb.readSheet(0);
    const text = s.rows.flat().filter((v) => typeof v === 'string').join('\n');
    for (const w of wording) assert.ok(text.includes(w), `${file}: approved wording missing: ${w}`);
    assert.ok(text.includes('+966 50 059 0063'), `${file}: WhatsApp number missing`);
    assert.equal(RfqEngine.CONTACT.whatsapp, '966500590063', 'the RFQ generator uses another number');
    assert.ok(text.includes(RfqEngine.CONTACT.email), `${file}: sales email missing`);
    assert.doesNotMatch(text, /immediate|فوري|فورا|立即|现货|SAR|ريال|\bprice per|单价/i, `${file}: price or delivery promise`);
    assert.match(text, /Gr60 \/ Gr80/, `${file}: grade missing`);
  });
}

test('the Chinese weight table PDF names its page as canonical and repeats its rows', () => {
  const h = fs.readFileSync(path.join(ROOT, '_headers'), 'utf8');
  const m = h.match(/^\/assets\/downloads\/rebar-weight-table-zh\.pdf\n((?:[ \t]+.*\n?)+)/m);
  assert.ok(m, 'no _headers rule for the Chinese PDF');
  assert.match(m[1], /Link:\s*<https:\/\/mashharawi\.com\/zh\/rebar-weight-table\/>;\s*rel="canonical"/);
  const page = read('/zh/rebar-weight-table/');
  assert.ok(page.includes('<link rel="canonical" href="https://mashharawi.com/zh/rebar-weight-table/">'));
  // every row of the page's table, as computed for the PDF
  for (const d of [10, 12, 14, 16, 18, 20, 25, 32]) {
    const m1 = 0.006165 * d * d;
    const row = `<td class="num">${d}</td><td class="num">${m1.toFixed(3)}</td><td class="num">${(m1 * 12).toFixed(2)}</td><td class="num strong">${(1000 / (m1 * 12)).toFixed(1)}</td>`;
    assert.ok(page.includes(row), `zh page row ${d} differs from the PDF's arithmetic`);
  }
});

/* Search engines should treat the Arabic weight table PDF as a copy of its
   article (Link rel=canonical in _headers), and every note page carries a
   Home > Notes > note breadcrumb (Home > KAVRO > note for the KAVRO section)
   whose last item is the page's canonical. */
test('the Arabic weight table PDF names its article as canonical', () => {
  const h = fs.readFileSync(path.join(ROOT, '_headers'), 'utf8');
  const m = h.match(/^\/assets\/downloads\/rebar-weight-table-ar\.pdf\n((?:[ \t]+.*\n?)+)/m);
  assert.ok(m, 'no _headers rule for the Arabic PDF');
  const link = m[1].match(/Link:\s*<([^>]+)>;\s*rel="canonical"/);
  assert.ok(link, 'no rel=canonical Link header');
  const url = link[1];
  assert.equal(url, 'https://mashharawi.com/writing/rebar-weight-table/');
  const page = read('/writing/rebar-weight-table/');
  assert.ok(page.includes(`<link rel="canonical" href="${url}">`), 'canonical target is not the article\'s own canonical');
  assert.ok(page.includes('/assets/downloads/rebar-weight-table-ar.pdf'), 'the article does not link the PDF');
});

const KAVRO_SLUGS = new Set(fs.readdirSync(path.join(ROOT, 'notes'))
  .filter((f) => /^\d{4}-\d{2}-\d{2}-.+\.md$/.test(f))
  .filter((f) => /^section:\s*kavro\s*$/m.test(fs.readFileSync(path.join(ROOT, 'notes', f), 'utf8').split(/\n---/)[0]))
  .map((f) => f.slice(11, -3)));

test('every note page has a Home > Notes > note breadcrumb ending at its canonical', () => {
  const dir = path.join(ROOT, 'writing');
  const notes = fs.readdirSync(dir, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => `/writing/${d.name}/`);
  assert.ok(notes.length >= 12, `expected the published notes, found ${notes.length}`);
  for (const u of notes) {
    const h = read(u);
    const blocks = [...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map((x) => JSON.parse(x[1]));
    const bc = blocks.find((b) => b['@type'] === 'BreadcrumbList');
    assert.ok(bc, `${u}: no BreadcrumbList`);
    const items = bc.itemListElement;
    assert.deepEqual(items.map((i) => i.position), [1, 2, 3], u);
    const ar = /<html lang="ar"/.test(h);
    assert.equal(items[0].item, ar ? 'https://mashharawi.com/ar/' : 'https://mashharawi.com/', `${u}: home`);
    // A note kept in a section (front matter "section: kavro") sits under that
    // section's page instead of the notes index.
    const kavro = KAVRO_SLUGS.has(u.split('/')[2]);
    const parent = kavro ? (ar ? 'https://mashharawi.com/ar/kavro/' : 'https://mashharawi.com/kavro/')
      : (ar ? 'https://mashharawi.com/ar/writing/' : 'https://mashharawi.com/writing/');
    assert.equal(items[1].item, parent, `${u}: parent page`);
    assert.equal(items[2].item, 'https://mashharawi.com' + u, `${u}: last item is not the page`);
    const posting = blocks.find((b) => b['@type'] === 'BlogPosting');
    assert.equal(items[2].name, posting.headline, `${u}: breadcrumb name differs from the headline`);
  }
});
