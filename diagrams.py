"""Concept diagrams for the report (drawn with Matplotlib). Saved to output/diagram_*.png."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

import delay_spread as ds  # shares the plot theme (rcParams) and colours

INK, ACCENT, RED, GREEN, GREY = ds.INK, ds.ACCENT, ds.RED, ds.GREEN, "#6b7280"
BLUE, LIGHT, HI_FC = INK, "white", "#dbeafe"   # boxes: white with black outline; highlight = light accent
os.makedirs("output", exist_ok=True)


def box(ax, x, y, w, h, text, fc=LIGHT, ec=BLUE, fs=9, bold=False, color="black"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                                fc=fc, ec=ec, lw=1.4))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal",
            color=color)


def tower(ax, x, h):
    ax.add_patch(Polygon([[x - 0.35, 0], [x + 0.35, 0], [x, h]], closed=True, fc="none", ec=BLUE, lw=2))
    ax.plot([x - 0.2, x + 0.2], [h * 0.45, h * 0.45], color=BLUE, lw=1.5)
    for r in (0.35, 0.6):
        ax.add_patch(matplotlib.patches.Arc((x, h), r * 2, r * 2, theta1=-40, theta2=40, color=BLUE, lw=1.2))
    ax.text(x, -0.55, "Tx", ha="center", fontsize=9, fontweight="bold")


def phone(ax, x):
    ax.add_patch(FancyBboxPatch((x - 0.18, 0), 0.36, 0.7, boxstyle="round,pad=0.02", fc=BLUE, ec=BLUE))
    ax.text(x, -0.55, "Rx", ha="center", fontsize=9, fontweight="bold")


# 1) Multipath -> echoes -> delay spread
def multipath():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1.25, 1]})
    a.set_xlim(-0.5, 10.5), a.set_ylim(-1, 7.5), a.axis("off")
    a.plot([-0.5, 10.5], [0, 0], color=GREY, lw=1)
    tower(a, 0.6, 5)
    phone(a, 6.5)
    a.add_patch(Rectangle((8.5, 0), 1.6, 6.0, fc="#f3f4f6", ec=BLUE))
    a.add_patch(Rectangle((3.0, 0), 1.2, 1.2, fc="#f3f4f6", ec=BLUE))
    a.text(9.3, 6.3, "building", ha="center", fontsize=9.5, color=GREY)
    a.text(3.6, 0.45, "house", ha="center", fontsize=9.5, color=GREY)
    C1, C2, C3 = ACCENT, "#60a5fa", "#bfdbfe"
    paths = [((0.6, 5), (6.5, 0.7), C1, "direct (first, strongest)"),
             ((0.6, 5), (3.6, 1.2), C2, None), ((3.6, 1.2), (6.5, 0.7), C2, "scattered (later, weaker)"),
             ((0.6, 5), (8.5, 4.2), C3, None), ((8.5, 4.2), (6.5, 0.7), C3, "reflected (latest, weakest)")]
    for (x0, y0), (x1, y1), c, lab in paths:
        a.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="->", color=c, lw=1.8))
        if lab:
            a.plot([], [], color=c, lw=2, label=lab)
    a.legend(loc="upper center", fontsize=9, frameon=False)
    a.set_title("1. Multipath: one signal, several paths", fontsize=11, fontweight="bold", loc="left")

    tau, p, c = [0, 1.6, 3.6], [1, 0.6, 0.3], [C1, C2, C3]
    for t, pp, cc in zip(tau, p, c):
        b.plot([t, t], [0, pp], color=cc, lw=3)
        b.plot(t, pp, "o", color=cc)
    b.annotate("", xy=(3.6, 1.15), xytext=(0, 1.15), arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.4))
    b.text(1.8, 1.22, "DELAY SPREAD", ha="center", color=INK, fontweight="bold", fontsize=10)
    b.set_xlim(-0.5, 4.5), b.set_ylim(0, 1.4)
    b.set_xlabel("arrival delay τ (µs)"), b.set_ylabel("power")
    b.set_title("2. Receiver gets delayed copies (echoes)", fontsize=11, fontweight="bold", loc="left")
    b.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("output/diagram_multipath.png", dpi=170)
    plt.close(fig)


# 2) Fading classification tree (Lecture 6), our branch highlighted
def tree():
    fig, ax = plt.subplots(figsize=(11, 3.9))
    ax.set_xlim(0, 1), ax.set_ylim(0.05, 1), ax.axis("off")
    hi = dict(fc=HI_FC, ec=ACCENT)
    N = {"root": (0.5, 0.9, "Fading types", {}), "small": (0.28, 0.68, "Small-scale fading\n(rapid, short distance)", {}),
         "large": (0.78, 0.68, "Large-scale fading\n(slow, long distance)", {}),
         "delay": (0.15, 0.45, "Delay spread\n(multipath)", hi), "dopp": (0.42, 0.45, "Doppler spread\n(motion)", {}),
         "pl": (0.68, 0.45, "Path loss", {}), "sh": (0.89, 0.45, "Shadowing", {}),
         "flat": (0.07, 0.2, "Flat\nfading", hi), "fs": (0.23, 0.2, "Frequency-\nselective", hi),
         "fast": (0.36, 0.2, "Fast\nfading", {}), "slow": (0.49, 0.2, "Slow\nfading", {})}
    for a_, b_ in [("root", "small"), ("root", "large"), ("small", "delay"), ("small", "dopp"), ("large", "pl"),
                   ("large", "sh"), ("delay", "flat"), ("delay", "fs"), ("dopp", "fast"), ("dopp", "slow")]:
        ax.plot([N[a_][0], N[b_][0]], [N[a_][1] - 0.06, N[b_][1] + 0.06], color=GREY, lw=1.2)
    for k, (x, y, t, st) in N.items():
        box(ax, x, y, 0.2 if k in ("small", "large") else 0.14 if k not in ("flat", "fs", "fast", "slow") else 0.11,
            0.12, t, fs=9.5, bold=k in ("root", "delay", "flat", "fs"), **st)
    ax.annotate("THIS PROJECT", xy=(0.15, 0.13), xytext=(0.15, 0.06), ha="center", fontsize=9, fontweight="bold",
                color=ACCENT)
    fig.tight_layout()
    fig.savefig("output/diagram_tree.png", dpi=170)
    plt.close(fig)


# 3) Trade-off: delay spread vs coherence bandwidth, computed from H(f) = sum a_i e^{-j2 pi f tau_i}
def tradeoff():
    f = np.linspace(-2e6, 2e6, 2000)
    cases = [("Small delay spread", [0, 0.15e-6], [1, 0.6], "wide Bc → FLAT"),
             ("Large delay spread", [0, 1e-6, 2.4e-6, 3.8e-6], [1, 0.75, 0.5, 0.35], "narrow Bc → SELECTIVE")]
    fig, axes = plt.subplots(2, 2, figsize=(11, 4.4))
    for col, (name, tau, a, verdict) in enumerate(cases):
        h, H = axes[0, col], axes[1, col]
        for t, aa in zip(tau, a):
            h.plot([t * 1e6] * 2, [0, aa], color=ACCENT, lw=3)
            h.plot(t * 1e6, aa, "o", color=ACCENT)
        h.set_xlim(-0.3, 4.3), h.set_ylim(0, 1.2), h.set_title(f"{name}: h(τ)", fontsize=10, fontweight="bold")
        h.set_xlabel("τ (µs)", fontsize=10)
        Hf = np.abs(sum(aa * np.exp(-2j * np.pi * f * t) for t, aa in zip(tau, a)))
        H.plot(f / 1e6, Hf, color=RED if col else GREEN, lw=2)
        H.set_title(f"|H(f)|  →  {verdict}", fontsize=10, fontweight="bold", color=RED if col else GREEN)
        H.set_xlabel("frequency (MHz)", fontsize=10), H.set_ylim(0, max(Hf) * 1.15)
        for ax in (h, H):
            ax.spines[["top", "right"]].set_visible(False), ax.tick_params(labelsize=10)
    fig.tight_layout()
    fig.savefig("output/diagram_tradeoff.png", dpi=170)
    plt.close(fig)


# 4) Program flow
def flow():
    # drawn at ~the printed width (8 in) so 12 pt text stays ~10 pt on paper
    fig, ax = plt.subplots(figsize=(8, 2.5))
    ax.set_xlim(0, 1), ax.set_ylim(0, 1), ax.axis("off")
    steps = [("1  INPUT", "N paths\ndelays τᵢ\npowers Pᵢ\nbandwidth Bs"),
             ("2  COMPUTE", "excess delay\nmean delay τ̄\nRMS spread σ\nBc (two ways)"),
             ("3  DECIDE", "flat or\nselective?\nISI?\nguard interval"),
             ("4  OUTPUT", "results table\n+ 3 plots")]
    xs = [0.115, 0.375, 0.635, 0.885]
    for (t, d), x in zip(steps, xs):
        box(ax, x, 0.5, 0.21, 0.96, "", fc="white")
        ax.add_patch(Rectangle((x - 0.105, 0.78), 0.21, 0.2, fc=ACCENT, ec=ACCENT))
        ax.text(x, 0.88, t, ha="center", va="center", fontsize=12.5, fontweight="bold", color="white")
        ax.text(x, 0.39, d, ha="center", va="center", fontsize=12, linespacing=1.35)
    for x0, x1 in zip(xs, xs[1:]):
        ax.annotate("", xy=(x1 - 0.11, 0.45), xytext=(x0 + 0.11, 0.45),
                    arrowprops=dict(arrowstyle="-|>", color=INK, lw=2, mutation_scale=16))
    fig.tight_layout(pad=0.1)
    fig.savefig("output/diagram_flow.png", dpi=220)
    plt.close(fig)


# 5) Urban street canyon scenario sketch (case study)
def street(tau, p):
    fig, ax = plt.subplots(figsize=(11, 3.5))
    ax.set_xlim(-0.5, 16.5), ax.set_ylim(-1, 9.3), ax.axis("off")
    ax.plot([-0.5, 16.5], [0, 0], color=GREY, lw=1)
    blds = [(2.2, 1.3, 3.8), (4.0, 1.2, 2.6), (9.0, 1.2, 2.5), (11.0, 1.2, 4.5), (13.0, 1.2, 6.5), (15.0, 1.2, 8.5)]
    for x, w, h in blds:
        ax.add_patch(Rectangle((x, 0), w, h, fc="#f3f4f6", ec=BLUE))
    tower(ax, 0.4, 7)
    rx = 7.4
    phone(ax, rx)
    refl = [None, (4.6, 2.6), (9.0, 2.5), (11.0, 4.5), (13.0, 6.5), (15.0, 8.5)]
    cols = [matplotlib.colors.to_hex(matplotlib.colors.to_rgb(ACCENT) + (0,))[:7] for _ in tau]
    alph = [0.35 + 0.65 * (pp / max(p)) ** 0.5 for pp in p]
    names = ["first path", "near facade", "opposite facade", "corner building", "high-rise", "far tower"]
    for pt, c, n, t, pp, al in zip(refl, cols, names, tau, p, alph):
        c = matplotlib.colors.to_hex(tuple(1 - al * (1 - v) for v in matplotlib.colors.to_rgb(ACCENT)))
        if pt is None:
            ax.annotate("", xy=(rx, 0.7), xytext=(0.4, 7), arrowprops=dict(arrowstyle="->", color=c, lw=2))
        else:
            ax.plot([0.4, pt[0]], [7, pt[1]], color=c, lw=1.4)
            ax.annotate("", xy=(rx, 0.7), xytext=pt, arrowprops=dict(arrowstyle="->", color=c, lw=1.4))
            ax.plot(*pt, "o", color=c, ms=6)
            ax.text(pt[0] + (0.15 if pt[0] > rx else -0.15), pt[1] + 0.25, f"{t:g} µs", color=INK, fontsize=10,
                    fontweight="bold", ha="left" if pt[0] > rx else "right", bbox=dict(fc="white", ec="none", pad=1), zorder=10)
        ax.plot([], [], color=c, lw=2.5, label=f"{n}:  τ = {t:g} µs,  P = {pp:g} mW")
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=10, frameon=False,
              title="6 paths reach the phone", title_fontsize=9)
    fig.tight_layout()
    fig.savefig("output/diagram_street.png", dpi=170)
    plt.close(fig)


def build_all(tau_urban, p_urban):
    multipath(), tree(), tradeoff(), flow(), street(tau_urban, p_urban)


if __name__ == "__main__":
    import delay_spread as ds
    build_all(ds.CASES["urban"]["tau"], ds.CASES["urban"]["p"])
