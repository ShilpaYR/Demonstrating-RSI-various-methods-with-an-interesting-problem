# HYPOTHESIS.md (frozen 2026-11-12T05:49:44Z, after the baseline, before the intervention)

**Observed limitation.** The fixed linear recipe on raw inputs has selection MAE 9.23 MPa.
Its errors are uneven: early-age mixes (<= 7 days) MAE 10.81, 8-28 days 8.19,
> 28 days 9.25; worst slice `high_strength>50MPa` (12.59).

**Proposed mechanism.** Strength is governed by the *ratio* of water to binder (Abrams' law, strength falls roughly
exponentially in w/b) and grows roughly with the *logarithm* of curing age. Raw kg/m3 columns enter a linear model
additively, so it cannot express a ratio or a log - the error should concentrate where these shapes bend most
(early ages, very low or high w/b).

**Intervention (one declared factor).** Add four row-wise engineered features: water/binder ratio, log(age),
cement-replacement fraction (slag+ash)/binder, superplasticizer/binder. Same model (ridge, alpha=1), same split,
same seed, same evaluator.

**Metric and baseline.** Selection MAE (MPa) of `linear/domain` vs `linear/raw` on the `main` task.

**Expected result.** At least a 10% relative MAE reduction, with the largest gain on the <= 7 day slice.

**Alternative explanation.** Any extra non-linear columns might help a linear model, not specifically these
physical ones (tested later by ablating log(age) - see 10.19/10.20). Improvement could also be split-specific.

**Rejection condition.** Reject if the relative reduction is < 10%, OR if the <= 7 day slice does not improve.

**Scope.** Predictive association on this dataset only - *not* a causal claim about changing a real mix.
