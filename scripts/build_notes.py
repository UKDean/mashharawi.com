#!/usr/bin/env python3
"""Build notes/*.md into writing/ pages, feed.xml and sitemap.xml.

Source of truth is notes/*.md. Everything in writing/, feed.xml and
sitemap.xml is generated: edit the Markdown, never the output.
Files starting with "_" are ignored. Run: python3 scripts/build_notes.py
"""
import os, re, html, datetime, email.utils, subprocess, markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, AUTHOR = "https://mashharawi.com", "Omar Mashharawi"
NOTES, OUT = os.path.join(ROOT, "notes"), os.path.join(ROOT, "writing")
# Pages that are not built from notes/*.md. Each entry is an English page,
# its Arabic twin, and the priority of each. They are listed here because this
# script writes the whole sitemap: a page added by hand elsewhere and not added
# here disappears from the sitemap on the next notes build.
PAIRS = [
    ("/", "/ar/", "1.0", "0.9"),
    ("/rebar/", "/ar/rebar/", "0.9", "0.9"),
    ("/rebar/riyadh/", "/ar/rebar/riyadh/", "0.8", "0.8"),
    ("/rebar/jeddah/", "/ar/rebar/jeddah/", "0.8", "0.8"),
    ("/tools/", "/ar/tools/", "0.9", "0.8"),
    ("/tools/rebar-weight/", "/ar/tools/rebar-weight/", "0.9", "0.8"),
    ("/tools/steel-sections/", "/ar/tools/steel-sections/", "0.9", "0.8"),
    ("/tools/cutting-optimizer/", "/ar/tools/cutting-optimizer/", "0.9", "0.8"),
    ("/tools/bbs-analyzer/", "/ar/tools/bbs-analyzer/", "0.9", "0.8"),
    ("/tools/steel-weight-verification/", "/ar/tools/steel-weight-verification/", "0.8", "0.7"),
    ("/help/", "/ar/help/", "0.7", "0.6"),
    ("/help/cutting-optimizer/", "/ar/help/cutting-optimizer/", "0.6", "0.5"),
    ("/help/bbs-analyzer/", "/ar/help/bbs-analyzer/", "0.6", "0.5"),
    ("/help/steel-weight-verification/", "/ar/help/steel-weight-verification/", "0.6", "0.5"),
    ("/tools/construction-dictionary/", "/ar/tools/construction-dictionary/", "0.8", "0.7"),
    ("/help/construction-dictionary/", "/ar/help/construction-dictionary/", "0.6", "0.5"),
    ("/tools/smart-rfq-generator/", "/ar/tools/smart-rfq-generator/", "0.8", "0.7"),
    ("/tools/slab-rebar/", "/ar/tools/slab-rebar/", "0.8", "0.8"),
    ("/help/smart-rfq-generator/", "/ar/help/smart-rfq-generator/", "0.6", "0.5"),
    ("/tools/rebarplan/", "/ar/tools/rebarplan/", "0.8", "0.7"),
    ("/tools/openpdfkit/", "/ar/tools/openpdfkit/", "0.8", "0.7"),
    # /tools/approvals/ and /contract-check/ are internal tools: noindex, kept live, left out of the sitemap.
    ("/kavro/", "/ar/kavro/", "0.8", "0.7"),
    ("/kavro/support/", "/ar/kavro/support/", "0.4", "0.3"),
    ("/kavro/open-source/", "/ar/kavro/open-source/", "0.4", "0.3"),
    ("/kavro/privacy/", "/ar/kavro/privacy/", "0.3", "0.3"),
    ("/kavro/terms/", "/ar/kavro/terms/", "0.3", "0.3"),
    ("/kavro/privacy-choices/", "/ar/kavro/privacy-choices/", "0.3", "0.3"),
    ("/kavro/cookies/", "/ar/kavro/cookies/", "0.3", "0.3"),
    ("/kavro/disclaimer/", "/ar/kavro/disclaimer/", "0.3", "0.3"),
    ("/about/", "/ar/about/", "0.7", "0.6"),
    # Research summary pages: hand-written, in the sitemap, kept out of feed.xml
    # (feed.xml is built from notes/*.md only) so Zapier does not post them.
    ("/research/", "/ar/research/", "0.6", "0.5"),
    ("/research/grade-80-vs-grade-60/", "/ar/research/grade-80-vs-grade-60/", "0.8", "0.7"),
    ("/contact/", "/ar/contact/", "0.5", "0.4"),
    ("/privacy/", "/ar/privacy/", "0.3", "0.3"),
]
# Pages with no English/Arabic twin (Arabic-only, or vice versa) — same
# "listed here or it vanishes from the sitemap" rule as PAIRS above.
SINGLES = [
]
# Simplified Chinese pages (for Chinese contractors in Saudi Arabia). ZH_TWINS
# gives the English page a Chinese page translates, so both carry hreflang
# alternates; ZH_PAGES lists every Chinese page and its priority. Same rule:
# a page not listed here disappears from the sitemap on the next build.
ZH_TWINS = {"/": "/zh/", "/rebar/": "/zh/rebar/", "/tools/": "/zh/tools/", "/tools/cutting-optimizer/": "/zh/rebar-cutting-optimizer/", "/tools/bbs-analyzer/": "/zh/bbs-analyzer/", "/tools/steel-weight-verification/": "/zh/steel-weight-verification/", "/help/": "/zh/help/", "/help/cutting-optimizer/": "/zh/help/cutting-optimizer/", "/help/bbs-analyzer/": "/zh/help/bbs-analyzer/", "/help/steel-weight-verification/": "/zh/help/steel-weight-verification/", "/tools/construction-dictionary/": "/zh/tools/construction-dictionary/", "/help/construction-dictionary/": "/zh/help/construction-dictionary/", "/tools/smart-rfq-generator/": "/zh/tools/smart-rfq-generator/", "/help/smart-rfq-generator/": "/zh/help/smart-rfq-generator/"}
ZH_PAGES = [
    ("/zh/", "0.8"),
    ("/zh/rebar/", "0.9"),
    ("/zh/rebar-cutting-bending/", "0.8"),
    ("/zh/rebar-weight-table/", "0.8"),
    ("/zh/tools/", "0.7"),
    ("/zh/rebar-cutting-optimizer/", "0.8"),
    ("/zh/bbs-analyzer/", "0.8"),
    ("/zh/steel-weight-verification/", "0.7"),
    ("/zh/help/", "0.6"),
    ("/zh/help/cutting-optimizer/", "0.5"),
    ("/zh/help/bbs-analyzer/", "0.5"),
    ("/zh/help/steel-weight-verification/", "0.5"),
    ("/zh/tools/construction-dictionary/", "0.7"),
    ("/zh/help/construction-dictionary/", "0.5"),
    ("/zh/tools/smart-rfq-generator/", "0.7"),
    ("/zh/help/smart-rfq-generator/", "0.5"),
    ("/zh/epoxy-coated-rebar/", "0.7"),
    ("/zh/rebar-quotation-guide/", "0.7"),
    ("/zh/hrb400-vs-astm-a615/", "0.8"),
    ("/zh/rebar-procurement-saudi/", "0.8"),
    ("/zh/rebar-price-saudi/", "0.7"),
    ("/zh/rebar-site-inspection/", "0.7"),
    ("/zh/rebar-size-substitution-saudi/", "0.7"),
    ("/zh/rebar-submittal-rejection-saudi/", "0.7"),
]
F_EN = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@200..500'
        '&display=swap">')
F_AR = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@200;300;400;500'
        '&family=Inter:wght@200..500&display=swap">')

# Notes outside the rebar stream. Front matter "section: kavro" keeps a note at
# /writing/<slug>/ (same URL, still in the sitemap) but takes it out of
# feed.xml, which Zapier posts to LinkedIn for contractors, and out of the
# notes indexes. Its breadcrumb and back link point to the section's page,
# which lists it between the section's markers.
SECTIONS = {
    "kavro": dict(
        name="KAVRO",
        page={"en": "/kavro/", "ar": "/ar/kavro/"},
        heading={"en": "Articles on QR code safety", "ar": "مقالات عن أمان رموز QR"},
        back={"en": "All KAVRO articles", "ar": "كل مقالات KAVRO"},
        other={"en": "(in Arabic)", "ar": "(بالإنجليزية)"},
        pointer={"en": 'Notes on QR code safety are on the <a href="/kavro/">KAVRO page</a>.',
                 "ar": 'مقالات أمان رموز QR في <a href="/ar/kavro/">صفحة KAVRO</a>.'},
    ),
}


def parse(path):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", open(path, encoding="utf-8").read(), re.S)
    if not m:
        raise SystemExit(os.path.basename(path) + ": missing front matter")
    meta, body = {}, m.group(2).strip()
    for line in m.group(1).splitlines():
        if line.strip() and ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    for r in ("title", "date", "summary"):
        if not meta.get(r):
            raise SystemExit(os.path.basename(path) + ": '" + r + "' is required")
    if not body:
        raise SystemExit(os.path.basename(path) + ": empty body")
    try:
        meta["dt"] = datetime.date.fromisoformat(meta["date"])
    except ValueError:
        raise SystemExit(os.path.basename(path) + ": date must be YYYY-MM-DD")
    meta["lang"] = meta.get("lang", "en").lower()
    if meta["lang"] not in ("en", "ar"):
        raise SystemExit(os.path.basename(path) + ": lang must be en or ar")
    meta["dir"] = "rtl" if meta["lang"] == "ar" else "ltr"
    meta["section"] = meta.get("section", "").lower()
    if meta["section"] and meta["section"] not in SECTIONS:
        raise SystemExit(os.path.basename(path) + ": section must be one of " + ", ".join(SECTIONS))
    # Optional "updated: YYYY-MM-DD" after a real content revision: becomes
    # dateModified, the sitemap lastmod and a visible "updated" line.
    if meta.get("updated"):
        try:
            datetime.date.fromisoformat(meta["updated"])
        except ValueError:
            raise SystemExit(os.path.basename(path) + ": updated must be YYYY-MM-DD")
    meta["modified"] = max(meta["date"], meta.get("updated") or meta["date"])
    meta["slug"] = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", os.path.basename(path)[:-3])
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", meta["slug"]):
        raise SystemExit(os.path.basename(path) + ": name must be YYYY-MM-DD-lower-with-hyphens.md")
    meta["url"] = SITE + "/writing/" + meta["slug"] + "/"
    meta["body"] = markdown.markdown(body, extensions=["extra", "sane_lists", "smarty"])
    return meta


# Rebar quotation band shown at the end of every note, and the WhatsApp button.
# Facts here are only what Omar stated about Al Rajhi Steel's supply.
_WA = "https://wa.me/message/D6ABM7QFWVSPB1"
def quote_band(lang):
    from urllib.parse import quote as q
    if lang == "ar":
        link = _WA
        return ("""  <section class="q-band" aria-labelledby="qb-h">
    <div class="wrap">
      <p class="q-eyebrow">توريد حديد التسليح · الراجحي للحديد</p>
      <h2 id="qb-h">تحتاج حديد تسليح لمشروعك؟</h2>
      <p>أنا رئيس قسم في الراجحي للحديد. أرسل لي المقاسات والكميات أو جدول التفريد، وأرجع لك بعرض سعر.</p>
      <ul class="q-facts">
        <li>المقاسات 10، 12، 14، 16، 18، 20، 25، 32 مم &middot; طول 12 م</li><li>Grade 60 و Grade 80</li><li>يتوفر حديد تسليح مدهون بالإيبوكسي</li><li>شهادات المطحنة (MTC) للمقاسات والدرجة المطلوبة</li><li>القص حسب الأطوال المحددة، بعد التأكيد</li><li>تأكيد متطلبات الثني قبل عرض السعر</li><li>التوريد بعد تأكيد الدفع أو اعتماد الاعتماد المستندي (LC)، وفق إجراءات الشركة وتوفر المنتج وجدول التسليم المتفق عليه</li>
      </ul>
      <div class="q-actions">
        <a class="q-btn q-btn--wa" href="https://wa.me/message/D6ABM7QFWVSPB1" target="_blank" rel="noopener">تواصل على واتساب</a>
        <a class="q-btn q-btn--line" href="/ar/rebar/">تفاصيل التوريد</a>
      </div>
    </div>
  </section>""")
    link = _WA
    return ("""  <section class="q-band" aria-labelledby="qb-h">
    <div class="wrap">
      <p class="q-eyebrow">Rebar supply · Al Rajhi Steel</p>
      <h2 id="qb-h">Need reinforcing steel for a project?</h2>
      <p>I am a Section Head at Al Rajhi Steel. Send me the sizes and quantities, or the bar bending schedule, and I will come back with a quotation.</p>
      <ul class="q-facts">
        <li>Sizes 10, 12, 14, 16, 18, 20, 25 and 32 mm &middot; 12 m bars</li><li>Grade 60 and Grade 80</li><li>Epoxy-coated rebar available</li><li>Mill test certificates (MTC) for the sizes and grade ordered</li><li>Cutting to specified lengths, subject to confirmation</li><li>Bending requirements confirmed before quotation</li><li>Supply after payment confirmation or LC approval, subject to company procedures, product availability and the agreed delivery schedule</li>
      </ul>
      <div class="q-actions">
        <a class="q-btn q-btn--wa" href="https://wa.me/message/D6ABM7QFWVSPB1" target="_blank" rel="noopener">Message on WhatsApp</a>
        <a class="q-btn q-btn--line" href="/rebar/">Supply details</a>
      </div>
    </div>
  </section>""")


def shell(lang, d, title, desc, canon, body, head="", robots=None, fonts=None, og_image=None):
    e = html.escape
    f = fonts or (F_AR if lang == "ar" else F_EN)
    home = "/ar/" if lang == "ar" else "/"
    skip = "تخطَّ إلى المحتوى" if lang == "ar" else "Skip to content"
    brand = "عمر المشهراوي" if lang == "ar" else "Omar Mashharawi"
    writing = "/ar/writing/" if lang == "ar" else "/writing/"
    navl = "الرئيسية" if lang == "ar" else "Main"
    menul = "القائمة" if lang == "ar" else "Menu"
    quote = ("ملاحظات عن الأوزان والسماحيات وما يصل إلى الفاتورة." if lang == "ar"
             else "Notes on weights, tolerances and what ends up on the invoice.")
    more = "كل المقالات ←" if lang == "ar" else "All writing &rarr;"
    if lang == "ar":
        items = [("نبذة", "/ar/about/", ""), ("الخبرة", "/ar/#experience", ""), ("الأدوات", "/ar/tools/", ""),
                 ("المقالات", "/ar/writing/", ' aria-current="page"'), ("أبحاث", "/ar/research/", ""),
                 ("تواصل", "/ar/contact/", "")]
        lang_link = '<a href="/" hreflang="en" lang="en" class="c-header__lang">English</a>'
    else:
        items = [("About", "/about/", ""), ("Experience", "/#experience", ""), ("Tools", "/tools/", ""),
                 ("Writing", "/writing/", ' aria-current="page"'), ("Research", "/research/", ""),
                 ("Contact", "/contact/", "")]
        lang_link = '<a href="/ar/" hreflang="ar" lang="ar" class="c-header__lang">العربية</a>'
    nav = "\n    ".join('<a href="' + h + '"' + c + '>' + t + '</a>' for t, h, c in items) + "\n    " + lang_link + "\n    " + '<a href="/zh/" hreflang="zh-Hans" lang="zh-Hans" class="c-header__lang">中文</a>'
    rob = '<meta name="robots" content="' + robots + '">' if robots else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="{AUTHOR}">
{rob}
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#0A0A0A">
<meta property="og:type" content="article">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{og_image or (SITE + '/og-noir' + ('-ar' if lang == 'ar' else '') + '.jpg')}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="{AUTHOR} notes" href="{SITE}/feed.xml">
<link rel="stylesheet" href="/assets/site.css?v=20261211">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{f}
<link rel="icon" href="/favicon.ico?v=20261024" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=20261024">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png?v=20261024">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=20261024">
{head}<script type="speculationrules">{{"prefetch":[{{"where":{{"and":[{{"href_matches":"/*"}},{{"not":{{"href_matches":"/cdn-cgi/*"}}}}]}},"eagerness":"moderate"}}]}}</script>
</head>
<body>
<a class="skip" href="#main">{skip}</a>
<header class="c-header c-header--solid">
  <a class="c-header__name" href="{home}"><img class="c-header__mark" src="/assets/brand/mark-64.png" width="32" height="32" alt="">{brand}</a>
  <nav class="c-header__nav" aria-label="{navl}">
    {nav}
  </nav>
  <button class="c-header__menu" type="button" aria-label="{menul}" aria-expanded="false"><span></span><span></span></button>
</header>
<main id="main">
{body}
{quote_band(lang)}
</main>
<footer class="c-footer">
  <div class="c-footer__quote">
    <p>{quote}</p>
    <a class="c-label" href="{writing}">{more}</a>
  </div>
  <div class="c-footer__base">
    <span>&copy; <span id="yr">{datetime.date.today().year}</span> {brand}</span>
    <a href="mailto:info@mashharawi.com">info@mashharawi.com</a>
    <a href="{'/ar/about/' if lang == 'ar' else '/about/'}">{'نبذة' if lang == 'ar' else 'About'}</a>
    <a href="{'/ar/contact/' if lang == 'ar' else '/contact/'}">{'تواصل' if lang == 'ar' else 'Contact'}</a>
    <a href="{'/ar/privacy/' if lang == 'ar' else '/privacy/'}">{'الخصوصية' if lang == 'ar' else 'Privacy'}</a>
  </div>
</footer>
<script src="/assets/site.js?v=20261128" defer></script>
</body>
</html>
"""


def jstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


# Tools box at the end of every note: the two tools that fit the subject best,
# then the RFQ generator, so a reader who came from search can act on it.
_TOOLS = {
    "rfq": ("smart-rfq-generator", "engineers",
            ("Smart RFQ generator", "Prepare a clear rebar request for quotation, then print it or send it."),
            ("منشئ طلب عرض السعر", "جهّز طلب عرض سعر حديد تسليح واضحاً، ثم اطبعه أو أرسله.")),
    "slab": ("slab-rebar", None,
             ("Slab rebar calculator", "Tonnes of rebar for a solid slab from its area and mesh, with 12 m bars."),
             ("حاسبة حديد السقف", "طنّية حديد السقف من المساحة والقطر والمسافة، مع أسياخ 12 م لكل قطر.")),
    "weight": ("rebar-weight", None,
               ("Reinforcing steel weight", "Diameter to kilos per metre, per bar and per tonne."),
               ("وزن حديد التسليح", "من القطر إلى الكيلو للمتر والسيخ والطن.")),
    "verify": ("steel-weight-verification", "macro",
               ("Steel weight verification", "Compare a weighed sample with its nominal weight, in kg and %."),
               ("التحقق من وزن الحديد", "قارن وزن عينة الحديد المقاس بوزنها الاسمي، بالكيلو والنسبة.")),
    "bbs": ("bbs-analyzer", "columns",
            ("BBS Analyzer", "Open a bar bending schedule from Excel or CSV: bars, length and weight by diameter."),
            ("محلل جدول التفريد", "افتح جدول التفريد من إكسل أو CSV: الأعداد والأطوال والأوزان حسب القطر.")),
    "cut": ("cutting-optimizer", "sparks",
            ("Rebar cutting optimizer", "Cutting patterns from 12 m bars, the waste and the tonnes to order."),
            ("تحسين قص حديد التسليح", "خطة القص من أسياخ 12 م، ونسبة الهالك، والطن المطلوب لكل قطر.")),
    "sections": ("steel-sections", None,
                 ("Steel section weight", "182 sizes of IPE, HEA, HEB, UPN and angles, plus pipe and tube."),
                 ("أوزان المقاطع الحديدية", "182 مقاساً من IPE وHEA وHEB وUPN والزوايا، ومعها المواسير.")),
    "dict": ("construction-dictionary", "rebar-site",
             ("Construction dictionary", "189 site terms in English, Arabic and Chinese, with short definitions."),
             ("قاموس مصطلحات البناء", "189 مصطلحاً للموقع بالعربية والإنجليزية والصينية، مع تعريف مختصر.")),
}
_TOOL_WORDS = {
    "slab": r"سقف|السقف|بلاطة|البلاطة|slab",
    "weight": r"وزن|أوزان|الطن|طن|أسياخ|weight|tonne|tolerance",
    "verify": r"تفاوت|هامش|سماحية|tolerance|weigh|ميزان",
    "bbs": r"تفريد|BBS|bar bending schedule|bending schedule",
    "cut": r"طول القص|القص|هالك|cut length|cutting|waste|offcut",
    "sections": r"IPE|HEA|HEB|UPN|كمرات|مقاطع|sections?",
    "dict": r"مصطلح|terminolog|中文|بالصينية|Chinese",
}
_LEGACY_IMG = {"slab-rebar": ("/assets/img/rebar-yard-800.webp", 800, 436),
               "rebar-weight": ("/assets/img/rebar-bundle-800.webp", 800, 447),
               "steel-sections": ("/assets/img/rebar-yard-800.webp", 800, 436)}


_STOCK_SIZE = {"engineers": (1400, 933), "sparks": (1400, 1050), "columns": (800, 583),
               "macro": (1400, 933), "rebar-site": (900, 720)}


def _stock_img(name):
    w, h = _STOCK_SIZE[name]
    widths = [x for x in (320, 480, 640, 800)
              if os.path.exists(os.path.join(ROOT, "assets", "img", "stock", f"{name}-{x}w.webp"))]
    srcset = ", ".join([f"/assets/img/stock/{name}-{x}w.webp {x}w" for x in widths] + [f"/assets/img/stock/{name}.webp {w}w"])
    return f'<img src="/assets/img/stock/{name}-640w.webp" srcset="{srcset}" sizes="(max-width:760px) 84px, 168px" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'


def tools_box(n):
    text = " ".join([n["title"], n["summary"], n["slug"], re.sub(r"<[^>]+>", " ", n["body"])])
    score = {k: len(re.findall(p, text, re.I)) for k, p in _TOOL_WORDS.items()}
    picks = [k for k, s in sorted(score.items(), key=lambda kv: -kv[1]) if s > 0][:2]
    for k in ("weight", "bbs"):
        if len(picks) < 2 and k not in picks:
            picks.append(k)
    picks.append("rfq")
    ar = n["lang"] == "ar"
    base = "/ar/tools/" if ar else "/tools/"
    rows = []
    for i, k in enumerate(picks, 1):
        slug, img, en, arx = _TOOLS[k]
        title, desc = arx if ar else en
        if img:
            pic = _stock_img(img)
        else:
            src, w, h = _LEGACY_IMG[slug]
            pic = f'<img src="{src}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async">'
        rows.append(f'          <a class="c-row" href="{base}{slug}/">\n'
                    f'            <span class="c-row__num" aria-hidden="true">0{i}</span>\n'
                    f'            <span><span class="c-row__title">{title}</span><span class="c-row__desc">{desc}</span></span>\n'
                    f'            <span class="c-row__thumb">{pic}</span>\n'
                    f'          </a>')
    head = "أدوات مجانية لهذا الموضوع" if ar else "Free tools for this topic"
    sub = ("تعمل داخل المتصفح، بلا تسجيل، ولا يُحفظ أي شيء تدخله." if ar
           else "They run in your browser, with no sign-up, and keep nothing you enter.")
    return (f'      <section class="note-tools" aria-labelledby="nt-h">\n'
            f'        <h2 id="nt-h">{head}</h2>\n        <p class="note-tools__sub">{sub}</p>\n'
            f'        <div class="c-rows">\n' + "\n".join(rows) + '\n        </div>\n      </section>\n')


def note_page(n):
    e = html.escape
    label = "مقال" if n["lang"] == "ar" else "Note"
    alln = "كل المقالات" if n["lang"] == "ar" else "All notes"
    upd = ""
    if n["modified"] != n["date"]:
        upd = (" &middot; " + ("آخر تحديث" if n["lang"] == "ar" else "Updated") +
               ' <time datetime="' + n["modified"] + '">' + n["modified"] + "</time>")
    # Optional front matter "image: /assets/img/notes/<slug>.jpg" becomes the
    # share image (LinkedIn, WhatsApp, X); notes without one keep og-noir.
    og = SITE + n["image"] if n.get("image", "").startswith("/") else None
    ld = ('<script type="application/ld+json">\n{\n'
          '  "@context": "https://schema.org",\n  "@type": "BlogPosting",\n'
          '  "headline": ' + jstr(n["title"]) + ',\n'
          '  "description": ' + jstr(n["summary"]) + ',\n'
          '  "datePublished": "' + n["date"] + '",\n'
          '  "dateModified": "' + n["modified"] + '",\n'
          + ('  "image": "' + og + '",\n' if og else '') +
          '  "inLanguage": "' + n["lang"] + '",\n'
          '  "mainEntityOfPage": "' + n["url"] + '",\n'
          '  "author": { "@type": "Person", "name": "' + AUTHOR + '", "url": "' + SITE + '/" },\n'
          '  "publisher": { "@type": "Person", "name": "' + AUTHOR + '", "url": "' + SITE + '/" }\n'
          '}\n</script>\n')
    # Breadcrumb trail for search results: Home > Notes > this note (Home >
    # the section's page for a note in a section), in the note's language. The
    # page shows the same path: the brand link and the back link.
    ar = n["lang"] == "ar"
    sec = SECTIONS.get(n["section"])
    if sec:
        back = (sec["page"][n["lang"]], sec["back"][n["lang"]])
        parent = (sec["name"], SITE + back[0])
    else:
        back = ("/ar/writing/" if ar else "/writing/", alln)
        parent = ("المقالات" if ar else "Notes", SITE + back[0])
    crumbs = [("الرئيسية" if ar else "Home", SITE + ("/ar/" if ar else "/")),
              parent,
              (n["title"], n["url"])]
    ld += ('<script type="application/ld+json">\n{\n'
           '  "@context": "https://schema.org",\n  "@type": "BreadcrumbList",\n'
           '  "itemListElement": [\n' +
           ",\n".join('    { "@type": "ListItem", "position": %d, "name": %s, "item": "%s" }' % (i, jstr(nm), u)
                      for i, (nm, u) in enumerate(crumbs, 1)) +
           '\n  ]\n}\n</script>\n')
    body = f"""  <article class="sec note c-note">
    <div class="wrap">
      <p class="c-label">{label} &middot; <time datetime="{n['date']}">{n['date']}</time>{upd}</p>
      <h1 class="c-note__title">{e(n['title'])}</h1>
      <p class="c-note__lead">{e(n['summary'])}</p>
      <div class="prose c-prose">
{n['body']}
      </div>
{tools_box(n)}      <p class="note-back"><a href="{back[0]}">{'&rarr;' if n['lang'] == 'ar' else '&larr;'} {back[1]}</a></p>
    </div>
  </article>"""
    # Add the author suffix only while the full title fits Google's ~65 characters.
    full = n["title"] + " — " + ("عمر المشهراوي" if n["lang"] == "ar" else AUTHOR)
    title = full if len(full) <= 65 else n["title"]
    return shell(n["lang"], n["dir"], title, n["summary"], n["url"], body, ld, og_image=og)


_IN_USE = set()


def pointers(lang):
    """One line per section that has notes, under the notes index, so a reader
    of /writing/ still finds the notes kept off it."""
    return "".join('      <p class="muted">' + SECTIONS[k]["pointer"][lang] + '</p>\n'
                   for k in SECTIONS if k in _IN_USE)


def section_block(key, lang, notes):
    """The list of a section's notes on its page: notes in the page's language
    first, the others marked with their language."""
    e, sec = html.escape, SECTIONS[key]
    ordered = [n for n in notes if n["lang"] == lang] + [n for n in notes if n["lang"] != lang]
    items = "".join(
        '<li class="card" lang="' + n["lang"] + '" dir="' + n["dir"] + '"><h3><a href="/writing/' + n["slug"] + '/">'
        + e(n["title"]) + '</a></h3><p>' + e(n["summary"])
        + ('' if n["lang"] == lang else ' <i lang="' + lang + '">' + sec["other"][lang] + '</i>') + '</p></li>'
        for n in ordered)
    return ('<!-- section-notes:start -->\n<section class="section" id="articles"><h2>' + sec["heading"][lang]
            + '</h2><ul class="grid">' + items + '</ul></section>\n<!-- section-notes:end -->\n')


def section_page(key, lang, notes):
    """Write the section's note list into its hand-written page: between the
    markers if they are there, otherwise just before </main>."""
    path = os.path.join(ROOT, SECTIONS[key]["page"][lang].strip("/"), "index.html")
    page = open(path, encoding="utf-8").read()
    block = section_block(key, lang, notes)
    m = re.search(r"<!-- section-notes:start -->.*?<!-- section-notes:end -->\n", page, re.S)
    if m:
        page = page[:m.start()] + block + page[m.end():]
    elif page.count("</main>") == 1:
        page = page.replace("</main>", block + "</main>", 1)
    else:
        raise SystemExit(SECTIONS[key]["page"][lang] + ": no </main> to put the section notes before")
    write(path, page)


def index_page(notes):
    e = html.escape
    intro = ("Short pieces on the commercial side of steel, and on the software and "
             "automation that sit next to it.")
    if notes:
        intro += " Published here first, then shared on LinkedIn."
        rows = "\n".join(
            '        <li>\n'
            '          <a href="/writing/' + n["slug"] + '/" lang="' + n["lang"] + '" dir="' + n["dir"] + '">\n'
            '            <span class="note-date"><time datetime="' + n["date"] + '">' + n["date"] + '</time></span>\n'
            '            <span class="note-text"><b>' + e(n["title"]) + '</b><span>' + e(n["summary"]) + '</span></span>\n'
            '          </a>\n        </li>' for n in notes)
        listing = '      <ul class="note-list c-notes">\n' + rows + '\n      </ul>'
        robots = None
    else:
        listing = ('      <p class="muted">The first note has not been published yet. '
                   'Add a Markdown file under <code>notes/</code> and it appears here automatically.</p>')
        robots = "noindex, follow"
    body = f"""  <section class="sec c-tool">
    <div class="wrap">
      <div class="c-tool__head">
        <div>
          <p class="c-label">Writing</p>
          <h1 class="c-tool__title">Notes</h1>
        </div>
        <p class="c-tool__lead">{intro}</p>
      </div>
{listing}
{pointers("en")}      <p class="note-back"><a href="/search/">Search</a> &middot; <a href="/feed.xml">RSS feed</a> &middot; <a href="https://www.linkedin.com/in/mashharawi" target="_blank" rel="noopener me">LinkedIn</a></p>
    </div>
  </section>"""
    fonts = F_AR if any(n["lang"] == "ar" for n in notes) else F_EN
    return shell("en", "ltr", "Notes — " + AUTHOR,
                 "Notes on rebar and steel in Saudi Arabia by Omar Mashharawi: weight tables, bars per tonne, slab and villa quantities, cut lengths, grades and pricing.",
                 SITE + "/writing/", body, robots=robots, fonts=fonts)


def index_page_ar(notes):
    """The Arabic notes index at /ar/writing/: every note, Arabic first, with
    English notes marked so a reader knows before clicking."""
    e = html.escape
    ordered = [n for n in notes if n["lang"] == "ar"] + [n for n in notes if n["lang"] != "ar"]
    intro = "مقالات قصيرة عن الجانب التجاري للحديد، وعن البرمجيات والأتمتة التي ترافقه. تُنشر هنا أولاً، ثم تُشارَك على LinkedIn."
    rows = "\n".join(
        '        <li>\n'
        '          <a href="/writing/' + n["slug"] + '/" lang="' + n["lang"] + '" dir="' + n["dir"] + '">\n'
        '            <span class="note-date"><time datetime="' + n["date"] + '">' + n["date"] + '</time></span>\n'
        '            <span class="note-text"><b>' + e(n["title"]) + '</b><span>' + e(n["summary"])
        + ('' if n["lang"] == "ar" else ' <i lang="ar" dir="rtl">(بالإنجليزية)</i>') + '</span></span>\n'
        '          </a>\n        </li>' for n in ordered)
    body = f"""  <section class="sec c-tool">
    <div class="wrap">
      <div class="c-tool__head">
        <div>
          <p class="c-label">الكتابة</p>
          <h1 class="c-tool__title">المقالات</h1>
        </div>
        <p class="c-tool__lead">{intro}</p>
      </div>
      <ul class="note-list c-notes">
{rows}
      </ul>
{pointers("ar")}      <p class="note-back"><a href="/ar/search/">البحث</a> &middot; <a href="/feed.xml">RSS</a> &middot; <a href="https://www.linkedin.com/in/mashharawi" target="_blank" rel="noopener me">LinkedIn</a></p>
    </div>
  </section>"""
    return shell("ar", "rtl", "المقالات — عمر المشهراوي",
                 "مقالات عمر المشهراوي عن حديد التسليح في السعودية: جداول الأوزان، عدد الأسياخ في الطن، كميات حديد الأسقف والفلل، طول القص، الدرجات، شهادات المصنع والأسعار.",
                 SITE + "/ar/writing/", body, fonts=F_AR)


def rss(notes):
    esc = lambda s: html.escape(s, quote=False)
    now = email.utils.format_datetime(datetime.datetime.now(datetime.timezone.utc))
    items = "\n".join(
        '    <item>\n      <title>' + esc(n["title"]) + '</title>\n'
        '      <link>' + n["url"] + '</link>\n'
        '      <guid isPermaLink="true">' + n["url"] + '</guid>\n'
        '      <pubDate>' + email.utils.format_datetime(datetime.datetime.combine(
            n["dt"], datetime.time(9, 0), datetime.timezone.utc)) + '</pubDate>\n'
        '      <description>' + esc(n["summary"]) + '</description>\n    </item>' for n in notes)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n  <channel>\n'
            '    <title>' + AUTHOR + ' — Notes</title>\n'
            '    <link>' + SITE + '/writing/</link>\n'
            '    <atom:link href="' + SITE + '/feed.xml" rel="self" type="application/rss+xml"/>\n'
            '    <description>Notes on commercial steel, software and automation.</description>\n'
            '    <language>en</language>\n    <lastBuildDate>' + now + '</lastBuildDate>\n'
            + items + '\n  </channel>\n</rss>\n')


def _git(*args):
    try:
        return subprocess.run(["git", "-C", ROOT] + list(args), capture_output=True,
                              text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


_SHALLOW = []


def lastmod(path):
    """Sitemap <lastmod> line for a hand-written page: the date of the last git
    commit that touched its index.html. Empty (no lastmod) when there is no git
    history to ask, or when the clone is shallow, where every file would wrongly
    report the date of the single fetched commit."""
    if not _SHALLOW:
        _SHALLOW.append(_git("rev-parse", "--is-shallow-repository") != "false")
    if _SHALLOW[0]:
        return ""
    rel = os.path.join(path.strip("/"), "index.html")
    if not os.path.exists(os.path.join(ROOT, rel)):
        return ""
    day = _git("log", "-1", "--format=%cs", "--", rel)
    return '    <lastmod>' + day + '</lastmod>\n' if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) else ""


def sitemap(notes):
    rows = []
    for en_path, ar_path, en_pri, ar_pri in PAIRS:
        en, ar = SITE + en_path, SITE + ar_path
        alts = ('    <xhtml:link rel="alternate" hreflang="en" href="' + en + '"/>\n'
                '    <xhtml:link rel="alternate" hreflang="ar" href="' + ar + '"/>\n'
                + ('    <xhtml:link rel="alternate" hreflang="zh-Hans" href="' + SITE + ZH_TWINS[en_path] + '"/>\n'
                   if en_path in ZH_TWINS else '') +
                '    <xhtml:link rel="alternate" hreflang="x-default" href="' + en + '"/>\n')
        locs = ((en, en_pri, en_path), (ar, ar_pri, ar_path))
        if en_path in ZH_TWINS:
            locs += ((SITE + ZH_TWINS[en_path], dict(ZH_PAGES)[ZH_TWINS[en_path]], ZH_TWINS[en_path]),)
        for loc, pri, path in locs:
            rows.append('  <url>\n    <loc>' + loc + '</loc>\n' + alts + lastmod(path) +
                        '    <changefreq>monthly</changefreq>\n    <priority>' + pri + '</priority>\n  </url>')
    twinned = set(ZH_TWINS.values())
    for path, pri in ZH_PAGES:
        if path in twinned:
            continue
        rows.append('  <url>\n    <loc>' + SITE + path + '</loc>\n'
                    '    <xhtml:link rel="alternate" hreflang="zh-Hans" href="' + SITE + path + '"/>\n'
                    + lastmod(path) +
                    '    <changefreq>monthly</changefreq>\n    <priority>' + pri + '</priority>\n  </url>')
    for path, pri in SINGLES:
        rows.append('  <url>\n    <loc>' + SITE + path + '</loc>\n' + lastmod(path) +
                    '    <changefreq>monthly</changefreq>\n    <priority>' + pri + '</priority>\n  </url>')
    if notes:
        last = max(n["modified"] for n in notes)
        en, ar = SITE + "/writing/", SITE + "/ar/writing/"
        alts = ('    <xhtml:link rel="alternate" hreflang="en" href="' + en + '"/>\n'
                '    <xhtml:link rel="alternate" hreflang="ar" href="' + ar + '"/>\n'
                '    <xhtml:link rel="alternate" hreflang="x-default" href="' + en + '"/>\n')
        for loc in (en, ar):
            rows.append('  <url>\n    <loc>' + loc + '</loc>\n' + alts + '    <lastmod>' + last + '</lastmod>\n'
                        '    <changefreq>weekly</changefreq>\n    <priority>0.8</priority>\n  </url>')
        for n in notes:
            rows.append('  <url>\n    <loc>' + n["url"] + '</loc>\n    <lastmod>' + n["modified"] + '</lastmod>\n'
                        '    <changefreq>yearly</changefreq>\n    <priority>0.7</priority>\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + '\n</urlset>\n')


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        open(path, "w", encoding="utf-8").write(text)
        print("  wrote", os.path.relpath(path, ROOT))


def main():
    os.makedirs(NOTES, exist_ok=True)
    files = sorted(f for f in os.listdir(NOTES) if f.endswith(".md") and not f.startswith("_"))
    notes = sorted((parse(os.path.join(NOTES, f)) for f in files),
                   key=lambda n: (n["dt"], n["slug"]), reverse=True)
    print("building", len(notes), "note(s)")
    seen = set()
    for n in notes:
        if n["slug"] in seen:
            raise SystemExit("duplicate slug: " + n["slug"])
        seen.add(n["slug"])
        write(os.path.join(OUT, n["slug"], "index.html"), note_page(n))
    # Notes in a section keep their pages and sitemap entries but stay out of
    # the notes indexes and feed.xml (the LinkedIn auto-post source).
    stream = [n for n in notes if not n["section"]]
    for key in SECTIONS:
        sec_notes = [n for n in notes if n["section"] == key]
        if sec_notes:
            _IN_USE.add(key)
            for lang in SECTIONS[key]["page"]:
                section_page(key, lang, sec_notes)
    write(os.path.join(OUT, "index.html"), index_page(stream))
    if stream:
        write(os.path.join(ROOT, "ar", "writing", "index.html"), index_page_ar(stream))
    write(os.path.join(ROOT, "feed.xml"), rss(stream))
    write(os.path.join(ROOT, "sitemap.xml"), sitemap(notes))
    print("done")


if __name__ == "__main__":
    main()
