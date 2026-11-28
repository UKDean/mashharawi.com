/* WhatsApp page source. Every WhatsApp link opens Omar's chat with a first
   message naming the page (mwWaLink in assets/site.js), so each inquiry shows
   where it came from. These checks keep that working: a page with the
   WhatsApp Business link must load site.js, and the link builder must name
   the page in the visitor's language. */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { isLocalOnly } = require('./local-only');

const ROOT = path.join(__dirname, '..');
const SKIP = new Set(['.git', 'node_modules', 'motion', 'tests', 'scripts', 'notes', '.github', '.claude']);
const OLD = 'wa.me/message/D6ABM7QFWVSPB1';

function pages(dir = ROOT, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (!SKIP.has(e.name) && !isLocalOnly(p)) pages(p, out); }
    else if (e.name.endsWith('.html')) out.push(p);
  }
  return out;
}

test('every page with the WhatsApp Business link loads site.js', () => {
  const bad = [];
  let n = 0;
  for (const f of pages()) {
    const h = fs.readFileSync(f, 'utf8');
    if (!h.includes(OLD)) continue;
    n++;
    if (!/<script src="\/assets\/site\.js\?v=\d+"/.test(h)) bad.push(path.relative(ROOT, f));
  }
  assert.ok(n >= 40, `expected many pages with WhatsApp links, found ${n}`);
  assert.deepEqual(bad, []);
});

/* run site.js against a tiny fake page and return what mwWaLink builds */
function linkFor(lang, pathname) {
  const anchors = [{ href: 'https://' + OLD }];
  const doc = {
    documentElement: { getAttribute: (k) => (k === 'lang' ? lang : null) },
    getElementById: () => null,
    querySelectorAll: (sel) => (sel.includes(OLD) ? anchors : []),
    addEventListener: () => {},
  };
  const win = { matchMedia: () => ({ matches: false }), addEventListener: () => {} };
  const ctx = { window: win, document: doc, location: { pathname }, IntersectionObserver: function () { this.observe = () => {}; } };
  vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'assets/site.js'), 'utf8'), ctx);
  return { built: win.mwWaLink(), anchor: anchors[0].href };
}

test('WhatsApp link names the page, in the page language', () => {
  for (const [lang, word] of [['ar', 'الصفحة: '], ['en', 'Page: '], ['zh-CN', '页面：']]) {
    const { built, anchor } = linkFor(lang, '/ar/rebar/');
    assert.ok(built.startsWith('https://wa.me/966500590063?text='), built);
    const text = decodeURIComponent(built.split('?text=')[1]);
    assert.ok(text.endsWith(word + '/ar/rebar/'), `${lang}: ${text}`);
    assert.equal(anchor, built, `${lang}: static link not rewritten`);
  }
});
