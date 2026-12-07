"""Build the 48 x 36 in poster (editable .pptx) from reports/poster/poster_text.md,
the poster figures in reports/figures/poster/, and the design tokens in
src/miso/poster_style.py. Layout follows the box design spec (DESIGN.md):
title band, one hero band (H1 vs H2 vs H3), then 4 story columns.
`make poster` runs this, then converts to PDF with LibreOffice."""
import re
import sys
from pathlib import Path

import segno
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from miso.poster_layout import LINE, height_in, segments, text_width_in, wrap_rich  # noqa: E402
from miso.poster_style import PALETTE, SERIES, SIZES  # noqa: E402

HERE = ROOT / "reports/poster"
FIGS = ROOT / "reports/figures/poster"
OUT = HERE / "poster.pptx"
QR_URL = "https://github.com/jorelsantos/si670-miso-forecast/blob/main/reports/poster/SOURCES.md"
REPO_SHORT = "github.com/jorelsantos/si670-miso-forecast"

C = {k: RGBColor.from_string(v.lstrip("#")) for k, v in PALETTE.items()}
C["me"], C["miso"] = C["blue"], C["maize_dark"]  # text color keys for my model and MISO
TEXT, DISPLAY = "Inter", "Inter Display"
PT = dict(title=120, subtitle=40, author=48, affil=30, header=56, chip=40, hero_value=170, hero_label=32,
          hero_ctx=26, call_value=120, call_label=28, call_ctx=26, body=28, caption=26, refs=20)
PAGE_W, PAGE_H, M = 48.0, 36.0, 1.0
GUT = 0.6
COL = (PAGE_W - 2 * M - 11 * GUT) / 12
STORY_W = 3 * COL + 2 * GUT
STORY_X = [M + i * (STORY_W + GUT) for i in range(4)]
BAND_H = 5.6
STORY_TOP, STORY_BOTTOM = 11.7, 35.2
BLOCK, SECTION, PAD = 0.35, 0.7, 0.45
BULLET_INDENT = 0.42


def sections():
    out, key = {}, None
    for line in (HERE / "poster_text.md").read_text().splitlines():
        if line.startswith("## "):
            key = line[3:].strip()
            out[key] = []
        elif key and line.strip() and not line.startswith("<!--"):
            out[key].append(line.strip())
    return out


S = sections()


def bullets(key):
    return [b[2:] for b in S[key] if b.startswith("- ")]


def para(key):
    return " ".join(S[key])


def hero(hid):
    for row in S["HERO"]:
        parts = [p.strip() for p in row[2:].split("|")]
        if parts[0] == hid:
            return dict(value=parts[1], label=parts[2], ctx=parts[3])
    raise KeyError(hid)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(PAGE_W), Inches(PAGE_H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
SH = slide.shapes


def rect(name, x, y, w, h, fill, rounded=False):
    s = SH.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.name = name
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    if rounded:
        s.adjustments[0] = min(0.5, 0.15 / min(w, h))
    return s


def textbox(name, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    """paras: list of dicts(text, size, color, bold, family, bullet, space_before)."""
    s = SH.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    s.name = name
    tf = s.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, p in enumerate(paras):
        P = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        P.alignment = align
        P.line_spacing = Pt(p["size"] * p.get("line", LINE))
        P.space_before = Pt(p.get("space_before", 0))
        P.space_after = Pt(0)
        # Multi-run paragraphs support **bold** markup. Single-line paragraphs
        # (titles, big numbers) keep one run so the app never re-wraps them.
        marl = BULLET_INDENT if p.get("bullet") else 0
        fam = p.get("family", TEXT)
        lines = wrap_rich(p["text"], p["size"], w - marl, fam, p.get("bold", False))
        if len(lines) == 1:
            for t, b, key in segments(p["text"], p.get("bold", False)):
                r = P.add_run()
                r.text = t
                r.font.name = fam
                r.font.size = Pt(p["size"])
                r.font.bold = b
                r.font.color.rgb = C[key] if key else p.get("color", C["ink"])
        else:
            for li, line in enumerate(lines):
                if li:
                    P.add_line_break()
                for ui, unit in enumerate(line):
                    for pi, (word, b, key) in enumerate(unit):
                        r = P.add_run()
                        r.text = (" " if ui and pi == 0 else "") + word
                        r.font.name = fam
                        r.font.size = Pt(p["size"])
                        r.font.bold = b
                        r.font.color.rgb = C[key] if key else p.get("color", C["ink"])
        if p.get("bullet"):
            pPr = P._p.get_or_add_pPr()
            pPr.set("marL", str(Inches(BULLET_INDENT)))
            pPr.set("indent", str(-Inches(BULLET_INDENT)))
            clr = pPr.makeelement(qn("a:buClr"), {})
            srgb = clr.makeelement(qn("a:srgbClr"), {"val": p.get("bullet_color", PALETTE["blue"]).lstrip("#")})
            clr.append(srgb)
            pPr.append(clr)
            pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": TEXT}))
            pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "\u2022"}))
    return s


def measure(paras, w):
    total = 0.0
    for p in paras:
        ww = w - (BULLET_INDENT if p.get("bullet") else 0)
        nl = len(wrap_rich(p["text"], p["size"], ww, p.get("family", TEXT), p.get("bold", False)))
        total += nl * p["size"] * p.get("line", LINE) / 72 + p.get("space_before", 0) / 72
    return total


def body_paras(items, color=None, bullet=True, size=None, gap=10, bullet_color=None):
    size = size or PT["body"]
    out = []
    for i, t in enumerate(items):
        d = dict(text=t, size=size, color=color or C["ink"], bullet=bullet, space_before=gap if i else 0)
        if bullet_color:
            d["bullet_color"] = bullet_color
        out.append(d)
    return out


class Column:
    def __init__(self, idx, x=None, w=None, top=STORY_TOP):
        self.idx, self.x, self.w, self.y = idx, STORY_X[idx] if x is None else x, w or STORY_W, top

    def text(self, name, paras, gap_after=BLOCK):
        h = measure(paras, self.w) + 0.06
        textbox(name, self.x, self.y, self.w, h, paras)
        self.y += h + gap_after
        return h

    def header(self, num, title, color=None, chip_fill=None, chip_text=None):
        d = 0.95
        chip = SH.add_shape(MSO_SHAPE.OVAL, Inches(self.x), Inches(self.y + 0.02), Inches(d), Inches(d))
        chip.name = f"Header chip {num}"
        chip.fill.solid()
        chip.fill.fore_color.rgb = chip_fill or C["maize"]
        chip.line.fill.background()
        chip.shadow.inherit = False
        tf = chip.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        P = tf.paragraphs[0]
        P.alignment = PP_ALIGN.CENTER
        r = P.add_run()
        r.text = str(num)
        r.font.name, r.font.size, r.font.bold = DISPLAY, Pt(PT["chip"]), True
        r.font.color.rgb = chip_text or C["blue"]
        h = PT["header"] * LINE / 72
        textbox(f"Header {num} {title}", self.x + d + 0.3, self.y + (d - h) / 2 + 0.02, self.w - d - 0.3, h,
                [dict(text=title, size=PT["header"], bold=True, family=DISPLAY, color=color or C["blue"])])
        self.y += max(d, h) + 0.4

    def figure(self, key, title, note):
        w, h = SIZES[key]
        self.text(f"Chart title {key}", [dict(text=title, size=PT["body"], bold=True, color=C["ink"])], gap_after=0.12)
        pic = SH.add_picture(str(FIGS / f"{key}.png"), Inches(self.x), Inches(self.y), Inches(w), Inches(h))
        pic.name = f"Figure {key}"
        self.y += h + 0.1
        self.text(f"Caption {key}", [dict(text=note, size=PT["caption"], color=C["gray_text"])])

    def callout(self, hid, value_color):
        hd = hero(hid)
        vw = text_width_in(hd["value"], PT["call_value"], DISPLAY, True) + 0.1
        vh = PT["call_value"] * LINE / 72
        textbox(f"Callout {hid} value", self.x, self.y, vw, vh,
                [dict(text=hd["value"], size=PT["call_value"], bold=True, family=DISPLAY, color=value_color)])
        lx, lw = self.x + vw + 0.35, self.w - vw - 0.35
        paras = [dict(text=hd["label"], size=PT["call_label"], bold=True, color=C["ink"]),
                 dict(text=hd["ctx"], size=PT["call_ctx"], color=C["gray_text"], space_before=6)]
        if lw < 5.5:  # wide value: stack the label under it
            lh = measure(paras, self.w) + 0.06
            textbox(f"Callout {hid} label", self.x, self.y + vh + 0.05, self.w, lh, paras)
            self.y += vh + 0.05 + lh + BLOCK
            return
        lh = measure(paras, lw) + 0.06
        textbox(f"Callout {hid} label", lx, self.y + max(0, (vh - lh) / 2), lw, lh, paras)
        self.y += max(vh, lh) + BLOCK

    def check(self):
        assert self.y - BLOCK <= STORY_BOTTOM + 1e-6, f"column {self.idx + 1} overflows: ends at {self.y - BLOCK:.2f} in"


# ---------- title band ----------
rect("BG title band", 0, 0, PAGE_W, BAND_H, C["blue"])
rect("BG maize rule", 0, BAND_H, PAGE_W, 0.15, C["maize"])
title_lines = S["TITLE"]
title = " ".join(title_lines)
TW = 8 * COL + 7 * GUT
tp = [dict(text=t, size=PT["title"], bold=True, family=DISPLAY, color=C["white"], line=1.05) for t in title_lines]
th = measure(tp, TW) + 0.06
sp = [dict(text=para("SUBTITLE"), size=PT["subtitle"], color=RGBColor.from_string("D6DEE8"))]
sh = measure(sp, TW) + 0.06
ty = (BAND_H - th - 0.3 - sh) / 2
textbox("Title", M, ty, TW, th, tp)
textbox("Subtitle", M, ty + th + 0.3, TW, sh, sp)
AX = M + 8 * (COL + GUT)
AW = PAGE_W - M - AX
ap = [dict(text=para("AUTHOR"), size=PT["author"], bold=True, family=DISPLAY, color=C["white"]),
      dict(text=para("AFFILIATION"), size=PT["affil"], color=RGBColor.from_string("D6DEE8"), space_before=14)]
ah = measure(ap, AW) + 0.06
textbox("Author", AX, (BAND_H - ah) / 2, AW, ah, ap)

# ---------- hero band ----------
HERO_TOP, HERO_H = BAND_H + 0.15 + 0.5, 4.8
CARD_W = 4 * COL + 3 * GUT
for i, (hid, col) in enumerate([("H1", C["blue"]), ("H2", C["maize_dark"]), ("H3", C["blue"])]):
    hd = hero(hid)
    x = M + i * (CARD_W + GUT)
    rect(f"BG hero card {hid}", x, HERO_TOP, CARD_W, HERO_H, C["panel"], rounded=True)
    iw = CARD_W - 2 * PAD
    lp = [dict(text=hd["label"], size=PT["hero_label"], bold=True, color=C["gray_text"])]
    lh = measure(lp, iw) + 0.04
    vp = [dict(text=hd["value"], size=PT["hero_value"], bold=True, family=DISPLAY, color=col)]
    vh = PT["hero_value"] * 1.1 / 72
    cp = [dict(text=hd["ctx"], size=PT["hero_ctx"], color=C["gray_text"])]
    ch = measure(cp, iw) + 0.04
    y = HERO_TOP + PAD
    textbox(f"Hero {hid} label", x + PAD, y, iw, lh, lp)
    y += lh + 0.1
    vbox = textbox(f"Hero {hid} value", x + PAD, y, iw, vh, vp)
    vbox.text_frame.paragraphs[0].line_spacing = Pt(PT["hero_value"] * 1.1)
    y += vh + 0.1
    textbox(f"Hero {hid} context", x + PAD, y, iw, ch, cp)
    assert y + ch <= HERO_TOP + HERO_H - 0.2, f"hero card {hid} overflows"

# ---------- column 1: question, data and method ----------
c1 = Column(0)
c1.header(1, "The question")
c1.text("Body problem", [dict(text=para("PROBLEM"), size=PT["body"])])
c1.text("Body why", body_paras(bullets("WHY_IT_MATTERS")), gap_after=SECTION)
c1.header(2, "Data and method")
c1.figure("fig1", *S["CHART_fig1"])
c1.text("Body data", body_paras(bullets("DATA")))
c1.text("Body method", body_paras(bullets("METHOD")))
c1.check()

# ---------- column 2: results ----------
c2 = Column(1)
c2.header(3, "Results")
c2.figure("fig3", *S["CHART_fig3"])
c2.text("Body results", body_paras(bullets("RESULTS")), gap_after=BLOCK + 0.15)
c2.figure("fig2", *S["CHART_fig2"])
c2.check()

# ---------- column 3: limits, drift ----------
c3 = Column(2)
c3.header(4, "Limits")
c3.callout("H5", C["blue"])
c3.text("Body limits", body_paras(bullets("LIMITS")), gap_after=SECTION)
c3.header(5, "Drift in 2025")
c3.callout("H4", C["blue"])
c3.figure("fig4", *S["CHART_fig4"])
c3.text("Body drift", body_paras(bullets("DRIFT")))
c3.check()

# ---------- column 4: DTE corner, conclusions, references, QR ----------
x4 = STORY_X[3]
dte_top = STORY_TOP
c4 = Column(3, x=x4 + PAD, w=STORY_W - 2 * PAD, top=dte_top + PAD)
bg_dte = rect("BG DTE panel", x4, dte_top, STORY_W, 1, C["maize_tint"], rounded=True)
c4.header(6, "DTE corner: your bill")
c4.callout("H6", C["ink"])
c4.text("Body DTE", body_paras(bullets("DTE_CORNER")), gap_after=0)
bg_dte.height = Inches(c4.y + PAD - dte_top)
con_top = c4.y + PAD + SECTION
c4b = Column(3, x=x4 + PAD, w=STORY_W - 2 * PAD, top=con_top + PAD)
bg_con = rect("BG conclusions panel", x4, con_top, STORY_W, 1, C["blue"], rounded=True)
c4b.header(7, "Conclusions", color=C["white"])
c4b.text("Body conclusions", body_paras(bullets("CONCLUSIONS"), color=C["white"], bullet_color=PALETTE["maize"]), gap_after=0)
bg_con.height = Inches(c4b.y + PAD - con_top)
c4c = Column(3, top=c4b.y + PAD + SECTION)
refs = [re.sub(r"^\d\.\s*", "", r) for r in S["REFERENCES_SHORT"]]
rp = [dict(text="References", size=PT["refs"] + 2, bold=True, color=C["gray_text"])]
rp += [dict(text=f"{i}. {r}", size=PT["refs"], color=C["gray_text"], space_before=4) for i, r in enumerate(refs, 1)]
c4c.text("References", rp, gap_after=BLOCK)
QR_SIZE = 2.6
qr_y = c4c.y
qr_png = HERE / "qr_sources.png"
segno.make(QR_URL, error="m").save(str(qr_png), scale=20, border=1, dark=PALETTE["blue"])
pic = SH.add_picture(str(qr_png), Inches(x4), Inches(qr_y), Inches(QR_SIZE), Inches(QR_SIZE))
pic.name = "QR code"
qp = [dict(text=para("QR_CAPTION"), size=PT["refs"] + 4, bold=True, color=C["blue"]),
      dict(text=REPO_SHORT, size=PT["refs"], color=C["gray_text"], space_before=6),
qw = STORY_W - QR_SIZE - 0.4
qh = measure(qp, qw) + 0.06
textbox("QR caption", x4 + QR_SIZE + 0.4, qr_y, qw, qh, qp)
c4c.y = qr_y + max(QR_SIZE, qh) + BLOCK
c4c.check()

prs.core_properties.title = title
prs.core_properties.author = "Jor-El Santos"
prs.save(OUT)
print(f"wrote {OUT}; column ends (in): {c1.y - BLOCK:.2f}, {c2.y - BLOCK:.2f}, {c3.y - BLOCK:.2f}, {c4c.y - BLOCK:.2f}")
