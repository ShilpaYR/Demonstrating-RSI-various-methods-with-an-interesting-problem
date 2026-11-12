# 10.13 results (generated)

## Search trace of R0

| step | operator | parent | candidate | status | selection_mae | decision | best_so_far | fit_seconds |
|---|---|---|---|---|---|---|---|---|
| 1 | D:median | root | median/raw | ok | 14.816 | retain (new best) | 14.816 | 0.015 |
| 2 | D:linear | root | linear/raw | ok | 9.231 | retain (new best) | 9.231 | 6.70e-03 |
| 3 | D:tree | root | tree/raw | ok | 6.087 | retain (new best) | 6.087 | 6.56e-03 |
| 4 | I:domain | R0_s3 | tree/domain | ok | 5.227 | retain (new best) | 5.227 | 7.40e-03 |

Retained: **tree/domain** (selection MAE 5.227 MPa) - 4 fits, 0 duplicates.

## Try one change - replay order ['D:median', 'D:linear', 'I:domain', 'D:tree']

| step | operator | candidate | result |
|---|---|---|---|
| 1 | D:median | median/raw | recorded MAE 14.816 |
| 2 | D:linear | linear/raw | recorded MAE 9.231 |
| 3 | I:domain | linear/domain | UNKNOWN (never executed) |

Verdict: INCOMPLETE: the reordered program needs an outcome nobody executed, so the history cannot say whether the new order is better.

## Ledger

| Phase | Kind | Units | Fits | Seconds |
|---|---|---:|---:|---:|
| inner:R0 | fit | 4 | 4 | 0.0356 |
| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |
