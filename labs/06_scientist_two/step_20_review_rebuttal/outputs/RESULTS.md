# 10.20 results (generated)

| split | gbm_domain | linear_domain | advantage | selection_rows_sharing_train_mix |
|---|---|---|---|---|
| row-level (10.19) | 3.534 | 6.027 | 0.414 | 0.723 |
| by mix design (follow-up) | 3.844 | 5.970 | 0.356 | 0.000 |

**Criticism accepted:** the row-level split lets 72% of selection rows share a mix design with training.

**New evidence (2 predeclared fits, plan hash `c6de2731148d1bab`):** on a split by mix design (0% shared recipes),
gbm/domain = 3.84 MPa and linear/domain = 5.97 MPa.

* The **comparative** claim **holds**: boosting is 35.6% better than its
  linear ablation on unseen mixes (rule: >= 10%).
* The **absolute** number was optimistic: boosting's MAE is +9% relative to the row-level estimate
  (3.53 -> 3.84 MPa). (The two splits partition the same 824 research-pool
  rows but with different partition sizes, so treat this as an estimate of optimism, not an exact correction.)

**Revised claim:** *On the UCI concrete data, gradient boosting with water/binder and log-age features predicts the
strength of **previously unseen mix designs** with selection MAE ~3.8 MPa, 36% better than the
same features in a ridge model. Row-level estimates (~3.5 MPa) apply only to new ages of known mixes.*

**Still unresolved:** seed robustness, other datasets, and any causal reading. Agent review is not peer acceptance.

## Try one change - a non-response

A reply that only says *'boosting is better, as shown in 10.19'* restates the claim; the leakage uncertainty would be exactly as large as before. Only the new grouped-split fits reduce it.
