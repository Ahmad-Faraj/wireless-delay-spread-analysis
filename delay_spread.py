"""
Project 3 - Wireless Fading & Delay Spread Analysis System
Mobile Communication Systems (Level 4 CS) - based on Lecture 6 "Fading in Wireless Channel"
Group 11 (team project)

Given a multipath power delay profile (tau_i, P_i) the program computes
  - excess delay            tau_excess = tau_latest - tau_earliest
  - mean excess delay       tau_bar    = sum(P_i * tau_i) / sum(P_i)
  - RMS delay spread        sigma_tau  = sqrt( mean(tau^2) - tau_bar^2 )
                                       = sqrt( sum(P_i (tau_i - tau_bar)^2) / sum(P_i) )   (Lecture 6 form)
  - coherence bandwidth     Bc ~ 1/(5 sigma)  (approximate)   and   Bc ~ 1/(50 sigma)  (conservative)
and, for a given signal bandwidth Bs (symbol time Ts ~ 1/Bs), decides
  - flat fading (Bs < Bc, Ts >> 10 sigma)  vs  frequency-selective fading (Bs > Bc)
  - whether ISI occurs (tau_rms << Ts: no ISI,  tau_rms >= Ts: severe ISI)
  - a recommended guard interval (must outlast the latest echo -> Tg >= tau_excess)

Usage
  python delay_spread.py                    # interactive input
  python delay_spread.py --case urban       # built-in case (lecture1, lecture2, urban, indoor)
  python delay_spread.py --all              # run every built-in case
  add --no-show to only save the figures
"""
import argparse
import os
import sys

import numpy as np
import matplotlib.pyplot as plt

US = 1e-6  # delays are entered in microseconds, as in the Lecture 6 tables

# Plot theme: black & white with one blue accent; red/green keep their meaning (bad/good)
INK, ACCENT, GREY, RED, GREEN = "#111111", "#2563eb", "#9ca3af", "#dc2626", "#16a34a"
plt.rcParams.update({
    "font.size": 11, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.labelsize": 11,
    "axes.edgecolor": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e5e7eb",
    "grid.linewidth": 0.8, "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white"})

# Built-in cases. Delays in microseconds, powers in mW, signals as (label, bandwidth in Hz).
CASES = {
    "lecture1": dict(
        title="Lecture 6 - Application 1: Urban multipath (3 paths)",
        tau=[0.5, 2.0, 4.5], p=[4, 3, 1],
        signals=[("Narrowband carrier, Bs = 200 kHz", 200e3), ("OFDM subcarrier, Bs = 15 kHz", 15e3)]),
    "lecture2": dict(
        title="Lecture 6 - Application 2: 5G dense-urban (3 paths)",
        tau=[0.4, 1.5, 3.2], p=[5, 3, 2],
        signals=[("Narrowband carrier, Bs = 200 kHz", 200e3), ("OFDM subcarrier, Bs = 15 kHz", 15e3)]),
    "urban": dict(
        title="Case study - Urban street canyon (6 paths)",
        tau=[0.0, 0.6, 1.4, 2.3, 3.8, 5.5], p=[1.00, 0.60, 0.35, 0.20, 0.08, 0.03],
        signals=[("Narrowband carrier, Bs = 200 kHz", 200e3), ("OFDM subcarrier, Bs = 15 kHz", 15e3)]),
    "indoor": dict(
        title="Case study - Indoor hallway (5 paths)",
        tau=[0.0, 0.015, 0.032, 0.055, 0.090], p=[1.00, 0.50, 0.30, 0.12, 0.05],
        signals=[("Wi-Fi channel, Bs = 20 MHz", 20e6), ("OFDM subcarrier, Bs = 312.5 kHz", 312.5e3)]),
}


def fmt_time(seconds):
    """Pick a readable unit (ns / us / ms) for a time value."""
    if seconds < 1e-6:
        return f"{seconds * 1e9:.2f} ns"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.3f} us"
    return f"{seconds * 1e3:.3f} ms"


def fmt_freq(hz):
    if hz == float("inf"):
        return "infinite (single path, no delay spread)"
    if hz >= 1e6:
        return f"{hz / 1e6:.3f} MHz"
    if hz >= 1e3:
        return f"{hz / 1e3:.2f} kHz"
    return f"{hz:.1f} Hz"


def analyze(tau_us, p_mw):
    """All delay-spread parameters of Lecture 6. Input in us / mW, output in seconds / Hz."""
    tau = np.asarray(tau_us, dtype=float) * US
    p = np.asarray(p_mw, dtype=float)
    if len(tau) != len(p) or len(tau) < 1:
        raise ValueError("need the same number (>= 1) of delays and powers")
    if np.any(p <= 0):
        raise ValueError("powers must be positive")
    order = np.argsort(tau)
    tau, p = tau[order], p[order]

    excess = tau[-1] - tau[0]                              # tau_latest - tau_earliest
    mean = np.sum(p * tau) / np.sum(p)                     # tau_bar
    mean_sq = np.sum(p * tau ** 2) / np.sum(p)             # mean of tau^2
    rms = np.sqrt(max(mean_sq - mean ** 2, 0.0))           # project-sheet form
    rms_lecture = np.sqrt(np.sum(p * (tau - mean) ** 2) / np.sum(p))  # Lecture 6 form (identical)
    bc5 = 1 / (5 * rms) if rms > 0 else np.inf
    bc50 = 1 / (50 * rms) if rms > 0 else np.inf
    return dict(tau=tau, p=p, excess=excess, mean=mean, mean_sq=mean_sq, rms=rms,
                rms_lecture=rms_lecture, bc5=bc5, bc50=bc50,
                weighted_sq=p * (tau - mean) ** 2)


def classify(r, bs):
    """Fading type, ISI and guard interval for a signal of bandwidth bs (Hz). Ts ~ 1/Bs."""
    ts = 1 / bs
    rms = r["rms"]
    # Bs vs Bc (Lecture 6, Classification I). The two Bc estimates can disagree.
    if bs < r["bc50"]:
        fading = "FLAT fading (Bs < Bc for both estimates)"
    elif bs > r["bc5"]:
        fading = "FREQUENCY-SELECTIVE fading (Bs > Bc for both estimates)"
    else:
        fading = ("BORDERLINE: flat by the approximate Bc, frequency-selective by the conservative Bc"
                  " -> design as frequency-selective")
    # Ts vs sigma (Lecture 6, Classification II and ISI diagnostic matrix). '>>' taken as a factor of 10.
    if ts >= 10 * rms:
        isi = "NO significant ISI (tau_rms << Ts)"
    elif ts > rms:
        isi = "MODERATE ISI (tau_rms is a sizeable fraction of Ts)"
    else:
        isi = "SEVERE ISI (tau_rms >= Ts)"
    guard = r["excess"]  # the gap must last until the latest echo of the previous symbol has arrived
    return dict(bs=bs, ts=ts, ratio=ts / rms if rms > 0 else np.inf, fading=fading, isi=isi,
                guard=guard, overhead=guard / (ts + guard))


def report(name, title, r, signals):
    """Print the full analysis in the same step-by-step style as the lecture."""
    u, un = (1e-9, "ns") if r["tau"].max() < US else (US, "us")   # table unit
    lines = [f"\n{'=' * 78}", f"  {title}", f"{'=' * 78}",
             f"  {'Path':>4} | {'tau_i (' + un + ')':>10} | {'P_i (mW)':>9} | {'P_i(tau_i - tau_bar)^2':>24}",
             f"  {'-' * 4}-+-{'-' * 10}-+-{'-' * 9}-+-{'-' * 24}"]
    for i, (t, p, w) in enumerate(zip(r["tau"], r["p"], r["weighted_sq"]), 1):
        lines.append(f"  {i:>4} | {t / u:>10.3f} | {p:>9.3f} | {w / u ** 2:>19.4f} {un}^2")
    lines.append(f"  {'Sum':>4} | {'':>10} | {r['p'].sum():>9.3f} | {r['weighted_sq'].sum() / u ** 2:>19.4f} {un}^2")
    lines += ["",
              f"  Excess delay      tau_latest - tau_earliest     = {fmt_time(r['excess'])}",
              f"  Mean excess delay tau_bar = sum(P tau)/sum(P)    = {fmt_time(r['mean'])}",
              f"  Second moment     mean(tau^2)                   = {r['mean_sq'] / u ** 2:.4f} {un}^2",
              f"  RMS delay spread  sqrt(mean(tau^2) - tau_bar^2) = {fmt_time(r['rms'])}"
              f"   (lecture form: {fmt_time(r['rms_lecture'])})",
              f"  Coherence BW      Bc ~ 1/(5 sigma)  approximate  = {fmt_freq(r['bc5'])}",
              f"                    Bc ~ 1/(50 sigma) conservative = {fmt_freq(r['bc50'])}"]
    for label, bs in signals:
        c = classify(r, bs)
        lines += ["", f"  Signal: {label}  ->  Ts ~ 1/Bs = {fmt_time(c['ts'])}  (Ts / tau_rms = {c['ratio']:.1f})",
                  f"    Fading : {c['fading']}",
                  f"    ISI    : {c['isi']}",
                  f"    Guard  : Tg >= {fmt_time(c['guard'])}  (overhead {100 * c['overhead']:.1f} % of each symbol)"]
    text = "\n".join(lines)
    print(text)
    return text


def plot_pdp(r, title, path):
    """Power delay profile: one bar per path, mean delay and +/- RMS spread marked."""
    tau_us, p = r["tau"] / US, r["p"]
    m, s = r["mean"] / US, r["rms"] / US
    fig, ax = plt.subplots(figsize=(9, 4.6))
    span = max(tau_us.max() - tau_us.min(), 1e-3)
    ax.axvspan(m - s, m + s, color=GREY, alpha=0.18, lw=0)
    ax.bar(tau_us, p, width=span * 0.03, color=ACCENT, zorder=3)
    for t, pi in zip(tau_us, p):
        ax.text(t, pi + p.max() * 0.03, f"{pi:g}", ha="center", fontsize=10, color=INK)
    ax.axvline(m, color=INK, ls="--", lw=1.6, zorder=4)
    top = p.max() * 1.5
    ax.text(m, p.max() * 1.08, f"  mean τ̄ = {m:.3f} µs", fontsize=10.5, color=INK, va="center", fontweight="bold")
    ax.text(m + s, p.max() * 0.92, f"  grey band = τ̄ ± στ  (στ = {s:.3f} µs)", fontsize=10, color="#555555", va="center")
    y = p.max() * 1.3
    ax.annotate("", xy=(tau_us.max(), y), xytext=(tau_us.min(), y),
                arrowprops=dict(arrowstyle="<|-|>", color=INK, lw=1.2))
    ax.text((tau_us.min() + tau_us.max()) / 2, y + p.max() * 0.03, f"excess delay = {r['excess'] / US:.3f} µs",
            ha="center", fontsize=10, color=INK)
    ax.set_xlim(tau_us.min() - span * 0.08, tau_us.max() + span * 0.08)
    ax.set_ylim(0, top)
    ax.set_xlabel("excess delay τ (µs)")
    ax.set_ylabel("path power (mW)")
    ax.set_title(f"Power delay profile · {title}", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    return fig


def plot_dispersion(r, title, signals, path):
    """Timeline of ONE symbol and its echoes (one bar per path). The part of each echo that
    passes the end of the symbol (the next symbol's slot) is red = inter-symbol interference."""
    delays = r["tau"] - r["tau"].min()
    rel = r["p"] / r["p"].max()
    fig, axes = plt.subplots(1, len(signals), figsize=(5.2 * len(signals), 0.55 * len(delays) + 1.9), squeeze=False)
    for ax, (label, bs) in zip(axes[0], signals):
        ts = 1 / bs
        k = 1e6  # plot in microseconds
        for i, (d, a) in enumerate(zip(delays, rel)):
            y = len(delays) - 1 - i
            inside = max(ts - d, 0)                     # part of the echo still inside its own symbol slot
            if inside > 0:
                ax.barh(y, inside * k, left=d * k, height=0.6, color=ACCENT, alpha=0.3 + 0.7 * a, lw=0)
            if d > 0:                                   # part that runs into the next symbol = ISI
                ax.barh(y, min(d, ts) * k, left=max(d, ts) * k,
                        height=0.6, color=RED, alpha=0.3 + 0.7 * a, lw=0)
        ax.axvline(ts * k, color=INK, lw=1.6)
        ax.text(ts * k, len(delays) - 0.35, " next symbol starts", fontsize=9, va="bottom", color=INK)
        ax.set_yticks(range(len(delays)))
        ax.set_yticklabels([f"path {len(delays) - j}" for j in range(len(delays))], fontsize=9)
        ax.set_xlim(0, (ts + delays.max()) * k * 1.08)
        ax.set_ylim(-0.6, len(delays) + 0.2)
        ax.set_xlabel("time (µs)")
        c = classify(r, bs)
        verdict = c["isi"].split(" (")[0].replace("NO significant", "no")
        ax.set_title(f"{label.split(', ')[1]}  (Ts = {fmt_time(ts).replace('us', 'µs')})\n→ {verdict}", loc="left", fontsize=10.5,
                     color=GREEN if verdict.startswith("no") else RED)
        pct = 100 * delays.max() / ts
        note = (f"spill = {pct:.0f}% of Ts → a short guard / cyclic prefix absorbs it" if pct < 20
                else f"spill = {pct:.0f}% of Ts → echoes corrupt the next symbol")
        ax.text(0.98, 0.02, note, transform=ax.transAxes, ha="right", va="bottom", fontsize=9,
                color=GREEN if pct < 20 else RED, bbox=dict(fc="white", ec="none", pad=2))
        ax.grid(axis="y", visible=False)
    fig.suptitle(f"One symbol and its echoes · {title}   (blue = symbol, red = spill into next symbol = ISI)",
                 fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    return fig


def plot_bc_curve(r, title, signals, path):
    """Coherence bandwidth vs RMS delay spread (Lecture 6 sensitivity table), this channel marked."""
    s = np.logspace(-2.5, 1, 300) * US
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.loglog(s / US, 1 / (5 * s), color=INK, lw=2, label="Bc ≈ 1/(5στ)  approximate")
    ax.loglog(s / US, 1 / (50 * s), color=INK, lw=2, ls="--", label="Bc ≈ 1/(50στ)  conservative")
    for label, bs in signals:
        ax.axhline(bs, color=GREY, lw=1.3, ls=":")
        ax.text(s[0] / US, bs * 1.15, f"signal Bs = {fmt_freq(bs)}", fontsize=9.5, color="#555555")
    rms = r["rms"]
    for bc in (r["bc5"], r["bc50"]):
        ax.plot(rms / US, bc, "o", color=ACCENT, ms=9, zorder=5)
        ax.text(rms / US * 0.8, bc * 1.4, f"Bc = {fmt_freq(bc)}", fontsize=10, color=ACCENT, fontweight="bold",
                ha="right", bbox=dict(fc="white", ec="none", pad=1))
    ax.axvline(rms / US, color=ACCENT, lw=1, alpha=0.5)
    ax.legend(loc="lower left", fontsize=10, frameon=False)
    ax.text(rms / US * 1.08, 1 / (5 * s[0]) * 0.5, f"this channel: στ = {rms / US:.3f} µs", color=ACCENT, fontsize=10)
    ax.set_xlabel("RMS delay spread στ (µs)")
    ax.set_ylabel("coherence bandwidth (Hz)")
    ax.set_title(f"Coherence bandwidth vs delay spread · {title}", loc="left", fontsize=11)
    ax.grid(True, which="major")
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    return fig


def run(name, case, outdir, show):
    r = analyze(case["tau"], case["p"])
    os.makedirs(outdir, exist_ok=True)
    text = report(name, case["title"], r, case["signals"])
    with open(os.path.join(outdir, f"{name}_results.txt"), "w") as f:
        f.write(text.lstrip("\n") + "\n")
    plot_pdp(r, case["title"], os.path.join(outdir, f"{name}_pdp.png"))
    plot_dispersion(r, case["title"], case["signals"], os.path.join(outdir, f"{name}_dispersion.png"))
    plot_bc_curve(r, case["title"], case["signals"], os.path.join(outdir, f"{name}_bc.png"))
    print(f"\n  Figures and results saved in: {outdir}/")
    if show:
        plt.show()
    plt.close("all")
    return r


def read_numbers(prompt, n):
    while True:
        try:
            vals = [float(x) for x in input(prompt).replace(",", " ").split()]
            if len(vals) == n:
                return vals
            print(f"  please enter exactly {n} values")
        except ValueError:
            print("  numbers only, separated by spaces")


def interactive():
    print("Wireless Fading & Delay Spread Analysis System (Lecture 6)")
    while True:
        try:
            n = int(input("Number of multipath components: "))
            if n >= 1:
                break
        except ValueError:
            pass
        print("  enter a positive integer")
    tau = read_numbers(f"Delay of each path tau_i in us ({n} values): ", n)
    p = read_numbers(f"Power of each path P_i in mW ({n} values): ", n)
    bs = read_numbers("Signal bandwidth Bs in kHz (e.g. 200 or 15): ", 1)[0] * 1e3
    return dict(title=f"User input ({n} paths)", tau=tau, p=p, signals=[(f"Signal, Bs = {fmt_freq(bs)}", bs)])


def main():
    ap = argparse.ArgumentParser(description="Wireless fading & delay spread analysis (Lecture 6)")
    ap.add_argument("--case", choices=CASES, help="run a built-in case")
    ap.add_argument("--all", action="store_true", help="run every built-in case")
    ap.add_argument("--out", default="output", help="folder for figures and results (default: output)")
    ap.add_argument("--no-show", action="store_true", help="save figures without opening windows")
    a = ap.parse_args()
    if a.all:
        for k in CASES:
            run(k, CASES[k], a.out, False)
    elif a.case:
        run(a.case, CASES[a.case], a.out, not a.no_show)
    else:
        try:
            run("user", interactive(), a.out, not a.no_show)
        except (KeyboardInterrupt, EOFError):
            sys.exit("\nCancelled.")


if __name__ == "__main__":
    main()
