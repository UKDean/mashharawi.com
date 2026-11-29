#!/usr/bin/env python3
"""Build the downloadable files in assets/downloads/.

  rebar-weight-table-ar.pdf, rebar-weight-table-en.pdf
      One A4 page: nominal weight per metre and per 12 m bar, bars per tonne
      and cross-section area for 8-32 mm, with the formula. Same numbers as
      /writing/rebar-weight-table/ (computed here, not typed).
  bbs-sample-en.xlsx, bbs-sample-ar.xlsx
      A clean sample bar bending schedule that opens in the BBS Analyzer,
      to copy as a starting layout.

Needs Google Chrome (prints the PDF) and openpyxl (writes the .xlsx):

    python3 -m pip install openpyxl
    python3 scripts/build_downloads.py          # both
    python3 scripts/build_downloads.py xlsx     # only the sample schedules
"""
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "downloads")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

DIAMETERS = [8, 10, 12, 14, 16, 18, 20, 22, 25, 28, 32]
# The rounded constant the article and the printed formula use, so every
# figure matches /writing/rebar-weight-table/ to the last digit.
KG_PER_M = lambda d: 0.006165 * d * d


def table_rows():
    rows = []
    for d in DIAMETERS:
        m = KG_PER_M(d)
        rows.append((d, f"{m:.3f}", f"{m * 12:.2f}", f"{1000 / (m * 12):.1f}", f"{math.pi * d * d / 4:.1f}"))
    return rows


TEXT = {
    "ar": dict(
        dir="rtl", lang="ar", font="'IBM Plex Sans Arabic', 'Inter', sans-serif",
        eyebrow="مرجع سريع · حديد التسليح",
        title="جدول أوزان حديد التسليح",
        lead="أوزان اسمية لكل قطر من 8 إلى 32 مم، لسيخ بطول 12 متراً، وهو الطول المعتاد في السوق السعودي.",
        cols=["القطر (مم)", "الوزن لكل متر (كجم)", "وزن السيخ 12 م (كجم)", "عدد الأسياخ في الطن", "مساحة المقطع (مم²)"],
        f_head="المعادلة",
        formula="الوزن لكل متر (كجم) = 0.006165 × القطر²<br>أو تقريباً: القطر² ÷ 162",
        f_note="من كثافة الحديد 7,850 كجم/م³. مثال قطر 16: ‏0.006165 × 16 × 16 = 1.578 كجم/م، والسيخ 12 م = 18.94 كجم.",
        n_head="ملاحظة",
        note="هذه أوزان اسمية. الوزن الفعلي يقع ضمن نطاق السماحية في المواصفة المعتمدة، فقد يختلف قليلاً في الفاتورة. اتفق في العقد على السماحية وطريقة التحقق من الوزن.",
        links=[("حاسبة الوزن لأي طول وكمية", "mashharawi.com/ar/tools/rebar-weight/"),
               ("الجدول مع الشرح", "mashharawi.com/writing/rebar-weight-table/"),
               ("توريد حديد التسليح · الراجحي للحديد", "mashharawi.com/ar/rebar/")],
        by="عمر المشهراوي · mashharawi.com",
    ),
    "en": dict(
        dir="ltr", lang="en", font="'Inter', sans-serif",
        eyebrow="Quick reference · Reinforcing steel",
        title="Rebar weight table",
        lead="Nominal weights for every diameter from 8 to 32 mm, for a 12 m bar, the usual length in the Saudi market.",
        cols=["Diameter (mm)", "Weight per metre (kg)", "12 m bar (kg)", "Bars per tonne", "Area (mm²)"],
        f_head="Formula",
        formula="Weight per metre (kg) = 0.006165 × d²<br>or about d² ÷ 162",
        f_note="From a steel density of 7,850 kg/m³. Example, 16 mm: 0.006165 × 16 × 16 = 1.578 kg/m, and a 12 m bar = 18.94 kg.",
        n_head="Note",
        note="These are nominal weights. Actual weight falls within the tolerance band of the agreed standard, so the invoice can differ slightly. Agree the tolerance and how weight is checked in the contract.",
        links=[("Calculator for any length and quantity", "mashharawi.com/tools/rebar-weight/"),
               ("Table with explanation (Arabic)", "mashharawi.com/writing/rebar-weight-table/"),
               ("Rebar supply · Al Rajhi Steel", "mashharawi.com/rebar/")],
        by="Omar Mashharawi · mashharawi.com",
    ),
}

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body{margin:0;background:#fff;color:#0a0a0a;-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:%(font)s;font-weight:300;width:210mm;height:297mm;padding:16mm 16mm 14mm;display:flex;flex-direction:column}
.top{background:#0a0a0a;color:#fff;margin:-16mm -16mm 0;padding:14mm 16mm 10mm}
.eyebrow{font:500 9pt/1 'Inter',sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#bdbdbd;margin:0 0 5mm}
h1{font-weight:500;font-size:28pt;line-height:1.1;margin:0 0 4mm;letter-spacing:-.01em}
.lead{font-size:11pt;line-height:1.6;color:#d6d6d6;margin:0;max-width:150mm}
table{width:100%%;border-collapse:collapse;margin:9mm 0 7mm;font-variant-numeric:tabular-nums}
th{font-weight:500;font-size:9pt;line-height:1.35;text-align:center;padding:0 2mm 3mm;border-bottom:1.5pt solid #0a0a0a;color:#333}
td{font-family:'Inter',sans-serif;font-size:12pt;text-align:center;padding:3.3mm 2mm;border-bottom:.5pt solid #d0d0d0}
td:first-child{font-weight:600}
tr:nth-child(even) td{background:#f4f4f4}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
h2{font-weight:500;font-size:9pt;letter-spacing:.14em;text-transform:uppercase;margin:0 0 2mm;color:#555}
.formula{font-family:'Inter','IBM Plex Sans Arabic',sans-serif;font-weight:500;font-size:11pt;margin:0 0 2mm}
p{font-size:9.5pt;line-height:1.6;margin:0}
.foot{margin-top:auto;border-top:1.5pt solid #0a0a0a;padding-top:4mm;display:flex;justify-content:space-between;align-items:flex-end;gap:8mm}
.links{display:grid;gap:1.4mm;font-size:8.5pt}
.links div{white-space:nowrap}
.links b{font-weight:500}
.links span{font-family:'Inter',sans-serif;color:#444;direction:ltr;unicode-bidi:isolate}
.by{font:500 9pt 'Inter','IBM Plex Sans Arabic',sans-serif;white-space:nowrap}
"""


def pdf_html(lang):
    t = TEXT[lang]
    head = "".join(f"<th>{c}</th>" for c in t["cols"])
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in table_rows())
    links = "".join(f"<div><b>{a}</b> &nbsp;<span>{u}</span></div>" for a, u in t["links"])
    return f"""<!doctype html><html lang="{t['lang']}" dir="{t['dir']}"><head><meta charset="utf-8">
<title>{t['title']}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;500;600&family=Inter:wght@300;500;600&display=block">
<style>{CSS % t}</style></head><body>
<div class="top"><p class="eyebrow">{t['eyebrow']}</p><h1>{t['title']}</h1><p class="lead">{t['lead']}</p></div>
<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
<div class="cols"><div><h2>{t['f_head']}</h2><p class="formula">{t['formula']}</p><p>{t['f_note']}</p></div>
<div><h2>{t['n_head']}</h2><p>{t['note']}</p></div></div>
<div class="foot"><div class="links">{links}</div><div class="by">{t['by']}</div></div>
</body></html>"""


def build_pdfs():
    for lang in TEXT:
        out = os.path.join(OUT, f"rebar-weight-table-{lang}.pdf")
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(pdf_html(lang))
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=8000", f"--print-to-pdf={out}", "file://" + f.name],
                       check=True, capture_output=True)
        os.unlink(f.name)
        print("pdf:", os.path.relpath(out, ROOT))


# Sample bar bending schedule: the BBS Analyzer's own sample, without the
# mistakes it carries on purpose (duplicate row, missing grade, text number).
BBS = [
    ("F1", "01", 16, "Gr60", "21", 2350, 12, 8),
    ("F1", "02", 16, "Gr60", "21", 1850, 12, 6),
    ("C1", "03", 20, "Gr60", "00", 3150, 8, 6),
    ("C1", "04", 10, "Gr60", "51", 1480, 8, 40),
    ("B1", "05", 16, "Gr60", "00", 6450, 4, 4),
    ("B1", "06", 12, "Gr60", "51", 1950, 4, 30),
    ("S1", "07", 12, "Gr80", "00", 5850, 1, 48),
    ("S1", "08", 12, "Gr80", "00", 2875, 1, 60),
    ("S1", "09", 25, "Gr80", "00", 12000, 1, 4),
]
BBS_TEXT = {
    "en": ("Sample bar bending schedule · Villa, footings to slab (sample data) · open it in mashharawi.com/tools/bbs-analyzer/",
           ["Member", "Bar mark", "Dia (mm)", "Grade", "Shape code", "Cut length (mm)", "No. of members", "No. in each", "Total No.", "Weight (kg)"],
           "Weight = 0.006165 × Dia² × Cut length ÷ 1000 × Total No. (nominal)",
           "Educational example only. Not an approved Bar Bending Schedule for construction execution."),
    "ar": ("جدول تفريد مثال · فيلا، من القواعد إلى السقف (بيانات مثال) · افتحه في mashharawi.com/ar/tools/bbs-analyzer/",
           ["العنصر", "رقم السيخ", "القطر (مم)", "الدرجة", "كود الشكل", "طول القص (مم)", "عدد العناصر", "العدد في كل عنصر", "العدد الكلي", "الوزن (كجم)"],
           "الوزن = 0.006165 × القطر² × طول القص ÷ 1000 × العدد الكلي (وزن اسمي)",
           "مثال تعليمي فقط، وليس جدول تفريد معتمداً للتنفيذ الإنشائي."),
}


def build_xlsx():
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    except ImportError:
        sys.exit("openpyxl is missing: python3 -m pip install openpyxl")
    # Layout: the title, the disclaimer and the formula sit above the column
    # headings, where the BBS Analyzer never reads bar lines (it starts after
    # the header row). Nothing follows the last bar line, so every row the
    # Analyzer reads is a real bar line.
    head_row = 5
    for lang, (title, cols, note, disclaimer) in BBS_TEXT.items():
        wb = Workbook()
        ws = wb.active
        ws.title = "BBS"
        ws.sheet_view.rightToLeft = lang == "ar"
        ws.append([title])
        ws.append([disclaimer])
        ws.append([note])
        ws.append([])
        ws.append(cols)
        for r in BBS:
            total = r[6] * r[7]
            ws.append(list(r) + [total, round(KG_PER_M(r[2]) * r[5] / 1000 * total, 2)])
        ws["A1"].font = Font(bold=True, size=12)
        ws["A2"].font = Font(bold=True, color="B00000")
        ws["A3"].font = Font(italic=True, color="555555")
        for c in ws[head_row]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="0A0A0A")
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        thin = Side(style="thin", color="D0D0D0")
        for row in ws.iter_rows(min_row=head_row + 1, max_row=head_row + len(BBS)):
            for c in row:
                c.alignment = Alignment(horizontal="center")
                c.border = Border(bottom=thin)
        for i, w in enumerate([10, 10, 10, 9, 11, 15, 14, 14, 11, 12], 1):
            ws.column_dimensions[chr(64 + i)].width = w
        ws.row_dimensions[head_row].height = 32
        ws.freeze_panes = f"A{head_row + 1}"
        out = os.path.join(OUT, f"bbs-sample-{lang}.xlsx")
        wb.save(out)
        print("xlsx:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    # "pdf" or "xlsx" builds only that kind; no argument builds both.
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(OUT, exist_ok=True)
    if what in ("all", "pdf"):
        build_pdfs()
    if what in ("all", "xlsx"):
        build_xlsx()
