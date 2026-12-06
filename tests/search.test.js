/* Site search (Pagefind). The index itself is built at deploy time by
   scripts/build_search.mjs and is not in the repository, so these checks
   cover what is: the three search pages, their fallback, and the links to
   them. */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const read = (url) => fs.readFileSync(path.join(ROOT, url, 'index.html'), 'utf8');
const SEARCH = { en: '/search/', ar: '/ar/search/', zh: '/zh/search/' };
const HOME = { en: ['/tools/', '/writing/'], ar: ['/ar/tools/', '/ar/writing/'], zh: ['/zh/tools/'] };

test('the three search pages exist, stay out of the index and point to each other', () => {
  for (const [lang, url] of Object.entries(SEARCH)) {
    const h = read(url);
    assert.match(h, /<meta name="robots" content="noindex, follow">/, `${url}: must be noindex`);
    assert.ok(h.includes(`<link rel="canonical" href="https://mashharawi.com${url}">`), `${url}: canonical`);
    for (const other of Object.values(SEARCH)) {
      assert.ok(h.includes(`href="https://mashharawi.com${other}"`), `${url}: missing alternate ${other}`);
    }
    assert.ok(h.includes('<div id="search"></div>'), `${url}: no search box`);
    assert.ok(h.includes("s.src = '/pagefind/pagefind-ui.js'"), `${url}: does not load the index`);
    assert.ok(h.includes('s.onerror'), `${url}: no fallback when the index is missing`);
    for (const fallback of HOME[lang]) assert.ok(h.includes(`href="${fallback}"`), `${url}: fallback lacks ${fallback}`);
    assert.ok(!h.includes('aria-current="page"'), `${url}: a menu item is marked current`);
    // the index is built at deploy time, so no static tag may point into /pagefind/
    assert.ok(!/(?:href|src)="\/pagefind\//.test(h), `${url}: static link into /pagefind/ (missing in the repo)`);
  }
});

test('search pages are not in the sitemap', () => {
  const sm = fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8');
  for (const url of Object.values(SEARCH)) assert.ok(!sm.includes(`https://mashharawi.com${url}<`), url);
});

test('tools and notes indexes link to search in their own language', () => {
  for (const [lang, pages] of Object.entries(HOME)) {
    for (const u of pages) assert.ok(read(u).includes(`href="${SEARCH[lang]}"`), `${u} does not link ${SEARCH[lang]}`);
  }
});

test('the index builder skips noindex pages and leaves menus out of the text', () => {
  const js = fs.readFileSync(path.join(ROOT, 'scripts/build_search.mjs'), 'utf8');
  assert.match(js, /noindex/);
  for (const sel of ['header', 'footer', 'nav', '.q-band', '.related-tools']) assert.ok(js.includes(`'${sel}'`), sel);
  const gi = fs.readFileSync(path.join(ROOT, '.gitignore'), 'utf8');
  assert.match(gi, /^\/pagefind\/$/m, 'the built index must not be committed');
});
