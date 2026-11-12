# 10.18 results (generated)

| slice | n | baseline_mae | intervention_mae | change |
|---|---|---|---|---|
| ALL (selection) | 206 | 9.231 | 6.027 | -3.204 |
| age<=7d | 58 | 10.806 | 4.610 | -6.196 |
| age_8-28d | 89 | 8.190 | 6.940 | -1.250 |
| age>28d | 59 | 9.252 | 6.044 | -3.208 |
| contains_flyash | 80 | 8.919 | 5.899 | -3.019 |
| no_flyash | 126 | 9.429 | 6.109 | -3.320 |
| high_strength>50MPa | 49 | 12.590 | 9.805 | -2.785 |

* Hypothesis file hash: `dd9df0a999f74164` (frozen before fit 2).
* Relative selection-MAE reduction: **34.7%** (threshold 10%). Early-age slice improved: **True**.
* Verdict: **SUPPORTED (conditional predictive observation)**.
* Conditional statement (the "try one change" rewrite): *For ridge regression on the UCI concrete data (row-level split,
  seed 2026), adding water/binder ratio and log-age features lowered selection MAE from 9.23 to
  6.03 MPa.* It does not say that changing a real mix's water content causes a given
  strength change, nor that the gain holds for other models or for new mix designs.

## Ledger

| Phase | Kind | Units | Fits | Seconds |
|---|---|---:|---:|---:|
| experiment | fit | 2 | 2 | 0.0169 |
| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |
