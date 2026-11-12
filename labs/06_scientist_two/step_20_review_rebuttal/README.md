# 10.20 · Answer a criticism with evidence (ScientistTwo 3/4)

**What you build:** a review, a follow-up experiment, and an evidence-based response.
**Starting state:** the hypothesis report and ablation results.
**Budget:** one follow-up comparison, at most two fits.

```bash
python labs/06_scientist_two/step_20_review_rebuttal/run.py
```

## Code walkthrough

1. **`REVIEW.md`, labelled AGENT-GENERATED.** It applies the course's `audit-rsi-claim` checklist and separates three things:
   * **Factual check:** no error found; both MAEs were recomputed from the prediction files.
   * **Unsupported inference:** *mix-design leakage*. The dataset has only 427 recipes for 1030 rows, because the same mix is crushed at several ages. The code counts how many selection rows share their exact recipe (`mix_id`) with a training row: **72.3% (149/206)**. The row-split numbers therefore support "a known mix at a new age", not "a new mix", and a new mix is what a designer of low-cement concrete needs.
   * **Useful next experiment:** re-split by mix design.
2. **`FOLLOWUP-PLAN.json` (frozen first)** defines the criticism, the grouped split (0% shared recipes, verified in code), the two recipes, and the decision rule: *the comparative claim holds if boosting stays ≥ 10% better than its linear ablation.*
3. **Two fits** on the grouped split.
4. **`RESPONSE.md`** accepts the criticism, reports the new evidence, and revises the claim.

## Results (measured)

| Split | gbm/domain | linear/domain | Boosting advantage | Selection rows sharing a training recipe |
|---|---:|---:|---:|---:|
| row-level (10.19) | 3.534 | 6.027 | 41.4% | **72.3%** |
| **by mix design** (follow-up) | **3.844** | 5.970 | **35.6%** | 0.0% |

![leakage](outputs/leakage_followup.png)

**Revised claim:** *gradient boosting with water/binder and log-age features predicts the strength of **previously unseen mix designs** with a selection MAE of about 3.8 MPa, 36% better than ridge regression on the same features. The row-level estimate (~3.5 MPa) applies only to new ages of known mixes.* The comparative claim **holds**. The absolute error was about 9% optimistic.

**Try one change (a non-response):** replying "boosting is better, as shown in 10.19" restates the claim and leaves the leakage uncertainty exactly where it was. Only the new grouped fits reduce it.

## Check your result

- [x] The response cites actual new evidence (2 fits, verified from their predictions files).
- [x] No automated score is presented as human peer acceptance. The review is labelled as agent-generated and as sharing the author's context.

## Check your understanding (answers)

1. **Which criticism can an experiment resolve?** Leakage. Changing the split tests it directly, whereas a wording change cannot.
2. **Did the criticism stand?** Partly. The absolute number was optimistic, and the comparative claim survived.
3. **What remains unresolved?** Seed robustness, other datasets, and any causal reading.
4. **Why label the reviewer?** An agent reviewing its own work shares its blind spots. That is weaker than an independent human review, and neither is conference acceptance.

**Research connection:** [ScientistTwo](https://arxiv.org/abs/2609.19644), whose stage of "addressing methodological critiques through targeted supplementary experiments" this adapts. **Activity type:** mechanism exercise.
