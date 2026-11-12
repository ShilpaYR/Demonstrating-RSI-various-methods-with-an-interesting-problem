# 10.19 · Screen ideas and test their contributions (ScientistTwo 2/4)

**What you build:** a small screening table followed by a controlled ablation.
**Starting state:** two candidate ideas and a fixed development protocol.
**Budget:** four fits maximum: two screening runs and two confirmation runs.

```bash
python labs/06_scientist_two/step_19_screen_ablate/run.py
```

## Code walkthrough

1. **`SCREEN-PLAN.json` (frozen).** It states the subset (a random 30% of the training partition), the metric, the cost limit, the advance rule, and the confirmation conditions.
2. **Screen** I1 = *boosted trees* (`gbm/domain`) and I2 = *pairwise interactions* (`poly_linear/domain`). `fit_and_score` receives `train_fraction=0.3`, so the model and preprocessing are fitted only on that subset. The final partition is never touched.
3. **Advance** the lower screening MAE.
4. **Confirm and ablate** under full conditions. The selected idea and its ablation (the estimator replacement removed, domain features kept, i.e. `linear/domain`) run with the same split and seed.

## Results (measured)

| Stage | Idea | Recipe | n train | Selection MAE |
|---|---|---|---:|---:|
| screen (30%) | I1 boosted trees | gbm/domain | 185 | **4.554** → advanced |
| screen (30%) | I2 pairwise interactions | poly_linear/domain | 185 | 5.645 |
| confirm (100%) | I1 | gbm/domain | 618 | **3.534** |
| ablation (100%) | component removed | linear/domain | 618 | 6.027 |

![screen](outputs/screen_ablate.png)

* Under full conditions, the selected component lowers MAE by **41.4%** relative to its ablation.
* The ablation reproduces 10.18's `linear/domain` number exactly (6.027), which is a free determinism check.
* Only I1 was confirmed, so this is **not** a full-data ranking of I1 vs I2.

**Try one change:** if we picked on the *fastest* screen only, I2 would win (about 0.006 s vs 0.19 s per fit), and we would miss the idea that gains the most from more data (I1 improved from 4.55 to 3.53 when the data tripled).

## Check your result

- [x] The screen did not consume final evaluation data.
- [x] Confirmation and ablation used matched conditions.
- [x] All ideas and costs are retained (`LEDGER.csv`, `trials/`).

## Check your understanding (answers)

1. **Why screen?** It spends cheap fits to decide where to spend expensive ones.
2. **Could the screen winner lose at full scale?** Yes. Data-hungry models can rank differently at 30% vs 100% of the data.
3. **What does the ablation isolate?** The contribution of the estimator replacement, holding the features fixed.
4. **Why not claim I1 > I2 at full scale?** I2 never ran at full scale.

**Research connection:** [ScientistTwo](https://arxiv.org/abs/2609.19644), whose "subset-first experimentation" stage this adapts. **Activity type:** mechanism exercise.
