"""Lab 10.20 - Answer a criticism with evidence (ScientistTwo, part 3 of 4).

ScientistTwo answers methodological critiques "through targeted supplementary
experiments". Here an agent-generated review (clearly labelled - it is not a
human or conference review) audits the 10.18/10.19 claims. One criticism is
turned into a predeclared two-fit follow-up, and RESPONSE.md revises the claim
according to the new evidence.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from rsi_concrete import Budget, Ledger, fit_and_score, freeze, get_split, verify_trial  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import bar_compare  # noqa: E402

S18 = HERE.parent / "step_18_hypothesis" / "outputs"
S19 = HERE.parent / "step_19_screen_ablate" / "outputs"
OUT = HERE / "outputs"
HOLD_THRESHOLD = 0.10
PREDICTION = (
    "Q: What criticism can be resolved with an experiment rather than a wording change?\n"
    "Prediction (before running): the leakage criticism - the same mix design appears in training and selection "
    "at different ages - can be tested by re-splitting by mix design. I expect both models to get worse on unseen "
    "mixes and the boosting advantage to shrink but survive."
)


def main():
    banner("Lab 10.20 - Agent review, predeclared follow-up, evidence-based response")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    r18 = json.load(open(S18 / "RESULT.json"))
    r19 = json.load(open(S19 / "RESULT.json"))

    # ---- Step 1: review (uses only checks, no fits) --------------------------------------
    main_split = get_split("main")
    train_mixes = set(main_split.train.mix_id)
    sel = main_split.selection
    shared = sel.mix_id.isin(train_mixes)
    n_mixes = main_split.train.mix_id.nunique() + sel.mix_id.nunique()
    review = f"""# REVIEW.md - AGENT-GENERATED REVIEW (not a human or conference review)

Reviewer: the same AI coding assistant/author context that produced the work, applying the
`audit-rsi-claim` checklist (claim -> evidence -> scope -> missing comparison). Reviewer and author share context,
so this review is weaker than an independent one.

**Claims under review.** (a) 10.18: domain features cut linear-model MAE by {r18['relative_reduction']:.1%}.
(b) 10.19: gradient boosting on domain features reaches {r19['confirm']:.2f} MPa, {r19['contribution']:.1%} better than
its linear ablation.

1. **Factual check - no error found.** Both MAE values were recomputed from the saved prediction files
   (`verify_trial`), and the ablation in 10.19 reproduces 10.18's `linear/domain` MAE exactly.
2. **Unsupported inference - mix-design leakage.** The dataset has only 427 distinct mix designs for 1030 rows
   (the same recipe is crushed at several ages). In the row-level split, **{shared.mean():.1%}** of selection rows
   ({int(shared.sum())}/{len(sel)}) share their exact mix design with a training row. A model can partly *memorise
   the recipe* and only interpolate in age. So the numbers support "predicting a known mix at a new age", not
   "predicting a new mix" - which is what a low-cement mix designer needs.
3. **Useful next experiment.** Re-split the same research pool **by mix design** (no recipe in two partitions) and
   refit the selected model and its ablation. If boosting's advantage over the linear ablation stays >= 10%, the
   comparative claim survives for unseen mixes; absolute MAE will tell us how optimistic the row split was.
4. **Not addressed here (left open):** seed robustness, other datasets, causal interpretation.
"""
    (OUT / "REVIEW.md").write_text(review)
    print(f"[review] {shared.mean():.1%} of selection rows share a mix design with training rows "
          f"({int(shared.sum())}/{len(sel)})")

    # ---- Step 2: predeclared follow-up (2 fits) ------------------------------------------
    grouped = get_split("main_grouped")
    leak = grouped.selection.mix_id.isin(set(grouped.train.mix_id)).mean()
    follow = {"criticism": "mix-design leakage in the row-level split",
              "split": grouped.describe(), "grouped_selection_rows_sharing_a_training_mix": float(leak),
              "fits": [r19["selected_recipe"], {"model": "linear", "features": "domain", "seed": 17}],
              "decision_rule": f"comparative claim holds for unseen mixes if 1 - MAE(gbm)/MAE(linear) >= {HOLD_THRESHOLD:.0%}",
              "frozen_at": now()}
    fh = freeze(OUT / "FOLLOWUP-PLAN.json", follow)
    print(f"[plan] follow-up frozen hash={fh}; grouped split leakage = {leak:.1%}")
    ledger = Ledger(OUT / "LEDGER.csv")
    budget = Budget(2, "10.20")
    g_sel = fit_and_score(r19["selected_recipe"], grouped, OUT, "grouped_gbm_domain", budget)
    g_abl = fit_and_score({"model": "linear", "features": "domain", "seed": 17}, grouped, OUT, "grouped_linear_domain", budget)
    for r in (g_sel, g_abl):
        ledger.add("follow-up", "fit", r["recipe_id"], r["fit_seconds"], 1)
        assert verify_trial(OUT, r)
    adv = 1 - g_sel["selection_mae"] / g_abl["selection_mae"]
    holds = adv >= HOLD_THRESHOLD
    print(f"[follow-up] grouped split: gbm/domain MAE={g_sel['selection_mae']:.3f}  linear/domain MAE="
          f"{g_abl['selection_mae']:.3f}  advantage={adv:.1%}  holds={holds}")

    rows = [
        {"split": "row-level (10.19)", "gbm_domain": r19["confirm"], "linear_domain": r19["ablation"],
         "advantage": r19["contribution"], "selection_rows_sharing_train_mix": float(shared.mean())},
        {"split": "by mix design (follow-up)", "gbm_domain": g_sel["selection_mae"], "linear_domain": g_abl["selection_mae"],
         "advantage": adv, "selection_rows_sharing_train_mix": float(leak)},
    ]
    bar_compare(["gbm row", "linear row", "gbm grouped", "linear grouped"],
                [r19["confirm"], r19["ablation"], g_sel["selection_mae"], g_abl["selection_mae"]],
                OUT / "leakage_followup.png", "10.20 row-level vs mix-design split (selection MAE)",
                colors=["#22c55e", "#94a3b8", "#16a34a", "#64748b"])
    optimism = g_sel["selection_mae"] / r19["confirm"] - 1
    response = f"""# RESPONSE.md

**Criticism accepted:** the row-level split lets {shared.mean():.0%} of selection rows share a mix design with training.

**New evidence (2 predeclared fits, plan hash `{fh}`):** on a split by mix design (0% shared recipes),
gbm/domain = {g_sel['selection_mae']:.2f} MPa and linear/domain = {g_abl['selection_mae']:.2f} MPa.

* The **comparative** claim {'**holds**' if holds else '**does not hold**'}: boosting is {adv:.1%} better than its
  linear ablation on unseen mixes (rule: >= {HOLD_THRESHOLD:.0%}).
* The **absolute** number was optimistic: boosting's MAE is {optimism:+.0%} relative to the row-level estimate
  ({r19['confirm']:.2f} -> {g_sel['selection_mae']:.2f} MPa). (The two splits partition the same 824 research-pool
  rows but with different partition sizes, so treat this as an estimate of optimism, not an exact correction.)

**Revised claim:** *On the UCI concrete data, gradient boosting with water/binder and log-age features predicts the
strength of **previously unseen mix designs** with selection MAE ~{g_sel['selection_mae']:.1f} MPa, {adv:.0%} better than the
same features in a ridge model. Row-level estimates (~{r19['confirm']:.1f} MPa) apply only to new ages of known mixes.*

**Still unresolved:** seed robustness, other datasets, and any causal reading. Agent review is not peer acceptance.
"""
    (OUT / "RESPONSE.md").write_text(response)
    write_json(OUT / "RESULT.json", {"shared_fraction_row_split": float(shared.mean()), "grouped": rows[1],
                                     "row": rows[0], "holds": holds, "optimism": optimism})
    (OUT / "RESULTS.md").write_text("# 10.20 results (generated)\n\n" + md_table(rows, list(rows[0].keys())) +
                                    "\n\n" + response.split("\n", 2)[2] +
                                    "\n## Try one change - a non-response\n\nA reply that only says *'boosting is "
                                    "better, as shown in 10.19'* restates the claim; the leakage uncertainty would be "
                                    "exactly as large as before. Only the new grouped-split fits reduce it.\n")
    print("\n" + md_table(rows, list(rows[0].keys())))


if __name__ == "__main__":
    main()
