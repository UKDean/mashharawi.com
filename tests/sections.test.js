/* Notes kept out of the rebar stream. A note with "section: kavro" in its
   front matter keeps its URL /writing/<slug>/ and its sitemap entry, but it is
   not in feed.xml (Zapier posts every feed item to LinkedIn, whose readers are
   contractors), not in the notes indexes, and is listed on the KAVRO pages. */
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const file = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const page = (u) => file(path.join(u, 'index.html'));

const notes = fs.readdirSync(path.join(ROOT, 'notes'))
  .filter((f) => /^\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$/.test(f))
  .map((f) => {
    const head = file(path.join('notes', f)).split(/\n---/)[0];
    return { slug: f.slice(11, -3), section: (head.match(/^section:\s*(\S+)\s*$/m) || [])[1] || '' };
  });
const kavro = notes.filter((n) => n.section === 'kavro');
const stream = notes.filter((n) => !n.section);

test('the four QR code notes are in the KAVRO section', () => {
  const slugs = kavro.map((n) => n.slug).sort();
  for (const s of ['check-qr-code-before-opening', 'qr-code-fraud-types', 'qr-code-scam-check', 'qr-code-scams-quishing']) {
    assert.ok(slugs.includes(s), `${s} is not in the KAVRO section`);
  }
  assert.ok(stream.length >= 12, 'the rebar notes are still in the stream');
});

test('feed.xml carries the rebar notes only', () => {
  const links = [...file('feed.xml').matchAll(/<link>https:\/\/mashharawi\.com\/writing\/([^/]+)\/<\/link>/g)].map((m) => m[1]);
  for (const n of kavro) assert.ok(!links.includes(n.slug), `${n.slug} is in feed.xml`);
  for (const n of stream) assert.ok(links.includes(n.slug), `${n.slug} is missing from feed.xml`);
});

test('section notes keep their pages and stay in the sitemap', () => {
  const sm = file('sitemap.xml');
  for (const n of kavro) {
    assert.ok(fs.existsSync(path.join(ROOT, 'writing', n.slug, 'index.html')), `${n.slug}: no page`);
    assert.ok(sm.includes(`<loc>https://mashharawi.com/writing/${n.slug}/</loc>`), `${n.slug}: not in the sitemap`);
  }
});

test('the KAVRO pages list the section notes; the notes indexes do not', () => {
  for (const u of ['/kavro/', '/ar/kavro/']) {
    const h = page(u);
    const block = (h.match(/<!-- section-notes:start -->([\s\S]*?)<!-- section-notes:end -->/) || [])[1];
    assert.ok(block, `${u}: no section notes block`);
    for (const n of kavro) assert.ok(block.includes(`href="/writing/${n.slug}/"`), `${u}: ${n.slug} not listed`);
    assert.ok(h.indexOf('<!-- section-notes:end -->') < h.indexOf('</main>'), `${u}: block outside <main>`);
  }
  for (const u of ['/writing/', '/ar/writing/']) {
    const h = page(u);
    for (const n of kavro) assert.ok(!h.includes(`href="/writing/${n.slug}/"`), `${u}: still lists ${n.slug}`);
    assert.ok(h.includes(u.startsWith('/ar/') ? 'href="/ar/kavro/"' : 'href="/kavro/"'), `${u}: no pointer to the KAVRO page`);
  }
});
