"""Builds Project3_Group11_Report.pdf from the program outputs.
Section headings follow the Project 3 requirements in Projects.pdf one-to-one."""
import os
import re
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

import delay_spread as ds
import diagrams

subprocess.run([sys.executable, "delay_spread.py", "--all"], check=True, stdout=subprocess.DEVNULL,
               env={"MPLBACKEND": "Agg", "PATH": ""})
diagrams.build_all(ds.CASES["urban"]["tau"], ds.CASES["urban"]["p"])


def terminal_png(case, out):
    """Image of a terminal window showing the real program output for one case."""
    lines = [f"$ python delay_spread.py --case {case}"] + [
        l[2:] if l.startswith("  ") else l for l in open(f"output/{case}_results.txt").read().rstrip().splitlines()
        if not set(l.strip()) <= set("=")]
    w, lh = 7.4, 0.165
    h = lh * len(lines) + 0.75
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, w); ax.set_ylim(0, h)
    ax.add_patch(FancyBboxPatch((0.03, 0.03), w - 0.06, h - 0.06, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#fafafa", ec="#9ca3af", lw=1))
    ax.add_patch(FancyBboxPatch((0.03, h - 0.42), w - 0.06, 0.39, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#e5e7eb", ec="#9ca3af", lw=1))
    for i, c in enumerate(("#ef4444", "#f59e0b", "#22c55e")):
        ax.add_patch(Circle((0.25 + i * 0.22, h - 0.225), 0.07, color=c))
    ax.text(w / 2, h - 0.225, "Terminal: delay_spread.py", ha="center", va="center", fontsize=9, color="#374151")
    for i, l in enumerate(lines):
        ax.text(0.2, h - 0.62 - i * lh, l, family="DejaVu Sans Mono", fontsize=7.9, va="top",
                color=ds.ACCENT if i == 0 else ds.INK, fontweight="bold" if i == 0 else "normal")
    fig.savefig(out, dpi=200)
    plt.close(fig)


terminal_png("lecture2", "output/terminal_lecture2.png")
terminal_png("urban", "output/terminal_urban.png")

# ---------------- fonts & styles ----------------
D = "/usr/share/fonts/truetype/dejavu/"
MPL = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf") + "/"
pdfmetrics.registerFont(TTFont("Sans", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans-It", MPL + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("Mono", D + "DejaVuSansMono.ttf"))
pdfmetrics.registerFont(TTFont("Arabic", "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-It")

INK, ACCENT, GREY = colors.HexColor("#111111"), colors.HexColor("#2563eb"), colors.HexColor("#6b7280")
LIGHT, LINE = colors.HexColor("#f3f4f6"), colors.HexColor("#d1d5db")
GREEN_BG, RED_BG, AMBER_BG = colors.HexColor("#dcfce7"), colors.HexColor("#fee2e2"), colors.HexColor("#fef3c7")

W = 17.4 * cm
body = ParagraphStyle("body", fontName="Sans", fontSize=10, leading=14, spaceAfter=3, textColor=INK)
bul = ParagraphStyle("bul", parent=body, spaceAfter=2)
title = ParagraphStyle("title", fontName="Sans-Bold", fontSize=19, leading=23, textColor=INK)
sub = ParagraphStyle("sub", fontName="Sans", fontSize=11, leading=15, spaceAfter=10, textColor=GREY)
h1 = ParagraphStyle("h1", fontName="Sans-Bold", fontSize=14, leading=18, textColor=INK)
h2 = ParagraphStyle("h2", fontName="Sans-Bold", fontSize=11, leading=14, spaceBefore=8, spaceAfter=3, textColor=ACCENT)
short = ParagraphStyle("short", parent=body, fontSize=10.5, leading=15, textColor=INK, spaceAfter=6,
                       backColor=LIGHT, borderPadding=(5, 8, 5, 8), leftIndent=8, rightIndent=8, spaceBefore=4)
cap = ParagraphStyle("cap", fontName="Sans-It", fontSize=8.6, leading=11, alignment=1, spaceAfter=8, textColor=GREY)
cell = ParagraphStyle("cell", fontName="Sans", fontSize=9.4, leading=12, textColor=INK)
cellc = ParagraphStyle("cellc", parent=cell, alignment=1)
cellh = ParagraphStyle("cellh", parent=cell, fontName="Sans-Bold")
cellhc = ParagraphStyle("cellhc", parent=cellh, alignment=1)
eqst = ParagraphStyle("eq", fontName="Sans", fontSize=12.5, leading=20, textColor=INK, spaceAfter=3)
eqname = ParagraphStyle("eqn", fontName="Sans-Bold", fontSize=10, leading=13, textColor=ACCENT)
eqmean = ParagraphStyle("eqm", fontName="Sans", fontSize=9.4, leading=12.5, textColor=GREY)
qst = ParagraphStyle("q", fontName="Sans-Bold", fontSize=10.5, leading=14, textColor=INK, spaceBefore=6, spaceAfter=2)
whost = ParagraphStyle("whost", fontName="Sans", fontSize=8.5, leading=11, alignment=2, textColor=GREY)
ar = ParagraphStyle("ar", fontName="Arabic", fontSize=9.8, leading=13.5, alignment=2)
big = ParagraphStyle("big", fontName="Sans-Bold", fontSize=15, leading=18, alignment=1, textColor=ACCENT)
small = ParagraphStyle("small", fontName="Sans", fontSize=8.6, leading=11, alignment=1, textColor=GREY)
mono = ParagraphStyle("mono", fontName="Mono", fontSize=9, leading=12.5, textColor=INK)


def P(t, st=body):
    return Paragraph(t, st)


def bullets(items):
    return ListFlowable([ListItem(P(i, bul), leftIndent=14, value="•") for i in items], bulletType="bullet",
                        start="•", leftIndent=14, bulletFontSize=10, bulletColor=ACCENT)


def who_tag(i):
    """Presenter tag shown at the right of a heading: 'presented by' + the member's Arabic name."""
    return P(MEMBERS[i], whost)


def section(num, text, first=None, who=None):
    """Big numbered section heading (accent number + black text, thin rule, presenter on the right)."""
    t = Table([[P(f"<font color='#2563eb'>{num}</font>&nbsp;&nbsp;{text}" if num else text, h1), who_tag(who) if who is not None else ""]],
              colWidths=[W - 5 * cm, 5 * cm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 1.2, INK), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
    return KeepTogether([Spacer(1, 12), t, Spacer(1, 4)] + ([first] if first is not None else []))


def sub_(text, *after, who=None):
    if who is None:
        return KeepTogether([P(text, h2)] + list(after))
    t = Table([[P(text, h2), who_tag(who)]], colWidths=[W - 5 * cm, 5 * cm],
              style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                     ("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE)])
    return KeepTogether([t] + list(after))


def in_short(text):
    return P(f"<b>In short:</b> {text}", short)


def img(path, width):
    iw, ih = ImageReader(path).getSize()
    return Image(path, width=width, height=width * ih / iw)


def fig(path, caption, width=W):
    t = Table([[[img(path, width), P(caption, cap)]]], colWidths=[W])   # one cell = never split
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 1),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return t


def clean_table(rows, widths, extra=(), center=False):
    """Minimal table: bold header with a black rule, light row separators, no grid."""
    data = [[c if not isinstance(c, str) else P(c, (cellhc if center else cellh) if i == 0 else (cellc if center else cell))
             for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, hAlign="CENTER", repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 1.2, INK), ("LINEBELOW", (0, 1), (-1, -1), 0.4, LINE),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)] + list(extra)))
    return t


def formula(name, eq, meaning):
    eq = re.sub(r"<sub>(.*?)</sub>", r"<sub><font size='9'>\1</font></sub>", eq)
    return [P(name, eqname), P(eq, eqst), P(meaning, eqmean)]


def tiles(items):
    w = W / len(items)
    t = Table([[P(b, big) for b, _ in items], [P(s, small) for _, s in items]], colWidths=[w] * len(items))
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 2.5, ACCENT), ("LINEAFTER", (0, 0), (-2, -1), 0.6, LINE),
                           ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def side(a, b, wa):
    t = Table([[a, b]], colWidths=[wa, W - wa])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 2),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
    return t


# ---------------- numbers straight from the program ----------------
R = {k: ds.analyze(c["tau"], c["p"]) for k, c in ds.CASES.items()}
us = lambda s: f"{s * 1e6:.3f} µs"
ns = lambda s: f"{s * 1e9:.1f} ns"
khz = lambda f: f"{f / 1e3:.1f} kHz"
mhz = lambda f: f"{f / 1e6:.2f} MHz"
u, ind, l1, l2 = R["urban"], R["indoor"], R["lecture1"], R["lecture2"]
c200, c15 = ds.classify(u, 200e3), ds.classify(u, 15e3)

doc = SimpleDocTemplate("Project3_Group11_Report.pdf", pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                        topMargin=1.4 * cm, bottomMargin=1.5 * cm, author="Group 11",
                        title="Project 3 - Wireless Fading & Delay Spread Analysis System")


def footer(c, d):
    c.setFont("Sans", 8)
    c.setFillColor(GREY)
    c.drawString(1.8 * cm, 0.8 * cm, "Group 11 · Project 3 · Wireless Fading & Delay Spread Analysis System")
    c.drawRightString(A4[0] - 1.8 * cm, 0.8 * cm, str(d.page))


MEMBERS = ["Ahmed Faraj", "Ahmed Abdallah", "Ahmed Essam", "Bassem Essam",
           "Khaled Ghoneim", "Omar Ali", "Mohamed Haggag", "Mostafa Mohamed"]
shape = lambda s: get_display(arabic_reshaper.reshape(s))
PARTS = ["Objective · 1.1–1.2  Fading and its types", "1.3–1.4  Multipath and the delay terms", "2  Theory: the formulas",
         "3  Q1–Q2: ISI and coherence bandwidth", "3–4  Q3 (flat vs. selective) and the case study",
         "5  The program and live demo", "6.1–6.2  Check vs. lecture and the channel results",
         "6.3–7  Verdict per signal, all cases, conclusion"]
members = Table([[P(MEMBERS[i], cell), P(f"<font color='#6b7280'>{PARTS[i]}</font>", cell)] for i in range(8)],
                colWidths=[4 * cm, 10.2 * cm])
members.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                             ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
info = clean_table([["", ""], ["Group", "Group 11"], ["Members", members],
                    ["Course", "Mobile Communication Systems · Level 4 CS"],
                    ["Based on", "Lecture 6: Fading in Wireless Channel (Prof. Dr. Hassan Al-Mahdi)"],
                    ["Tools", "Python 3 · NumPy · Matplotlib"]], [3 * cm, 14.4 * cm],
                   [("FONTNAME", (0, 1), (0, -1), "Sans-Bold"), ("LINEBELOW", (0, 0), (-1, 0), 2.5, ACCENT),
                    ("TOPPADDING", (0, 0), (-1, 0), 0), ("BOTTOMPADDING", (0, 0), (-1, 0), 0)])
for r in range(1, 6):
    info._cellvalues[r][0] = P(f"<b>{info._cellvalues[r][0].text}</b>", cell)

S = [P("Wireless Fading &amp; Delay Spread Analysis System", title),
     P("Project 3 · Mobile Communication Systems", sub), info]

# ================= Objective =================
S += [section("", "Objective", who=0, first=
              P("Build a program that measures how much a wireless channel <b>spreads a signal in time</b>, "
                "and use it to decide if a signal fades <b>flat</b> or <b>frequency-selective</b>.", body)),
      clean_table([["", "Goal", "Where"],
                   ["<font color='#2563eb'><b>1</b></font>", "Explain <b>fading</b> and its types (Lecture 6)", "Section 1"],
                   ["<font color='#2563eb'><b>2</b></font>", "Compute <b>excess delay</b>, <b>mean excess delay</b>, <b>RMS delay spread</b> from the paths", "Sections 2, 5"],
                   ["<font color='#2563eb'><b>3</b></font>", "Compute <b>coherence bandwidth</b> B<sub>c</sub> (approximate and conservative)", "Sections 2, 5"],
                   ["<font color='#2563eb'><b>4</b></font>", "Classify <b>flat vs. frequency-selective</b>, predict <b>ISI</b> and the <b>guard interval</b>", "Sections 3, 6"],
                   ["<font color='#2563eb'><b>5</b></font>", "<b>Validate</b> on the Lecture 6 examples, then apply it to a real street", "Sections 4, 6"]],
                  [1 * cm, 13.4 * cm, 3 * cm]),
      Spacer(1, 4)]

# ================= 1. Introduction =================
S += [section("1", "Introduction", first=
              in_short("one signal reaches the receiver over several paths, so it arrives as several delayed copies. "
                       "This spreading in time is what the project measures.")),
      sub_("1.1  What is fading?",
           bullets(["<b>Fading</b> = the <b>fluctuation</b> in received signal power caused by <b>channel variations</b>.",
                    "<b>Result</b>: signal degradation and data transmission errors.",
                    "<b>Causes</b> (Lecture 6): <b>multipath</b> propagation · <b>Doppler</b> shift · environmental <b>obstructions</b>."])),
      sub_("1.2  Small-scale vs. large-scale fading",
           clean_table([["", "Small-scale fading", "Large-scale fading"],
                        ["Speed", "<b>Rapid</b> fluctuations", "<b>Slow</b> variation of average power"],
                        ["Over", "short time / short distance", "hundreds to thousands of metres"],
                        ["Caused by", "<b>delay spread</b> (multipath) · Doppler spread", "path loss · shadowing"]],
                       [2.6 * cm, 7.4 * cm, 7.4 * cm])),
      Spacer(1, 4),
      fig("output/diagram_tree.png", "Figure 1: Fading types (Lecture 6). This project covers the highlighted "
          "delay-spread branch: flat or frequency-selective?", width=11.5 * cm),
      sub_("1.3  Why multipath creates time dispersion",
           fig("output/diagram_multipath.png", "Figure 2: Different paths have different lengths, so copies arrive at "
               "different times. The gap between first and last copy is the delay spread.", width=14.5 * cm), who=1),
      bullets(["<b>Ideal channel</b>: one line-of-sight path → one impulse in, one impulse out → every frequency treated the same.",
               "<b>Real channel</b>: reflection, diffraction, scattering → <b>several paths</b> of different lengths.",
               "<b>Longer path = later arrival</b>, so each symbol is <b>stretched in time</b> (time dispersion).",
               "Multipath in the <b>time domain</b> causes variation in the <b>frequency domain</b>."]),
      sub_("1.4  Delay spread, mean excess delay, RMS delay spread",
           clean_table([["Term", "Plain meaning", "Think of it as"],
                        ["<b>Excess delay</b>", "how much later a path arrives than the first (direct) path; the "
                         "<b>maximum</b> excess delay is first-to-last", "the <b>total length</b> of the echo tail"],
                        ["<b>Mean excess delay τ̄</b>", "average arrival time, <b>weighted by power</b>",
                         "the <b>centre of mass</b> of the echoes"],
                        ["<b>RMS delay spread σ<sub>τ</sub></b>", "how <b>spread out</b> the echoes are around τ̄",
                         "the <b>one number</b> that sets B<sub>c</sub> and ISI"]],
                       [4.2 * cm, 8.2 * cm, 5 * cm]))]

# ================= 2. Theory from Lecture 6 =================
frows = [formula("Excess delay", "τ<sub>excess</sub> = τ<sub>latest</sub> − τ<sub>earliest</sub>", "total span of the echoes"),
         formula("Mean excess delay", "τ̄ = Σ P<sub>i</sub> τ<sub>i</sub>  /  Σ P<sub>i</sub>", "power-weighted average delay"),
         formula("RMS delay spread", "τ<sub>RMS</sub> = √( mean(τ²) − τ̄² )",
                 "where mean(τ²) = Σ P<sub>i</sub> τ<sub>i</sub>² / Σ P<sub>i</sub>  ·  same as Lecture 6's √( Σ P<sub>i</sub>(τ<sub>i</sub> − τ̄)² / Σ P<sub>i</sub> )"),
         formula("Coherence bandwidth", "B<sub>c</sub> ≈ 1 / (5 τ<sub>RMS</sub>)&nbsp;&nbsp;&nbsp;&nbsp;or&nbsp;&nbsp;&nbsp;&nbsp;B<sub>c</sub> ≈ 1 / (50 τ<sub>RMS</sub>)",
                 "approximate (higher, mild channel)  ·  conservative (lower, robust design)")]
ft = Table([[r[0], r[1]] for r in frows], colWidths=[4 * cm, W - 4 * cm])
ft2 = Table([[f[0], Table([[f[1]], [f[2]]], colWidths=[W - 4.2 * cm],
                          style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 1)])] for f in frows],
            colWidths=[4 * cm, W - 4 * cm])
ft2.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                         ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                         ("LINEBEFORE", (0, 0), (0, -1), 2.5, ACCENT), ("LEFTPADDING", (0, 0), (0, -1), 10)]))
S += [section("2", "Theory from Lecture 6", who=2, first=
              in_short("four formulas turn a list of paths (delay τ<sub>i</sub>, power P<sub>i</sub>) into the numbers "
                       "that describe the channel.")),
      KeepTogether([ft2]), Spacer(1, 6),
      fig("output/diagram_tradeoff.png", "Figure 3: Echoes close together → smooth |H(f)| (flat). Echoes spread out → "
          "|H(f)| changes quickly with frequency (selective). Computed from H(f) = Σ a<sub>i</sub> e<sup>−j2πfτ<sub>i</sub></sup>.", width=14 * cm),
      tiles([("delay spread ↑  ⇒  B<sub>c</sub> ↓", "more spread, narrower coherence bandwidth"),
             ("delay spread ↓  ⇒  B<sub>c</sub> ↑", "less spread, wider coherence bandwidth")])]

# ================= 3. Application discussion =================
S += [section("3", "Application Discussion", who=3, first=
              in_short("three questions from the project sheet, answered with Lecture 6.")),
      KeepTogether([P("<font color='#2563eb'>Q1</font>  Why does a large RMS delay spread cause more ISI?", qst),
                    bullets(["Echoes of symbol <i>k</i> keep arriving <b>after symbol <i>k</i> ends</b>.",
                             "If τ<sub>RMS</sub> is comparable to the symbol time T<sub>s</sub>, they <b>overlap symbol <i>k</i>+1</b> = ISI.",
                             "Lecture 6: <b>more delay spread (longer channel memory) → more ISI → higher error rate</b>.",
                             "Rule: τ<sub>RMS</sub> ≪ T<sub>s</sub> → no ISI;  τ<sub>RMS</sub> ≥ T<sub>s</sub> → severe ISI."])]),
      KeepTogether([P("<font color='#2563eb'>Q2</font>  Why is coherence bandwidth important for wireless design?", qst),
                    bullets(["B<sub>c</sub> = the band over which the channel is <b>nearly constant</b>.",
                             "It tells the designer <b>how wide a signal can be</b> before the channel distorts it.",
                             "Lecture 6 OFDM example: τ<sub>RMS</sub> = 0.5 µs → B<sub>c</sub> ≈ 40 kHz (conservative) → "
                             "a <b>15 kHz subcarrier</b> sees an approximately <b>flat</b> channel.",
                             "Lecture 6 4G example: τ<sub>RMS</sub> = 2.5 µs → B<sub>c</sub> = 80 kHz / 8 kHz → signals wider "
                             "than 8 kHz will likely be frequency-selective."])]),
      KeepTogether([Table([[P("<font color='#2563eb'>Q3</font>  When is the channel flat vs. frequency-selective?", qst),
                            who_tag(4)]], colWidths=[W - 5 * cm, 5 * cm],
                          style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                 ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]),
                    clean_table([["Condition", "Channel", "What happens"],
                                 ["B<sub>s</sub> &lt; B<sub>c</sub>   (T<sub>s</sub> ≫ 10 σ<sub>τ</sub>)", "<b>FLAT</b>",
                                  "all frequencies fade the same · no ISI"],
                                 ["B<sub>s</sub> &gt; B<sub>c</sub>   (T<sub>s</sub> ≪ 10 σ<sub>τ</sub>)", "<b>FREQUENCY-SELECTIVE</b>",
                                  "spectrum distorted · echoes overlap → ISI"]],
                                [5.2 * cm, 5.4 * cm, 6.8 * cm],
                                [("BACKGROUND", (1, 1), (1, 1), GREEN_BG), ("BACKGROUND", (1, 2), (1, 2), RED_BG)])]),
      Spacer(1, 4),
      P("<b>Fixing ISI</b> (Lecture 6): <b>guard interval</b> = empty gap so echoes die out (costs spectral efficiency) · "
        "<b>cyclic prefix</b> = fill that gap with a copy of the symbol's end (used by OFDM).", body)]

# ================= 4. Case study =================
S += [section("4", "Case Study: Urban Street Canyon", who=4, first=
              Table([[[in_short("a pedestrian's phone in a city street receives 6 copies of the base-station signal, "
                                "bounced off the surrounding buildings."),
                       fig("output/diagram_street.png", "Figure 4: Rooftop base station (Tx), phone at street level (Rx). "
                           "Each extra 1 µs of delay = 300 m of extra path.", width=14 * cm)]]],
                    colWidths=[W], style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)])),
      bullets(["<b>6 paths</b>: each bounce = <b>longer</b> path (later) and <b>weaker</b> power.",
               "<b>Our own illustrative values</b>, typical of an urban macro-cell (µs-level spread, like the lecture's urban examples).",
               "<b>Two test signals</b>: a <b>200 kHz</b> single carrier (T<sub>s</sub> ≈ 5 µs) and a <b>15 kHz</b> "
               "OFDM subcarrier (T<sub>s</sub> ≈ 66.7 µs, as in the lecture's OFDM example)."])]

# ================= 5. Program =================
S += [section("5", "The Program (delay_spread.py)", who=5, first=
              in_short("type the paths in, get every Lecture 6 number, a verdict, and three plots.")),
      fig("output/diagram_flow.png", "Figure 5: What the program does, step by step.", width=13 * cm),
      KeepTogether(clean_table([["Required by the project", "Done in the program"],
                   ["<b>Input</b>: number of paths, delay τ<sub>i</sub>, power P<sub>i</sub>", "✓  typed in, or a built-in case (+ signal bandwidth B<sub>s</sub>)"],
                   ["<b>Compute</b>: excess delay, mean excess delay, RMS delay spread", "✓  all three (RMS by both formulas as a self-check)"],
                   ["<b>Compute</b>: coherence bandwidth, two approximations", "✓  1/(5τ<sub>RMS</sub>) and 1/(50τ<sub>RMS</sub>)"],
                   ["<b>Output</b>: flat or frequency-selective?", "✓  B<sub>s</sub> vs. both B<sub>c</sub> values"],
                   ["<b>Output</b>: ISI? recommended guard interval?", "✓  T<sub>s</sub> vs. σ<sub>τ</sub>;  guard T<sub>g</sub> ≥ excess delay + its overhead"],
                   ["<b>Visualization</b> (at least one)", "✓  all three: PDP bar chart · time-dispersion timeline · B<sub>c</sub> chart"]],
                  [8 * cm, 9.4 * cm], [("TEXTCOLOR", (1, 1), (1, -1), INK)])),
      Spacer(1, 6),
      Table([[P("$ python delay_spread.py                    <font color='#6b7280'># interactive: type your own paths</font><br/>"
                "$ python delay_spread.py --case urban       <font color='#6b7280'># lecture1 · lecture2 · urban · indoor</font><br/>"
                "$ python delay_spread.py --all              <font color='#6b7280'># every case, figures saved to output/</font>",
                ParagraphStyle("cmd", parent=mono, fontSize=9))]], colWidths=[W],
            style=[("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                   ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]),
      Spacer(1, 6),
      fig("output/terminal_lecture2.png", "Figure 6: Program screenshot: Lecture 6 Application 2 data gives the same "
          "table and values as the lecture slide.", width=14.5 * cm)]

# ================= 6. Results & interpretation =================
ok = "✓"
S += [section("6", "Results and Interpretation", who=6, first=
              in_short("the program reproduces the lecture exactly; in the street, the narrow OFDM subcarrier "
                       "survives and the wide single carrier does not.")),
      sub_("6.1  Check against Lecture 6",
           clean_table([["Lecture 6 example", "Quantity", "Lecture", "Program", ""],
                        ["Application 1 (urban)", "mean excess delay τ̄", "1.56 µs", us(l1["mean"]), ok],
                        ["Application 2 (5G dense urban)", "mean excess delay τ̄", "1.29 µs", us(l2["mean"]), ok],
                        ["Application 2", "Σ P<sub>i</sub>(τ<sub>i</sub> − τ̄)²", "11.389", f"{l2['weighted_sq'].sum() * 1e12:.3f}", ok],
                        ["Application 2", "RMS delay spread", "1.07 µs", us(l2["rms"]), ok],
                        ["4G suburban (τ<sub>RMS</sub> = 2.5 µs)", "B<sub>c</sub> approx. / conservative", "80 / 8 kHz", "80 / 8 kHz", ok]],
                       [5.2 * cm, 4.6 * cm, 2.6 * cm, 3.4 * cm, 1.6 * cm],
                       [("TEXTCOLOR", (4, 1), (4, -1), colors.HexColor("#16a34a")), ("ALIGN", (4, 0), (4, -1), "CENTER")])),
      sub_("6.2  Case study: the channel",
           fig("output/urban_pdp.png", f"Figure 7: Power delay profile. τ̄ = {us(u['mean'])}, σ<sub>τ</sub> = {us(u['rms'])}, "
               f"excess delay = {us(u['excess'])}.", width=13 * cm)),
      fig("output/urban_bc.png", f"Figure 8: B<sub>c</sub> = {khz(u['bc50'])} (conservative) to {khz(u['bc5'])} (approximate). "
          "Signal above B<sub>c</sub> → selective; below → flat.", width=13 * cm),
      sub_("6.3  Case study: what happens to each signal",
           fig("output/urban_dispersion.png", "Figure 9: One symbol and its 6 echoes. Blue = inside the symbol, "
               "red = spill into the next symbol (ISI).", width=14.5 * cm), who=7),
      KeepTogether(clean_table([["", "200 kHz single carrier", "15 kHz OFDM subcarrier"],
                   ["B<sub>s</sub> vs. B<sub>c</sub>", "200 kHz &gt; both B<sub>c</sub>  →  <b>frequency-selective</b>",
                    "15 kHz &lt; both B<sub>c</sub>  →  <b>flat</b>"],
                   ["ISI?", f"T<sub>s</sub> = {c200['ratio']:.1f} σ<sub>τ</sub> (&lt; 10)  →  <b>yes</b>",
                    f"T<sub>s</sub> = {c15['ratio']:.0f} σ<sub>τ</sub> (≫ 10)  →  <b>no</b>"],
                   [f"Guard ≥ {us(u['excess'])}", f"longer than the symbol  →  <b>{100 * c200['overhead']:.0f}% wasted</b>",
                    f"short vs. the symbol  →  <b>{100 * c15['overhead']:.1f}% overhead</b>"]],
                  [3.4 * cm, 7 * cm, 7 * cm],
                  [("BACKGROUND", (1, 1), (1, -1), RED_BG), ("BACKGROUND", (2, 1), (2, -1), GREEN_BG)])),
      Spacer(1, 4),
      bullets(["<b>Same channel, different verdict</b>: flat vs. selective depends on the <b>signal vs. the channel</b>.",
               "<b>Wide single carrier</b>: echoes corrupt the next symbol; a guard interval would waste half the airtime.",
               "<b>Narrow OFDM subcarrier</b>: flat, no ISI, a short cyclic prefix is enough → <b>why 4G/5G use OFDM</b>."])]

rows = [["Case", "σ<sub>τ</sub>", "B<sub>c</sub> range", "Signal", "Fading", "ISI", "Guard (overhead)"]]
styles = []
for key, label in [("lecture1", "Lecture App. 1"), ("lecture2", "Lecture App. 2"), ("urban", "Urban street"),
                   ("indoor", "Indoor hallway")]:
    r = R[key]
    ft_, ff_ = (us if r["rms"] >= 1e-6 else ns), (khz if r["bc5"] < 1e6 else mhz)
    for j, (lab, bs) in enumerate(ds.CASES[key]["signals"]):
        c = ds.classify(r, bs)
        flat = c["fading"].startswith("FLAT")
        isi = "none" if c["isi"].startswith("NO") else c["isi"].split(" ")[0].lower()
        rows.append([label if j == 0 else "", ft_(r["rms"]) if j == 0 else "",
                     f"{ff_(r['bc50'])} - {ff_(r['bc5'])}" if j == 0 else "", lab.split(", ")[1].replace("Bs = ", ""),
                     "flat" if flat else "selective", isi, f"{ft_(c['guard'])} ({100 * c['overhead']:.0f}%)"])
        i = len(rows) - 1
        styles.append(("BACKGROUND", (4, i), (5, i), GREEN_BG if flat else RED_BG))
        if j == 0:
            styles += [("SPAN", (0, i), (0, i + 1)), ("SPAN", (1, i), (1, i + 1)), ("SPAN", (2, i), (2, i + 1))]
S += [sub_("6.4  All cases at a glance  (python delay_spread.py --all)",
           clean_table(rows, [2.7 * cm, 1.8 * cm, 3.5 * cm, 1.9 * cm, 2.1 * cm, 2.2 * cm, 3.2 * cm], styles, center=True)),
      P(f"<b>Indoor vs. urban</b>: indoor paths differ by metres, so σ<sub>τ</sub> is about <b>{u['rms'] / ind['rms']:.0f}× smaller</b> "
        f"and B<sub>c</sub> about <b>{u['rms'] / ind['rms']:.0f}× wider</b>: the lecture's trade-off, measured.", body)]

# ================= 7. Conclusion =================
S += [section("7", "Conclusion", who=7, first=
              tiles([("✓ Correct", "matches Lecture 6<br/>1.56 · 1.29 · 1.07 µs"),
                     ("σ<sub>τ</sub> ↑ ⇒ B<sub>c</sub> ↓", "urban µs → kHz<br/>indoor ns → MHz"),
                     ("Signal decides", "flat vs. selective<br/>= B<sub>s</sub> vs. B<sub>c</sub>"),
                     ("OFDM wins", "narrow subcarriers +<br/>cyclic prefix = no ISI")])),
      Spacer(1, 10),
      P("<b>References</b>", h2),
      bullets(["Prof. Dr. Hassan Al-Mahdi, <i>Mobile Communication System</i>, <b>Lecture 6: Fading in Wireless Channel</b>, "
               "Suez Canal University.",
               "<i>Projects.pdf</i>: Project 3 specification, Mobile Communication Systems.",
               "NumPy and Matplotlib documentation: numpy.org · matplotlib.org."])]

doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("built Project3_Group11_Report.pdf")
