#!/usr/bin/env python3
"""Build the downloadable files in assets/downloads/.

  rebar-weight-table-ar.pdf, rebar-weight-table-en.pdf
      One A4 page: nominal weight per metre and per 12 m bar, bars per tonne
      and cross-section area for 8-32 mm, with the formula. Same numbers as
      /writing/rebar-weight-table/ (computed here, not typed).
  rebar-weight-table-zh.pdf
      The same page in Simplified Chinese for the Al Rajhi Steel sizes
      (10-32 mm, 12 m, ASTM A615 Grade 60 and Grade 80), the rows of
      /zh/rebar-weight-table/. Drawn with ReportLab and Noto Sans SC, so it
      needs no browser.
  bbs-sample-en.xlsx, bbs-sample-ar.xlsx
      A clean sample bar bending schedule that opens in the BBS Analyzer,
      to copy as a starting layout.
  rfq-template-ar.xlsx, rfq-template-en.xlsx, rfq-template-zh.xlsx
      A request for quotation to fill in and send: customer, project,
      delivery site, payment preference, and up to 20 product lines (type,
      diameter, grade, tonnes, cutting, bending, bending schedule attached),
      with tonnes and approximate 12 m bars totalled. Same products, field
      names and notes as the Smart RFQ Generator.
  cutting-schedule-ar.xlsx, cutting-schedule-en.xlsx, cutting-schedule-zh.xlsx
      A blank cutting schedule (bar bending schedule) to fill in, with
      formulas: total bars, total length and nominal weight per line, and a
      summary by diameter and grade with the minimum number of 12 m bars.
      Opens in the BBS Analyzer too.

Needs Google Chrome (prints the PDF), openpyxl (writes the samples) and
XlsxWriter (writes the cutting schedules, with each formula's result stored
beside it so a preview shows the right numbers before Excel recalculates):

    python3 -m pip install openpyxl XlsxWriter
    python3 scripts/build_downloads.py            # everything
    python3 scripts/build_downloads.py xlsx       # only the sample schedules
    python3 scripts/build_downloads.py template   # only the cutting schedules
    python3 scripts/build_downloads.py rfq        # only the RFQ templates
    NOTO_SC_DIR=/path/to/fonts python3 scripts/build_downloads.py pdf-zh

pdf-zh needs ReportLab and static Noto Sans SC files (NotoSansSC-Light.ttf,
-Regular.ttf, -Medium.ttf, -SemiBold.ttf) in NOTO_SC_DIR. Google Fonts ships
Noto Sans SC as one variable font; make the four weights with fontTools:

    python3 -m pip install reportlab fonttools
    python3 -c "from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; \\
      [instancer.instantiateVariableFont(TTFont('NotoSansSC[wght].ttf'), {'wght': w}).save(f'NotoSansSC-{n}.ttf') \\
       for w, n in [(300, 'Light'), (400, 'Regular'), (500, 'Medium'), (600, 'SemiBold')]]"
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


# ---------------------------------------------------------------------------
# Cutting schedule template (cutting-schedule-<lang>.xlsx)
#
# Three sheets: the schedule (inputs in yellow, formulas in grey), a summary by
# diameter and grade, and the weight table it uses. The column headings are
# ones the BBS Analyzer recognises in each language, and nothing but bar lines
# follows the heading row, so a filled-in file opens there as it is.
#
# XlsxWriter stores a value beside each formula. The values are worked out
# here with the same arithmetic, so a preview (or a phone) shows the right
# figures before any spreadsheet app recalculates.

SIZES = [10, 12, 14, 16, 18, 20, 25, 32]        # Al Rajhi Steel straight rebar
GRADES = ["Gr60", "Gr80"]
T_HEAD = 8                                       # heading row (1-based)
T_ROWS = 200                                     # input rows under it
EXAMPLE = ("B1", "05", 16, "Gr60", "00", 6450, 4, 4)

TEMPLATE = {
    "en": dict(
        rtl=False,
        sheets=("Schedule", "Summary", "Weights"),
        lines=[
            "Rebar cutting schedule (bar bending schedule) · free template · mashharawi.com",
            "Fill in the yellow cells, one bar mark per row. The grey cells calculate themselves: total bars, total length and weight. Row 9 is an example: type over it or delete it.",
            "Weight per metre (kg) = 0.006165 × Dia² (nominal, steel density 7,850 kg/m³). The Summary sheet totals length, weight and 12 m bars by diameter and grade.",
            "Check this file free in the BBS Analyzer (mashharawi.com/tools/bbs-analyzer/) and plan the cuts in the Cutting Optimizer (mashharawi.com/tools/cutting-optimizer/).",
            "Official quotation from Al Rajhi Steel: send this schedule through mashharawi.com/rebar/. Supply after payment confirmation or LC approval, subject to company procedures, product availability and the agreed delivery schedule. Cutting to specified lengths is subject to confirmation, and any bending requirements must be confirmed before quotation.",
            "Template only: the approved drawings and the engineer's schedule govern construction.",
        ],
        cols=["Member", "Bar mark", "Dia (mm)", "Grade", "Shape code", "Cut length (mm)", "No. of members",
              "No. in each", "Total No.", "kg/m", "Total length (m)", "Weight (kg)"],
        sum_title="Summary by diameter · nominal weights · totals update as you fill in the schedule",
        sum_cols=["Dia (mm)", "kg/m", "Bar lines", "Total bars", "Total length (m)", "Weight (kg)", "Weight (t)",
                  "12 m bars (minimum)"],
        other="Other sizes", total="Total",
        grade_title="By grade", grade_cols=["Grade", "Weight (kg)", "Weight (t)"], no_grade="Other or blank",
        sum_note="12 m bars (minimum) is the total length divided by 12 m, rounded up. The real number depends on how the pieces are cut from each bar and the offcuts: plan it in the Cutting Optimizer.",
        w_title="Rebar weight table · Al Rajhi Steel sizes, 12 m bars, ASTM A615 Grade 60 and Grade 80",
        w_cols=["Dia (mm)", "kg/m", "12 m bar (kg)", "Bars per tonne", "Area (mm²)"],
        w_note="Nominal weights from 0.006165 × Dia². Actual weight falls within the tolerance of the agreed standard.",
        example_member="B1",
    ),
    "ar": dict(
        rtl=True,
        sheets=("جدول التفريد", "الملخص", "الأوزان"),
        lines=[
            "جدول تفريد حديد التسليح (BBS) · قالب مجاني · mashharawi.com",
            "املأ الخلايا الصفراء، سطراً لكل رقم سيخ. الخلايا الرمادية تُحسب وحدها: العدد الكلي والطول الكلي والوزن. السطر 9 مثال: اكتب فوقه أو احذفه.",
            "الوزن لكل متر (كجم) = 0.006165 × القطر² (وزن اسمي، كثافة الحديد 7,850 كجم/م³). ورقة الملخص تجمع الطول والوزن وعدد أسياخ 12 م لكل قطر ودرجة.",
            "افحص هذا الملف مجاناً في محلل جداول التفريد (mashharawi.com/ar/tools/bbs-analyzer/) وخطط القص في أداة تحسين القص (mashharawi.com/ar/tools/cutting-optimizer/).",
            "لعرض سعر رسمي من الراجحي للحديد أرسل هذا الجدول عبر mashharawi.com/ar/rebar/. التوريد بعد تأكيد الدفع أو اعتماد الاعتماد المستندي (LC)، وفق إجراءات الشركة وتوفر المنتج وجدول التسليم المتفق عليه. قص حسب المقاسات المطلوبة بعد التأكيد، ومتطلبات الثني تُؤكَّد قبل التسعير.",
            "قالب فقط: المخططات المعتمدة وجدول المهندس هما المرجع في التنفيذ.",
        ],
        cols=["العنصر", "رقم السيخ", "القطر (مم)", "الدرجة", "كود الشكل", "طول القص (مم)", "عدد العناصر",
              "العدد في كل عنصر", "العدد الكلي", "كجم/م", "الطول الكلي (م)", "الوزن (كجم)"],
        sum_title="الملخص حسب القطر · أوزان اسمية · تتحدث المجاميع كلما ملأت الجدول",
        sum_cols=["القطر (مم)", "كجم/م", "عدد السطور", "عدد الأسياخ", "الطول الكلي (م)", "الوزن (كجم)", "الوزن (طن)",
                  "أسياخ 12 م (حد أدنى)"],
        other="أقطار أخرى", total="المجموع",
        grade_title="حسب الدرجة", grade_cols=["الدرجة", "الوزن (كجم)", "الوزن (طن)"], no_grade="أخرى أو فارغة",
        sum_note="أسياخ 12 م (حد أدنى) هي الطول الكلي مقسوماً على 12 م ومقرّباً للأعلى. العدد الحقيقي يعتمد على طريقة قص القطع من كل سيخ والهالك: خطط له في أداة تحسين القص.",
        w_title="جدول أوزان حديد التسليح · أقطار الراجحي للحديد، أسياخ 12 م، ASTM A615 Grade 60 وGrade 80",
        w_cols=["القطر (مم)", "كجم/م", "وزن السيخ 12 م (كجم)", "عدد الأسياخ في الطن", "مساحة المقطع (مم²)"],
        w_note="أوزان اسمية من 0.006165 × القطر². الوزن الفعلي يقع ضمن سماحية المواصفة المتفق عليها.",
        example_member="B1",
    ),
    "zh": dict(
        rtl=False,
        sheets=("下料单", "汇总", "重量表"),
        lines=[
            "钢筋下料单（BBS）· 免费模板 · mashharawi.com",
            "请填写黄色单元格，每个钢筋编号一行。灰色单元格自动计算：总根数、总长度和重量。第 9 行为示例，可直接覆盖或删除。",
            "每米重量（公斤）= 0.006165 × 直径²（理论重量，钢材密度 7,850 公斤/立方米）。“汇总”表按直径和牌号统计长度、重量及 12 米钢筋根数。",
            "可在 BBS 分析器免费检查本文件（mashharawi.com/zh/bbs-analyzer/），并用下料优化工具规划切割（mashharawi.com/zh/rebar-cutting-optimizer/）。",
            "如需 Al Rajhi Steel（拉吉希钢铁）正式报价，请通过 mashharawi.com/zh/rebar/ 发送本下料单。付款确认或信用证（LC）批准后安排供货，须符合公司流程、产品库存情况及约定的交货计划。按指定长度切割须经确认，弯曲要求须在报价前确认。",
            "本文件仅为模板，施工以批准的图纸和工程师的下料单为准。",
        ],
        cols=["构件", "钢筋编号", "直径 (毫米)", "钢筋牌号", "形状代码", "下料长度 (毫米)", "构件数量",
              "每构件根数", "总根数", "每米重量 (公斤/米)", "总长度 (米)", "总重量 (公斤)"],
        sum_title="按直径汇总 · 理论重量 · 填写下料单后自动更新",
        sum_cols=["直径 (毫米)", "公斤/米", "行数", "总根数", "总长度 (米)", "重量 (公斤)", "重量 (吨)",
                  "12 米钢筋（最少根数）"],
        other="其他直径", total="合计",
        grade_title="按牌号", grade_cols=["牌号", "重量 (公斤)", "重量 (吨)"], no_grade="其他或未填",
        sum_note="12 米钢筋（最少根数）= 总长度 ÷ 12 米，向上取整。实际根数取决于每根钢筋的切割方式和余料，请用下料优化工具规划。",
        w_title="钢筋重量表 · Al Rajhi Steel 规格，12 米定尺，ASTM A615 Grade 60 和 Grade 80",
        w_cols=["直径 (毫米)", "公斤/米", "12 米单根 (公斤)", "每吨根数", "截面积 (平方毫米)"],
        w_note="理论重量按 0.006165 × 直径² 计算。实际重量在约定标准的允许偏差范围内。",
        example_member="B1",
    ),
}


def _col(i):
    return chr(65 + i)


def build_templates():
    try:
        import xlsxwriter
    except ImportError:
        sys.exit("XlsxWriter is missing: python3 -m pip install XlsxWriter")
    first, last = T_HEAD + 1, T_HEAD + T_ROWS              # input rows, 1-based
    # the example row's values, worked out the way the formulas do
    ex = dict(zip("ABCDEFGH", EXAMPLE))
    ex_kgm = KG_PER_M(ex["C"])
    ex_bars = ex["G"] * ex["H"]
    ex_len = ex_bars * ex["F"] / 1000
    ex_kg = ex_kgm * ex_len
    for lang, t in TEMPLATE.items():
        out = os.path.join(OUT, f"cutting-schedule-{lang}.xlsx")
        wb = xlsxwriter.Workbook(out)
        font = "Arial"
        f = lambda **k: wb.add_format({"font_name": font, "font_size": 10, **k})
        title = f(bold=True, font_size=13)
        line = f(text_wrap=False, font_color="333333")
        warn = f(italic=True, font_color="B00000")
        head = f(bold=True, font_color="FFFFFF", bg_color="0A0A0A", align="center", valign="vcenter", text_wrap=True, border=1)
        inp = f(bg_color="FFF2B3", border=1, border_color="D0D0D0", align="center")
        inp_t = f(bg_color="FFF2B3", border=1, border_color="D0D0D0", align="center", num_format="@")
        calc0 = f(bg_color="EFEFEF", border=1, border_color="D0D0D0", align="center", num_format="#,##0")
        calc3 = f(bg_color="EFEFEF", border=1, border_color="D0D0D0", align="center", num_format="0.000")
        calc2 = f(bg_color="EFEFEF", border=1, border_color="D0D0D0", align="center", num_format="#,##0.00")
        cell0 = f(border=1, border_color="D0D0D0", align="center", num_format="#,##0")
        cell2 = f(border=1, border_color="D0D0D0", align="center", num_format="#,##0.00")
        cell3 = f(border=1, border_color="D0D0D0", align="center", num_format="0.000")
        cellt = f(border=1, border_color="D0D0D0", align="center")
        tot0 = f(bold=True, top=2, align="center", num_format="#,##0")
        tot2 = f(bold=True, top=2, align="center", num_format="#,##0.00")
        tot3 = f(bold=True, top=2, align="center", num_format="0.000")
        tott = f(bold=True, top=2, align="center")
        sh, su, we = t["sheets"]
        q = lambda name: "'" + name + "'"
        S = q(sh)
        # created in the order they appear: the schedule first
        ws, ws_s, ws_w = wb.add_worksheet(sh), wb.add_worksheet(su), wb.add_worksheet(we)

        # --- weight table -------------------------------------------------
        ws_w.right_to_left() if t["rtl"] else None
        ws_w.write("A1", t["w_title"], title)
        ws_w.write("A2", t["w_note"], line)
        for i, c in enumerate(t["w_cols"]):
            ws_w.write(3, i, c, head)
        w_first = 5
        for k, d in enumerate(SIZES):
            r = w_first + k                                   # 1-based
            m = KG_PER_M(d)
            ws_w.write_number(r - 1, 0, d, cell0)
            ws_w.write_formula(r - 1, 1, f"=0.006165*A{r}^2", cell3, m)
            ws_w.write_formula(r - 1, 2, f"=B{r}*12", cell2, m * 12)
            ws_w.write_formula(r - 1, 3, f"=1000/C{r}", f(border=1, border_color="D0D0D0", align="center", num_format="0.0"), 1000 / (m * 12))
            ws_w.write_formula(r - 1, 4, f"=PI()*A{r}^2/4", f(border=1, border_color="D0D0D0", align="center", num_format="0.0"), math.pi * d * d / 4)
        w_last = w_first + len(SIZES) - 1
        ws_w.set_column(0, 4, 18)
        ws_w.set_row(3, 32)

        # --- schedule -----------------------------------------------------
        ws.right_to_left() if t["rtl"] else None
        ws.write("A1", t["lines"][0], title)
        for i, txt in enumerate(t["lines"][1:], 2):
            ws.write(f"A{i}", txt, warn if i == len(t["lines"]) else line)
        for i, c in enumerate(t["cols"]):
            ws.write(T_HEAD - 1, i, c, head)
        W = f"{q(we)}!$A${w_first}:$A${w_last}"
        for r in range(first, last + 1):
            is_ex = r == first
            for i, key in enumerate("ABCDEFGH"):
                v = ex[key] if is_ex else None
                fmt = inp_t if key in "ABDE" else inp
                if v is None:
                    ws.write_blank(r - 1, i, None, fmt)
                elif isinstance(v, str):
                    ws.write_string(r - 1, i, v, fmt)
                else:
                    ws.write_number(r - 1, i, v, fmt)
            ws.write_formula(r - 1, 8, f'=IF(OR(G{r}="",H{r}=""),"",G{r}*H{r})', calc0, ex_bars if is_ex else "")
            ws.write_formula(r - 1, 9, f'=IF(C{r}="","",IF(ISNUMBER(C{r}),0.006165*C{r}^2,"?"))', calc3, ex_kgm if is_ex else "")
            ws.write_formula(r - 1, 10, f'=IF(OR(I{r}="",F{r}=""),"",I{r}*F{r}/1000)', calc2, ex_len if is_ex else "")
            ws.write_formula(r - 1, 11, f'=IF(OR(K{r}="",NOT(ISNUMBER(J{r}))),"",J{r}*K{r})', calc2, ex_kg if is_ex else "")
        ws.data_validation(f"C{first}:C{last}", {"validate": "list", "source": [str(d) for d in SIZES], "error_type": "warning"})
        ws.data_validation(f"D{first}:D{last}", {"validate": "list", "source": GRADES, "error_type": "warning"})
        for c in "FGH":
            ws.data_validation(f"{c}{first}:{c}{last}", {"validate": "integer", "criteria": ">", "value": 0, "error_type": "warning"})
        ws.set_column(0, 1, 11)
        ws.set_column(2, 4, 10)
        ws.set_column(5, 7, 13)
        ws.set_column(8, 11, 13)
        ws.set_row(T_HEAD - 1, 36)
        ws.freeze_panes(T_HEAD, 0)
        ws.activate()

        # --- summary ------------------------------------------------------
        ws_s.right_to_left() if t["rtl"] else None
        ws_s.write("A1", t["sum_title"], title)
        ws_s.write("A2", t["sum_note"], line)
        for i, c in enumerate(t["sum_cols"]):
            ws_s.write(3, i, c, head)
        C, I, K, L, D = (f"{S}!${c}${first}:${c}${last}" for c in "CIKLD")
        s_first = 5
        tot = dict(lines=0, bars=0, len=0.0, kg=0.0)
        for k, d in enumerate(SIZES):
            r = s_first + k
            hit = d == ex["C"]
            vals = dict(lines=1 if hit else 0, bars=ex_bars if hit else 0, len=ex_len if hit else 0, kg=ex_kg if hit else 0)
            for kk in tot:
                tot[kk] += vals[kk]
            ws_s.write_number(r - 1, 0, d, cell0)
            ws_s.write_formula(r - 1, 1, f"=INDEX({q(we)}!$B${w_first}:$B${w_last},MATCH(A{r},{W},0))", cell3, KG_PER_M(d))
            ws_s.write_formula(r - 1, 2, f"=COUNTIF({C},A{r})", cell0, vals["lines"])
            ws_s.write_formula(r - 1, 3, f"=SUMIF({C},A{r},{I})", cell0, vals["bars"])
            ws_s.write_formula(r - 1, 4, f"=SUMIF({C},A{r},{K})", cell2, vals["len"])
            ws_s.write_formula(r - 1, 5, f"=SUMIF({C},A{r},{L})", cell2, vals["kg"])
            ws_s.write_formula(r - 1, 6, f"=F{r}/1000", cell3, vals["kg"] / 1000)
            ws_s.write_formula(r - 1, 7, f"=IF(E{r}>0,ROUNDUP(E{r}/12,0),0)", cell0, math.ceil(vals["len"] / 12) if vals["len"] else 0)
        s_last = s_first + len(SIZES) - 1
        ro = s_last + 1                                       # other sizes
        ws_s.write_string(ro - 1, 0, t["other"], cellt)
        ws_s.write_blank(ro - 1, 1, None, cellt)
        ws_s.write_formula(ro - 1, 2, f"=COUNTA({C})-SUM(C{s_first}:C{s_last})", cell0, 0)
        ws_s.write_formula(ro - 1, 3, f"=SUM({I})-SUM(D{s_first}:D{s_last})", cell0, 0)
        ws_s.write_formula(ro - 1, 4, f"=SUM({K})-SUM(E{s_first}:E{s_last})", cell2, 0)
        ws_s.write_formula(ro - 1, 5, f"=SUM({L})-SUM(F{s_first}:F{s_last})", cell2, 0)
        ws_s.write_formula(ro - 1, 6, f"=F{ro}/1000", cell3, 0)
        ws_s.write_formula(ro - 1, 7, f"=IF(E{ro}>0,ROUNDUP(E{ro}/12,0),0)", cell0, 0)
        rt = ro + 1                                           # total
        ws_s.write_string(rt - 1, 0, t["total"], tott)
        ws_s.write_blank(rt - 1, 1, None, tott)
        ws_s.write_formula(rt - 1, 2, f"=SUM(C{s_first}:C{ro})", tot0, tot["lines"])
        ws_s.write_formula(rt - 1, 3, f"=SUM(D{s_first}:D{ro})", tot0, tot["bars"])
        ws_s.write_formula(rt - 1, 4, f"=SUM(E{s_first}:E{ro})", tot2, tot["len"])
        ws_s.write_formula(rt - 1, 5, f"=SUM(F{s_first}:F{ro})", tot2, tot["kg"])
        ws_s.write_formula(rt - 1, 6, f"=SUM(G{s_first}:G{ro})", tot3, tot["kg"] / 1000)
        ws_s.write_formula(rt - 1, 7, f"=SUM(H{s_first}:H{ro})", tot0, math.ceil(tot["len"] / 12))
        rg = rt + 2                                           # by grade
        ws_s.write_string(rg - 1, 0, t["grade_title"], f(bold=True))
        for i, c in enumerate(t["grade_cols"]):
            ws_s.write(rg, i, c, head)
        g_first = rg + 2
        for k, g in enumerate(GRADES):
            r = g_first + k
            kg = ex_kg if g == ex["D"] else 0
            ws_s.write_string(r - 1, 0, g, cellt)
            ws_s.write_formula(r - 1, 1, f'=SUMIF({D},A{r},{L})', cell2, kg)
            ws_s.write_formula(r - 1, 2, f"=B{r}/1000", cell3, kg / 1000)
        r = g_first + len(GRADES)
        ws_s.write_string(r - 1, 0, t["no_grade"], cellt)
        ws_s.write_formula(r - 1, 1, f"=F{rt}-SUM(B{g_first}:B{r - 1})", cell2, 0)
        ws_s.write_formula(r - 1, 2, f"=B{r}/1000", cell3, 0)
        ws_s.set_column(0, 0, 16)
        ws_s.set_column(1, 7, 15)
        ws_s.set_row(3, 32)

        wb.close()
        print("xlsx:", os.path.relpath(out, ROOT))


# ---------------------------------------------------------------------------
# Request for quotation template (rfq-template-<lang>.xlsx)
#
# One sheet to fill in and send: customer, project and delivery, then up to
# RFQ_ROWS product lines with tonnes and an approximate number of 12 m bars
# worked out, then the approved commercial wording and where to send it. The
# field names, products and notes are the Smart RFQ Generator's
# (assets/rfq/i18n.js), so both ask for the same things. No prices anywhere.

RFQ_ROWS = 20
RFQ_WA = "+966 50 059 0063"
RFQ_MAIL = "omar.mashharawi@rajhisteel.com"

RFQ = {
    "en": dict(
        rtl=False, sheet="RFQ",
        title="Request for quotation · Al Rajhi Steel reinforcing steel · free template · mashharawi.com",
        how=f"Fill in the yellow cells, save the file and send it on WhatsApp {RFQ_WA} or by email to {RFQ_MAIL}. Attach your bar bending schedule if you have one.",
        customer="Customer", project="Project and delivery", products="Requested products",
        fields_c=["Company name", "Contact person", "Phone number", "Email", "Country", "City"],
        fields_p=["Project name", "Project location", "Delivery site address", "Required delivery date", "Delivery schedule",
                  "Payment terms", "Bar bending schedule attached", "Mill test certificate (MTC) needed", "Additional project notes"],
        schedule=["Single delivery", "Multiple deliveries", "To be discussed"],
        payment=["Cash in advance", "Bank LC", "To be confirmed with sales"],
        yes_no=["Yes", "No"],
        cols=["Product type", "Dia (mm)", "Grade (Gr60 / Gr80)", "Quantity (t)", "≈ 12 m bars", "Cutting to length", "Bending", "Delivery date", "Line notes"],
        types=["Straight deformed rebar", "Epoxy-coated rebar"],
        total="Total requested quantity",
        bars_note="≈ 12 m bars = tonnes ÷ nominal weight of one 12 m bar (0.006165 × Dia² × 12 kg). For planning only.",
        notes_head="Commercial notes",
        notes=[
            "Supply after payment confirmation or LC approval, subject to company procedures, product availability and the agreed delivery schedule.",
            "Cutting to specified lengths is subject to confirmation, and any bending requirements must be confirmed before quotation.",
            "Mill test certificates (MTC) for the sizes and grade ordered. Epoxy-coated: availability of the diameter and grade must be confirmed by the sales team.",
            "Final payment terms and product availability are subject to confirmation by the Al Rajhi Steel sales team.",
            "Full truckload requirements and additional transportation costs for quantities below 30 metric tons may apply. Please confirm with the sales team.",
            "This document is a request for quotation only. It is not a price offer, purchase order, sales contract, or confirmation of product availability. Final prices, specifications, payment terms, and delivery schedules are subject to confirmation by Al Rajhi Steel.",
        ],
        send_head="Send to",
        send=[f"WhatsApp: {RFQ_WA}", f"Email: {RFQ_MAIL}",
              "Omar Mashharawi, Section Head, Al Rajhi Steel, Riyadh",
              "Prefer a form? Fill the same request online: mashharawi.com/tools/smart-rfq-generator/"],
    ),
    "ar": dict(
        rtl=True, sheet="طلب عرض سعر",
        title="طلب عرض سعر · حديد التسليح من الراجحي للحديد · نموذج مجاني · mashharawi.com",
        how=f"املأ الخلايا الصفراء واحفظ الملف وأرسله على واتساب {RFQ_WA} أو بالبريد إلى {RFQ_MAIL}. أرفق جدول التفريد إن كان لديك.",
        customer="العميل", project="المشروع والتسليم", products="المنتجات المطلوبة",
        fields_c=["اسم الشركة", "الشخص المسؤول", "رقم الهاتف", "البريد الإلكتروني", "الدولة", "المدينة"],
        fields_p=["اسم المشروع", "موقع المشروع", "عنوان موقع التسليم", "تاريخ التسليم المطلوب", "جدول التسليم",
                  "شروط الدفع", "جدول التفريد مرفق", "شهادة المطحنة (MTC) مطلوبة", "ملاحظات إضافية عن المشروع"],
        schedule=["توريد دفعة واحدة", "توريد على عدة دفعات", "يُناقش لاحقاً"],
        payment=["دفع نقدي مقدماً", "اعتماد مستندي (LC)", "يُؤكَّد مع المبيعات"],
        yes_no=["نعم", "لا"],
        cols=["نوع المنتج", "القطر (مم)", "الدرجة (Gr60 / Gr80)", "الكمية (طن)", "≈ أسياخ 12 م", "قص حسب المقاسات", "ثني", "تاريخ التسليم", "ملاحظات البند"],
        types=["حديد تسليح محزز مستقيم", "حديد تسليح مطلي بالإيبوكسي"],
        total="إجمالي الكمية المطلوبة",
        bars_note="≈ أسياخ 12 م = الأطنان ÷ الوزن الاسمي لسيخ 12 م (0.006165 × القطر² × 12 كجم). للتخطيط فقط.",
        notes_head="ملاحظات تجارية",
        notes=[
            "التوريد بعد تأكيد الدفع أو اعتماد الاعتماد المستندي (LC)، وفق إجراءات الشركة وتوفر المنتج وجدول التسليم المتفق عليه.",
            "قص حسب المقاسات المطلوبة بعد التأكيد، ومتطلبات الثني تُؤكَّد قبل التسعير.",
            "شهادات المطحنة (MTC) للمقاسات والدرجة المطلوبة. حديد الإيبوكسي: توفر القطر والدرجة يحتاج إلى تأكيد من فريق المبيعات.",
            "شروط الدفع النهائية وتوفر المنتجات تخضع لتأكيد فريق مبيعات الراجحي للحديد.",
            "قد تنطبق متطلبات الحمولة الكاملة للشاحنة وتكاليف نقل إضافية على الكميات الأقل من 30 طناً مترياً. يُرجى التأكيد مع فريق المبيعات.",
            "هذا المستند طلب عرض سعر فقط، وليس عرض سعر ولا أمر شراء ولا عقد بيع ولا تأكيداً لتوفر المنتجات. الأسعار النهائية والمواصفات وشروط الدفع وجداول التسليم تخضع لتأكيد الراجحي للحديد.",
        ],
        send_head="أرسل الطلب إلى",
        send=[f"واتساب: {RFQ_WA}", f"البريد: {RFQ_MAIL}",
              "عمر المشهراوي، رئيس قسم في الراجحي للحديد، الرياض",
              "تفضّل نموذجاً على الإنترنت؟ املأ الطلب نفسه هنا: mashharawi.com/ar/tools/smart-rfq-generator/"],
    ),
    "zh": dict(
        rtl=False, sheet="询价单",
        title="钢筋询价单 · Al Rajhi Steel（拉吉希钢铁）· 免费模板 · mashharawi.com",
        how=f"请填写黄色单元格，保存后通过 WhatsApp {RFQ_WA} 或电子邮件 {RFQ_MAIL} 发送。如有钢筋下料单，请一并附上。",
        customer="客户", project="项目与交货", products="所需产品",
        fields_c=["公司名称", "联系人", "电话号码", "电子邮箱", "国家", "城市"],
        fields_p=["项目名称", "项目所在地", "交货地址", "要求交货日期", "交货安排",
                  "付款条件", "已附钢筋下料单", "需要质量证明书（MTC）", "项目补充说明"],
        schedule=["一次交货", "分批交货", "待商议"],
        payment=["预付现金", "银行信用证（LC）", "与销售确认"],
        yes_no=["是", "否"],
        cols=["产品类型", "直径 (毫米)", "牌号 (Gr60 / Gr80)", "数量 (吨)", "≈ 12 米根数", "是否按长度切割", "是否弯曲", "交货日期", "行备注"],
        types=["直条带肋钢筋", "环氧涂层钢筋"],
        total="所需总量",
        bars_note="≈ 12 米根数 = 吨数 ÷ 12 米单根理论重量（0.006165 × 直径² × 12 公斤），仅供计划参考。",
        notes_head="商务说明",
        notes=[
            "付款确认或信用证（LC）批准后安排供货，须符合公司流程、产品库存情况及约定的交货计划。",
            "按指定长度切割须经确认，弯曲要求须在报价前确认。",
            "可提供所订规格和牌号的钢厂质量证明书（MTC）。环氧涂层钢筋：该直径和牌号的供货情况须经销售团队确认。",
            "最终付款条件和产品供货情况须经 Al Rajhi Steel 销售团队确认。",
            "数量低于 30 公吨时，可能适用整车运输要求并产生额外运输费用。请与销售团队确认。",
            "本文件仅为询价请求，不构成报价、采购订单、销售合同或产品供货确认。最终价格、规格、付款条件和交货计划须经 Al Rajhi Steel 确认。",
        ],
        send_head="发送至",
        send=[f"WhatsApp：{RFQ_WA}", f"电子邮件：{RFQ_MAIL}",
              "Omar Mashharawi，Al Rajhi Steel 销售部门负责人，利雅得",
              "也可在线填写同样的询价单：mashharawi.com/zh/tools/smart-rfq-generator/"],
    ),
}


def build_rfq():
    try:
        import xlsxwriter
    except ImportError:
        sys.exit("XlsxWriter is missing: python3 -m pip install XlsxWriter")
    for lang, t in RFQ.items():
        out = os.path.join(OUT, f"rfq-template-{lang}.xlsx")
        wb = xlsxwriter.Workbook(out)
        wb.set_properties({"title": t["title"], "author": "Omar Mashharawi", "company": "mashharawi.com"})
        f = lambda **k: wb.add_format({"font_name": "Arial", "font_size": 10, "valign": "vcenter", **k})
        title = f(bold=True, font_size=13)
        line = f(font_color="333333")
        sec = f(bold=True, font_color="FFFFFF", bg_color="0A0A0A")
        label = f(bold=True, border=1, border_color="D0D0D0", bg_color="F4F4F4", text_wrap=True)
        inp = f(bg_color="FFF2B3", border=1, border_color="D0D0D0")
        inp_c = f(bg_color="FFF2B3", border=1, border_color="D0D0D0", align="center")
        inp_q = f(bg_color="FFF2B3", border=1, border_color="D0D0D0", align="center", num_format="#,##0.###")
        inp_d = f(bg_color="FFF2B3", border=1, border_color="D0D0D0", align="center", num_format="yyyy-mm-dd")
        head = f(bold=True, font_color="FFFFFF", bg_color="0A0A0A", align="center", text_wrap=True, border=1)
        calc = f(bg_color="EFEFEF", border=1, border_color="D0D0D0", align="center", num_format="#,##0")
        tot_l = f(bold=True, top=2)
        tot_q = f(bold=True, top=2, align="center", num_format="#,##0.###")
        tot_b = f(bold=True, top=2, align="center", num_format="#,##0")
        note = f(text_wrap=True, font_color="222222", valign="top")
        small = f(italic=True, font_color="555555")
        ws = wb.add_worksheet(t["sheet"])
        if t["rtl"]:
            ws.right_to_left()
        last_col = len(t["cols"]) - 1                      # I
        ws.set_column(0, 0, 32)
        ws.set_column(1, 2, 11)
        ws.set_column(3, 4, 13)
        ws.set_column(5, 6, 15)
        ws.set_column(7, 7, 14)
        ws.set_column(8, 8, 34)
        ws.write("A1", t["title"], title)
        ws.write("A2", t["how"], line)
        r = 3                                              # 0-based row index

        def section(name):
            nonlocal r
            ws.merge_range(r, 0, r, last_col, name, sec)
            ws.set_row(r, 20)
            r += 1

        def fields(names, kinds=None):
            nonlocal r
            kinds = kinds or {}
            for i, name in enumerate(names):
                ws.write(r, 0, name, label)
                kind = kinds.get(i)
                fmt = inp_d if kind == "date" else inp
                ws.merge_range(r, 1, r, 5, None, fmt)
                if isinstance(kind, list):
                    ws.data_validation(r, 1, r, 1, {"validate": "list", "source": kind, "error_type": "warning"})
                elif kind == "date":
                    ws.data_validation(r, 1, r, 1, {"validate": "date", "criteria": ">", "value": __import__("datetime").date(2020, 1, 1), "error_type": "warning"})
                ws.set_row(r, 19)
                r += 1
            r += 1

        section(t["customer"])
        fields(t["fields_c"])
        section(t["project"])
        fields(t["fields_p"], {3: "date", 4: t["schedule"], 5: t["payment"], 6: t["yes_no"], 7: t["yes_no"]})
        ws.set_row(r - 2, 38)                              # project notes: room to write

        section(t["products"])
        for i, c in enumerate(t["cols"]):
            ws.write(r, i, c, head)
        ws.set_row(r, 32)
        r += 1
        first = r
        for k in range(RFQ_ROWS):
            x = r + 1                                      # 1-based row number
            ws.write_blank(r, 0, None, inp)
            ws.write_blank(r, 1, None, inp_c)
            ws.write_blank(r, 2, None, inp_c)
            ws.write_blank(r, 3, None, inp_q)
            ws.write_formula(r, 4, f'=IF(OR(B{x}="",D{x}="",NOT(ISNUMBER(B{x})),NOT(ISNUMBER(D{x}))),"",ROUNDUP(D{x}*1000/(0.006165*B{x}^2*12),0))', calc, "")
            ws.write_blank(r, 5, None, inp_c)
            ws.write_blank(r, 6, None, inp_c)
            ws.write_blank(r, 7, None, inp_d)
            ws.write_blank(r, 8, None, inp)
            r += 1
        a, b = first + 1, r                                # 1-based range
        ws.data_validation(f"A{a}:A{b}", {"validate": "list", "source": t["types"], "error_type": "warning"})
        ws.data_validation(f"B{a}:B{b}", {"validate": "list", "source": [str(d) for d in SIZES], "error_type": "warning"})
        ws.data_validation(f"C{a}:C{b}", {"validate": "list", "source": GRADES, "error_type": "warning"})
        ws.data_validation(f"D{a}:D{b}", {"validate": "decimal", "criteria": ">", "value": 0, "error_type": "warning"})
        ws.data_validation(f"F{a}:G{b}", {"validate": "list", "source": t["yes_no"], "error_type": "warning"})
        ws.data_validation(f"H{a}:H{b}", {"validate": "date", "criteria": ">", "value": __import__("datetime").date(2020, 1, 1), "error_type": "warning"})
        ws.merge_range(r, 0, r, 2, t["total"], tot_l)
        ws.write_formula(r, 3, f"=SUM(D{a}:D{b})", tot_q, 0)
        ws.write_formula(r, 4, f"=SUM(E{a}:E{b})", tot_b, 0)
        for cidx in range(5, last_col + 1):
            ws.write_blank(r, cidx, None, tot_l)
        r += 1
        ws.write(r, 0, t["bars_note"], small)
        r += 2

        section(t["notes_head"])
        for n in t["notes"]:
            ws.merge_range(r, 0, r, last_col, n, note)
            ws.set_row(r, 30 if len(n) > 140 else 18)
            r += 1
        r += 1
        section(t["send_head"])
        for s in t["send"]:
            ws.merge_range(r, 0, r, last_col, s, f(bold=s is t["send"][0] or s is t["send"][1]))
            r += 1

        ws.set_landscape()
        ws.set_paper(9)                                    # A4
        ws.fit_to_pages(1, 0)
        ws.set_margins(left=0.4, right=0.4, top=0.5, bottom=0.5)
        ws.activate()
        wb.close()
        print("xlsx:", os.path.relpath(out, ROOT))


# ---------------------------------------------------------------------------
# Chinese weight table (rebar-weight-table-zh.pdf)
#
# Same page as the Arabic and English PDFs, drawn with ReportLab so it needs no
# browser. Rows are the Al Rajhi Steel sizes, as on /zh/rebar-weight-table/.

ZH_PDF = dict(
    eyebrow="速查表 · 钢筋",
    title="钢筋重量表",
    lead=["Al Rajhi Steel（拉吉希钢铁）直条带肋钢筋：直径 10–32 毫米，12 米定尺，",
          "ASTM A615 Grade 60 和 Grade 80。理论重量只取决于直径，两种牌号相同。"],
    cols=["直径（毫米）", "每米重量（公斤）", "12 米单根（公斤）", "每吨根数", "截面积（平方毫米）"],
    f_head="计算公式",
    formula=["每米重量（公斤）= 0.006165 × d²", "或约 d² ÷ 162"],
    f_note="按钢材密度 7,850 公斤/立方米计算。例：16 毫米：0.006165 × 16 × 16 = 1.578 公斤/米，12 米一根 = 18.94 公斤。",
    n_head="说明",
    note="以上为理论重量。实际重量在约定标准的允许偏差范围内，因此发票重量可能略有不同。请在合同中约定允许偏差和重量核对方式。",
    links=[("钢筋重量表（含说明）", "mashharawi.com/zh/rebar-weight-table/"),
           ("钢筋下料优化工具", "mashharawi.com/zh/rebar-cutting-optimizer/"),
           ("沙特钢筋供应 · Al Rajhi Steel", "mashharawi.com/zh/rebar/")],
    by="Omar Mashharawi · mashharawi.com",
)


def zh_table_rows():
    rows = []
    for d in SIZES:
        m = KG_PER_M(d)
        rows.append((str(d), f"{m:.3f}", f"{m * 12:.2f}", f"{1000 / (m * 12):.1f}", f"{math.pi * d * d / 4:.1f}"))
    return rows


def build_pdf_zh():
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.units import mm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
    except ImportError:
        sys.exit("reportlab is missing: python3 -m pip install reportlab")
    fonts = os.environ.get("NOTO_SC_DIR")
    if not fonts:
        sys.exit("set NOTO_SC_DIR to the folder with NotoSansSC-Light/Regular/Medium/SemiBold.ttf")
    for w in ("Light", "Regular", "Medium", "SemiBold"):
        pdfmetrics.registerFont(TTFont(f"SC-{w}", os.path.join(fonts, f"NotoSansSC-{w}.ttf")))
    t = ZH_PDF
    out = os.path.join(OUT, "rebar-weight-table-zh.pdf")
    W, H = 210 * mm, 297 * mm
    L, R = 16 * mm, W - 16 * mm
    c = canvas.Canvas(out, pagesize=(W, H), pageCompression=1)
    c.setTitle(t["title"] + " · Al Rajhi Steel 规格")
    c.setAuthor("Omar Mashharawi")
    c.setSubject("钢筋理论重量表：每米重量、12 米单根重量、每吨根数")
    c.setKeywords("钢筋重量表, 钢筋理论重量, ASTM A615, Grade 60, Grade 80, 沙特, Al Rajhi Steel")
    c.setCreator("mashharawi.com")
    grey = lambda v: c.setFillColorRGB(v, v, v)

    def wrap(text, font, size, width):
        # Break between Chinese characters, never inside a number or a Latin
        # word, and never put closing punctuation at the start of a line.
        import re
        tokens = re.findall(r"[0-9A-Za-z.,/²×÷=+\-]+(?: [0-9A-Za-z.,/²×÷=+\-]+)*|.", text)
        lines, cur = [], ""
        for tok in tokens:
            if pdfmetrics.stringWidth(cur + tok, font, size) > width and cur.strip() and tok not in "，。、；：）":
                lines.append(cur.rstrip())
                cur = tok.lstrip()
            else:
                cur += tok
        return lines + ([cur] if cur else [])

    # black band
    band = 62 * mm
    grey(0.04)
    c.rect(0, H - band, W, band, stroke=0, fill=1)
    y = H - 20 * mm
    grey(0.74)
    c.setFont("SC-Medium", 9)
    c.drawString(L, y, t["eyebrow"])
    y -= 15 * mm
    c.setFillColorRGB(1, 1, 1)
    c.setFont("SC-Medium", 28)
    c.drawString(L, y, t["title"])
    y -= 10 * mm
    grey(0.84)
    c.setFont("SC-Light", 10.5)
    for ln in t["lead"]:
        c.drawString(L, y, ln)
        y -= 6.2 * mm

    # table
    y = H - band - 13 * mm
    widths = [0.17, 0.22, 0.22, 0.17, 0.22]
    xs, x = [], L
    for wpart in widths:
        xs.append((x, x + wpart * (R - L)))
        x += wpart * (R - L)
    grey(0.2)
    c.setFont("SC-Medium", 9)
    for (a, b), h in zip(xs, t["cols"]):
        c.drawCentredString((a + b) / 2, y, h)
    y -= 4 * mm
    c.setLineWidth(1.5)
    c.setStrokeColorRGB(0.04, 0.04, 0.04)
    c.line(L, y, R, y)
    row_h = 11.5 * mm
    c.setLineWidth(0.5)
    c.setStrokeColorRGB(0.82, 0.82, 0.82)
    for i, r in enumerate(zh_table_rows()):
        top = y - i * row_h
        if i % 2 == 1:
            grey(0.957)
            c.rect(L, top - row_h, R - L, row_h, stroke=0, fill=1)
        grey(0.04)
        for j, ((a, b), v) in enumerate(zip(xs, r)):
            c.setFont("SC-SemiBold" if j == 0 else "SC-Regular", 12)
            c.drawCentredString((a + b) / 2, top - row_h / 2 - 1.5 * mm, v)
        c.line(L, top - row_h, R, top - row_h)
    y -= len(SIZES) * row_h + 12 * mm

    # formula and note, two columns
    colw = (R - L - 8 * mm) / 2
    for k, (head, x0) in enumerate(((t["f_head"], L), (t["n_head"], L + colw + 8 * mm))):
        yy = y
        grey(0.33)
        c.setFont("SC-Medium", 9)
        c.drawString(x0, yy, head)
        yy -= 7 * mm
        if k == 0:
            grey(0.04)
            c.setFont("SC-Medium", 11.5)
            for ln in t["formula"]:
                c.drawString(x0, yy, ln)
                yy -= 6.5 * mm
            yy -= 1 * mm
            body = t["f_note"]
        else:
            body = t["note"]
        grey(0.1)
        c.setFont("SC-Light", 9.5)
        for ln in wrap(body, "SC-Light", 9.5, colw):
            c.drawString(x0, yy, ln)
            yy -= 5.4 * mm

    # footer
    fy = 34 * mm
    c.setLineWidth(1.5)
    c.setStrokeColorRGB(0.04, 0.04, 0.04)
    c.line(L, fy, R, fy)
    yy = fy - 7 * mm
    for name, url in t["links"]:
        grey(0.04)
        c.setFont("SC-Medium", 8.5)
        c.drawString(L, yy, name)
        nx = L + pdfmetrics.stringWidth(name, "SC-Medium", 8.5) + 3 * mm
        grey(0.27)
        c.setFont("SC-Light", 8.5)
        c.drawString(nx, yy, url)
        c.linkURL("https://" + url, (nx, yy - 1.5 * mm, nx + pdfmetrics.stringWidth(url, "SC-Light", 8.5), yy + 3.5 * mm))
        yy -= 5.2 * mm
    grey(0.04)
    c.setFont("SC-Medium", 9)
    c.drawRightString(R, fy - 7 * mm - 2 * 5.2 * mm, t["by"])
    c.showPage()
    c.save()
    print("pdf:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    # "pdf", "pdf-zh", "xlsx", "template" or "rfq" builds only that kind; no argument builds all.
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(OUT, exist_ok=True)
    if what in ("all", "pdf"):
        build_pdfs()
    if what in ("all", "xlsx"):
        build_xlsx()
    if what in ("all", "template"):
        build_templates()
    if what in ("all", "rfq"):
        build_rfq()
    if what in ("all", "pdf-zh"):
        build_pdf_zh()
