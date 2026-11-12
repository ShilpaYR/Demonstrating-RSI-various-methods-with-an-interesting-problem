# 10.19 results (generated)

| stage | idea | recipe | n_train | selection_mae | fit_seconds |
|---|---|---|---|---|---|
| screen (30%) | I1 boosted trees | gbm/domain@30% | 185 | 4.554 | 0.230 |
| screen (30%) | I2 pairwise interactions | poly_linear/domain@30% | 185 | 5.645 | 7.98e-03 |
| confirm (100%) | I1 boosted trees | gbm/domain | 618 | 3.534 | 0.403 |
| ablation (100%) | component removed | linear/domain | 618 | 6.027 | 4.91e-03 |

* Advanced: **I1 boosted trees**. Under full conditions it lowers MAE by **41.4%** versus its ablation.
* Only the selected idea was confirmed, so this is **not** a full-data ranking of both screened ideas.
* The screen never touched the final partition.

## Ledger

| Phase | Kind | Units | Fits | Seconds |
|---|---|---:|---:|---:|
| screen | fit | 2 | 2 | 0.2384 |
| confirm | fit | 2 | 2 | 0.4075 |
| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |
