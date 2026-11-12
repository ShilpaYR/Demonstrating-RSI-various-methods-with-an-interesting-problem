# 10.18 · Turn a limitation into a scientific hypothesis (ScientistTwo 1/4)

**What you build:** a baseline, a testable hypothesis, and a prespecified experiment.
**Starting state:** the baseline (ridge regression on the 8 raw inputs) and its selection error slices. No final outcomes.
**Budget:** two fits: the baseline and one intervention.

```bash
python labs/06_scientist_two/step_18_hypothesis/run.py
```

## Code walkthrough

1. **Fit 1: baseline and limitation analysis.** `fit_and_score(linear/raw)` returns error slices by curing age, fly-ash content and strength level.
2. **Write and freeze `HYPOTHESIS.md` before fit 2.** It contains the observed limitation (the slice numbers are filled in from fit 1), the mechanism (**Abrams' law**: strength depends on the water/binder *ratio*; strength grows roughly with *log(age)*; a linear model on raw kg/m³ columns can represent neither), a single intervention (four row-wise engineered features), the metric, a ≥ 10% threshold, an alternative explanation, the rejection condition (< 10%, **or** no gain on the ≤ 7-day slice), and the scope (prediction, not causation).
3. **Fit 2: intervention** `linear/domain`. Same model, split and seed.
4. **Apply the predeclared rule** and write `CONCLUSION.md`, which includes the conditional rewrite of the claim asked for by "try one change".

## Results (measured)

| Slice | n | Baseline MAE | + Abrams/maturity features | Change |
|---|---:|---:|---:|---:|
| **All (selection)** | 206 | 9.231 | **6.027** | **−34.7%** |
| age ≤ 7 days | 58 | 10.806 | 4.610 | −6.20 |
| age 8–28 days | 89 | 8.190 | 6.940 | −1.25 |
| age > 28 days | 59 | 9.252 | 6.044 | −3.21 |
| contains fly ash | 80 | 8.919 | 5.899 | −3.02 |
| high strength > 50 MPa | 49 | 12.590 | 9.805 | −2.79 |

**Verdict:** SUPPORTED as a conditional predictive observation. The largest gain is where the hypothesis said it would be: early ages, where the log(age) curve bends most.

**Try one change (conditional claim):** *"For ridge regression on the UCI concrete data (row-level split, seed 2026), adding water/binder and log-age features lowered selection MAE from 9.23 to 6.03 MPa."* It does **not** say that changing a real mix's water content causes a given strength change.

## Check your result

- [x] The hypothesis precedes the results (frozen with a hash between fit 1 and fit 2).
- [x] One declared factor changes (the feature set).
- [x] A failed hypothesis would have been a valid outcome. The rule could have rejected it.

## Check your understanding (answers)

1. **What makes it falsifiable?** A numeric threshold *and* a slice-specific prediction, written down before the test.
2. **What would make you reject the explanation?** Less than a 10% gain, or no gain on early-age mixes.
3. **What is the alternative explanation?** Any extra non-linear columns might help, not these physical ones. 10.19's ablation and 10.20's review address the competing explanations.
4. **Is this causal?** No. It is a predictive association on one dataset.

**Research connection:** [ScientistTwo](https://arxiv.org/abs/2609.19644), Nam et al., 17 Sep 2026. **Activity type:** mechanism exercise.
