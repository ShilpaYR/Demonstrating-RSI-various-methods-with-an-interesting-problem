# REVIEW.md - AGENT-GENERATED REVIEW (not a human or conference review)

Reviewer: the same AI coding assistant/author context that produced the work, applying the
`audit-rsi-claim` checklist (claim -> evidence -> scope -> missing comparison). Reviewer and author share context,
so this review is weaker than an independent one.

**Claims under review.** (a) 10.18: domain features cut linear-model MAE by 34.7%.
(b) 10.19: gradient boosting on domain features reaches 3.53 MPa, 41.4% better than
its linear ablation.

1. **Factual check - no error found.** Both MAE values were recomputed from the saved prediction files
   (`verify_trial`), and the ablation in 10.19 reproduces 10.18's `linear/domain` MAE exactly.
2. **Unsupported inference - mix-design leakage.** The dataset has only 427 distinct mix designs for 1030 rows
   (the same recipe is crushed at several ages). In the row-level split, **72.3%** of selection rows
   (149/206) share their exact mix design with a training row. A model can partly *memorise
   the recipe* and only interpolate in age. So the numbers support "predicting a known mix at a new age", not
   "predicting a new mix" - which is what a low-cement mix designer needs.
3. **Useful next experiment.** Re-split the same research pool **by mix design** (no recipe in two partitions) and
   refit the selected model and its ablation. If boosting's advantage over the linear ablation stays >= 10%, the
   comparative claim survives for unseen mixes; absolute MAE will tell us how optimistic the row split was.
4. **Not addressed here (left open):** seed robustness, other datasets, causal interpretation.
