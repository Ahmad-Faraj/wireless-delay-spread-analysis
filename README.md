# Project 3: Wireless Fading & Delay Spread Analysis System

Mobile Communication Systems, Level 4 CS (based on Lecture 6, *Fading in Wireless Channel*)
Group 11 (team project): أحمد السيد عبده علي فرج، أحمد عبدالله السيد عبدالله، أحمد عصام شحاتة منصور، باسم عصام عمر جمال عزوم، خالد محمد احمد حسن غنيم، عمر علي عبدالراضي جادالله، محمد عادل عبده حجاج، مصطفى محمد البشير مصطفى احمد

The program reads a multipath power delay profile (the delay τᵢ and power Pᵢ of each path) and computes the
delay-spread parameters from Lecture 6. For a given signal bandwidth it then decides whether the channel is
flat or frequency-selective, whether ISI occurs, and how long the guard interval should be.

## Requirements

- Python 3.9 or newer
- `numpy`, `matplotlib`

```bash
pip install numpy matplotlib
```

## How to run

```bash
# 1) Interactive mode: you type the number of paths, the delays (µs), the powers (mW) and the signal bandwidth (kHz)
python delay_spread.py

# 2) A built-in case
python delay_spread.py --case lecture1   # Lecture 6, Application 1 (urban, 3 paths)
python delay_spread.py --case lecture2   # Lecture 6, Application 2 (5G dense urban, 3 paths)
python delay_spread.py --case urban      # case study: urban street canyon (6 paths)
python delay_spread.py --case indoor     # case study: indoor hallway (5 paths)

# 3) Every built-in case, saving the figures only
python delay_spread.py --all
```

Options: `--out <folder>` sets where results go (default `output/`). `--no-show` saves the figures without
opening plot windows.

### Example interactive session

```
Number of multipath components: 3
Delay of each path tau_i in us (3 values): 0.4 1.5 3.2
Power of each path P_i in mW (3 values): 5 3 2
Signal bandwidth Bs in kHz (e.g. 200 or 15): 15
```

## What it computes (Lecture 6)

| Quantity | Formula |
|---|---|
| Excess delay | τ_excess = τ_latest − τ_earliest |
| Mean excess delay | τ̄ = Σ Pᵢτᵢ / Σ Pᵢ |
| RMS delay spread | σ_τ = √( mean(τ²) − τ̄² ) = √( Σ Pᵢ(τᵢ − τ̄)² / Σ Pᵢ ) |
| Coherence bandwidth | B_c ≈ 1/(5σ_τ) (approximate), B_c ≈ 1/(50σ_τ) (conservative) |
| Flat vs frequency-selective | flat if B_s < B_c, frequency-selective if B_s > B_c |
| ISI | none if τ_rms ≪ T_s (taken as T_s ≥ 10σ_τ), severe if τ_rms ≥ T_s |
| Guard interval | T_g ≥ τ_excess, so the last echo dies out before the next symbol |

The symbol time is approximated as T_s ≈ 1/B_s.

## Output

For each run the program prints the step-by-step table (Pᵢ(τᵢ − τ̄)² column, as in the lecture) and saves to
`output/`:

- `<case>_results.txt`: the numerical results and their interpretation
- `<case>_pdp.png`: the power delay profile, with τ̄, τ̄ ± σ_τ and the excess delay marked
- `<case>_dispersion.png`: one symbol and its echoes as a timeline (blue = inside the symbol, red = spill into the next symbol = ISI)
- `<case>_bc.png`: coherence bandwidth vs. RMS delay spread, with this channel's two B_c values and the signal bandwidths marked

## Validation against the lecture

| Lecture 6 example | Lecture value | Program |
|---|---|---|
| Application 1, mean excess delay | 1.56 µs | 1.562 µs |
| Application 2, mean excess delay | 1.29 µs | 1.290 µs |
| Application 2, Σ Pᵢ(τᵢ − τ̄)² | 11.389 | 11.3890 |
| Application 2, RMS delay spread | 1.07 µs | 1.067 µs |

## Files

- `delay_spread.py`: the program
- `README.md`: this file
- `Project3_Group11_Report.pdf`: the report
- `output/`: generated figures and results
- `diagrams.py`: draws the concept diagrams used in the report
- `build_report.py`: builds the PDF report from the outputs (needs `reportlab arabic-reshaper python-bidi`, not needed to run the program)
