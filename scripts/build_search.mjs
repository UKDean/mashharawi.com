// Builds the site search index into ./pagefind/ with Pagefind (MIT).
//
// The index is built at deploy time and is NOT committed (see .gitignore):
// Cloudflare Pages runs the build command
//
//   npm install --no-save --no-package-lock pagefind@1.6.0 && node scripts/build_search.mjs
//
// Locally, run the same command, then serve the folder. The search pages
// (/search/, /ar/search/, /zh/search/) load /pagefind/pagefind-ui.js and
// show links to the tools and notes when the index is missing.
//
// What is indexed: every published index.html (the same folders the tests
// read), except pages marked noindex, so internal tools and the search pages
// themselves stay out. Menus, footers and the quote/tools boxes are left out
// of the text, so results match on each page's own content. Pagefind keeps a
// separate index per <html lang>: English, Arabic and Chinese pages each
// search their own language.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import * as pagefind from 'pagefind';

const require = createRequire(import.meta.url);
const ROOT = path.join(path.dirname(new URL(import.meta.url).pathname), '..');
const { isLocalOnly } = require('../tests/local-only.js');
const SKIP = new Set(['.git', 'node_modules', 'pagefind', 'motion', 'tests', 'scripts', 'notes', '.github', 'docs',
  '.claude', '.site-team', 'valuation-audit', 'assets']);

function pages(dir = ROOT, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { if (!SKIP.has(e.name) && !isLocalOnly(p)) pages(p, out); }
    else if (e.name === 'index.html') out.push(p);
  }
  return out;
}

const { index, errors } = await pagefind.createIndex({
  excludeSelectors: ['header', 'footer', 'nav', '.skip', '.q-band', '.note-tools', '.related-tools', '.q-fab', '.c-search', '.c-label'],
});
if (errors.length) throw new Error(errors.join('\n'));

let added = 0, skipped = 0;
for (const file of pages().sort()) {
  const html = fs.readFileSync(file, 'utf8');
  if (/<meta name="robots" content="[^"]*noindex/.test(html)) { skipped++; continue; }
  const rel = path.relative(ROOT, path.dirname(file)).split(path.sep).join('/');
  const url = rel ? `/${rel}/` : '/';
  const r = await index.addHTMLFile({ url, content: html });
  if (r.errors.length) throw new Error(`${url}: ${r.errors.join('; ')}`);
  added++;
}

const outputPath = path.join(ROOT, 'pagefind');
fs.rmSync(outputPath, { recursive: true, force: true });
const w = await index.writeFiles({ outputPath });
if (w.errors.length) throw new Error(w.errors.join('\n'));
await pagefind.close();
console.log(`search index: ${added} pages, ${skipped} noindex pages skipped -> pagefind/`);
