#!/usr/bin/env python3
"""Add a "Related tools" block to the end of every tool page.

Each tool page links three tools that fit the same job, so a visitor who
finishes one calculation finds the next step. The rows are copied from the
tools index of the same language (tools/, ar/tools/, zh/tools/), so titles,
descriptions and pictures stay the same as on the index and no new wording
is written here.

The block sits between <!-- related-tools:start --> and
<!-- related-tools:end --> just before </main>. Running the script again
replaces it, so edit RELATED or the index rows, then run:

    python3 scripts/related_tools.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# tool -> the three tools to suggest, best fit first
RELATED = {
    "rebar-weight": ["slab-rebar", "cutting-optimizer", "bbs-analyzer"],
    "slab-rebar": ["rebar-weight", "smart-rfq-generator", "rebarplan"],
    "steel-sections": ["rebar-weight", "smart-rfq-generator", "construction-dictionary"],
    "cutting-optimizer": ["bbs-analyzer", "rebar-weight", "rebarplan"],
    "bbs-analyzer": ["cutting-optimizer", "rebar-weight", "smart-rfq-generator"],
    "steel-weight-verification": ["rebar-weight", "bbs-analyzer", "smart-rfq-generator"],
    "construction-dictionary": ["smart-rfq-generator", "bbs-analyzer", "rebar-weight"],
    "smart-rfq-generator": ["rebar-weight", "bbs-analyzer", "cutting-optimizer"],
    "rebarplan": ["cutting-optimizer", "bbs-analyzer", "rebar-weight"],
}

# where each tool lives in each language; Chinese has five of them
ZH_PATH = {
    "cutting-optimizer": "/zh/rebar-cutting-optimizer/",
    "bbs-analyzer": "/zh/bbs-analyzer/",
    "steel-weight-verification": "/zh/steel-weight-verification/",
    "construction-dictionary": "/zh/tools/construction-dictionary/",
    "smart-rfq-generator": "/zh/tools/smart-rfq-generator/",
}
LANGS = {
    "en": ("/tools/", lambda s: f"/tools/{s}/", "Related tools",
           "The next step after this one. They run in your browser too, with no sign-up."),
    "ar": ("/ar/tools/", lambda s: f"/ar/tools/{s}/", "أدوات ذات صلة",
           "الخطوة التالية بعد هذه الأداة. تعمل أيضاً داخل المتصفح، بلا تسجيل."),
    "zh": ("/zh/tools/", ZH_PATH.get, "相关工具",
           "完成这一步之后的下一步。同样在浏览器中运行，无需注册。"),
}

START, END = "<!-- related-tools:start -->", "<!-- related-tools:end -->"
ROW = re.compile(r'<a class="c-row" href="([^"]+)">\s*<span class="c-row__num"[^>]*>[^<]*</span>(.*?)</a>', re.S)


def index_rows(index_url):
    with open(os.path.join(ROOT, index_url.strip("/"), "index.html"), encoding="utf-8") as f:
        return {href: inner.strip() for href, inner in ROW.findall(f.read())}


def block(lang, slug):
    index_url, path_of, head, sub = LANGS[lang]
    rows = index_rows(index_url)
    picks = [p for p in RELATED[slug] if path_of(p) and path_of(p) in rows]
    if lang == "zh":  # fewer Chinese tools: fill up from the ones that exist
        picks += [p for p in ZH_PATH if p != slug and p not in picks]
    out = []
    for i, p in enumerate(picks[:3], 1):
        inner = rows[path_of(p)]
        inner = re.sub(r'sizes="[^"]*"', 'sizes="(max-width:760px) 84px, 168px"', inner)
        out.append(f'        <a class="c-row" href="{path_of(p)}">\n'
                   f'          <span class="c-row__num" aria-hidden="true">0{i}</span>\n'
                   f'          {inner}\n        </a>')
    return (f'{START}\n  <section class="sec related-tools" aria-labelledby="rt-h">\n    <div class="wrap">\n'
            f'      <h2 id="rt-h">{head}</h2>\n      <p class="note-tools__sub">{sub}</p>\n'
            f'      <div class="c-rows">\n' + "\n".join(out) + f'\n      </div>\n    </div>\n  </section>\n{END}\n')


def pages():
    for lang, (_, path_of, _, _) in LANGS.items():
        for slug in RELATED:
            url = path_of(slug)
            if url:
                yield lang, slug, os.path.join(ROOT, url.strip("/"), "index.html")


def main():
    for lang, slug, path in pages():
        with open(path, encoding="utf-8") as f:
            html = f.read()
        html = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n", "", html, flags=re.S)
        assert html.count("</main>") == 1, path
        html = html.replace("</main>", block(lang, slug) + "</main>")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        print("related tools:", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
