"""Lab 10.18 - Turn a limitation into a scientific hypothesis (ScientistTwo, part 1 of 4).

Starting state: the baseline (linear model, raw inputs) and its selection error
slices. No final outcomes. Budget: two fits - baseline and one intervention.

ScientistTwo starts from a *limitation analysis* of an existing method, turns it
into a falsifiable hypothesis, and only then runs the experiment. We do the same
with a materials-science hypothesis: Abrams' law (1918) says strength falls with
the water-to-binder ratio, and strength grows roughly with log(age). A linear
model on raw kg/m3 inputs cannot represent either shape.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from rsi_concrete import Budget, Ledger, fit_and_score, freeze, get_split, verify_trial  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import bar_compare  # noqa: E402

OUT = HERE / "outputs"
THRESHOLD = 0.10  # declared: at least a 10% relative MAE reduction
BASELINE = {"model": "linear", "features": "raw", "seed": 17}
INTERVENTION = {"model": "linear", "features": "domain", "seed": 17}
PREDICTION = (
    "Q: What observation would make you reject the proposed explanation?\n"
    "Prediction (before running): I would reject it if adding the domain features reduced selection MAE by less "
    "than 10%, or if the early-age slice (<= 7 days) did not improve - because log(age) is the part of the "
    "hypothesis that targets early-age errors."
)


def main():
    banner("Lab 10.18 - Hypothesis: Abrams' law + maturity features help a fixed linear recipe")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    split = get_split("main")
    ledger = Ledger(OUT / "LEDGER.csv")
    budget = Budget(2, "10.18")

    # ---- Fit 1: baseline + limitation analysis -----------------------------------------
    base = fit_and_score(BASELINE, split, OUT, "baseline_linear_raw", budget)
    ledger.add("experiment", "fit", base["recipe_id"], base["fit_seconds"], 1)
    sl = base["slices"]
    print(f"[fit 1/2] baseline {base['recipe_id']}: selection MAE = {base['selection_mae']:.3f} MPa")
    for k, v in sl.items():
        print(f"           slice {k:<20} n={v['n']:<4} MAE={v['mae']:.3f}")
    worst = max(sl.items(), key=lambda kv: kv[1]["mae"])

    # ---- Write and freeze the hypothesis BEFORE the intervention ---------------------------
    hyp = f"""# HYPOTHESIS.md (frozen {now()}, after the baseline, before the intervention)

**Observed limitation.** The fixed linear recipe on raw inputs has selection MAE {base['selection_mae']:.2f} MPa.
Its errors are uneven: early-age mixes (<= 7 days) MAE {sl['age<=7d']['mae']:.2f}, 8-28 days {sl['age_8-28d']['mae']:.2f},
> 28 days {sl['age>28d']['mae']:.2f}; worst slice `{worst[0]}` ({worst[1]['mae']:.2f}).

**Proposed mechanism.** Strength is governed by the *ratio* of water to binder (Abrams' law, strength falls roughly
exponentially in w/b) and grows roughly with the *logarithm* of curing age. Raw kg/m3 columns enter a linear model
additively, so it cannot express a ratio or a log - the error should concentrate where these shapes bend most
(early ages, very low or high w/b).

**Intervention (one declared factor).** Add four row-wise engineered features: water/binder ratio, log(age),
cement-replacement fraction (slag+ash)/binder, superplasticizer/binder. Same model (ridge, alpha=1), same split,
same seed, same evaluator.

**Metric and baseline.** Selection MAE (MPa) of `linear/domain` vs `linear/raw` on the `main` task.

**Expected result.** At least a {THRESHOLD:.0%} relative MAE reduction, with the largest gain on the <= 7 day slice.

**Alternative explanation.** Any extra non-linear columns might help a linear model, not specifically these
physical ones (tested later by ablating log(age) - see 10.19/10.20). Improvement could also be split-specific.

**Rejection condition.** Reject if the relative reduction is < {THRESHOLD:.0%}, OR if the <= 7 day slice does not improve.

**Scope.** Predictive association on this dataset only - *not* a causal claim about changing a real mix.
"""
    hh = freeze(OUT / "HYPOTHESIS.md", hyp)
    print(f"[hypothesis] frozen HYPOTHESIS.md hash={hh}")

    # ---- Fit 2: the intervention -------------------------------------------------------
    inter = fit_and_score(INTERVENTION, split, OUT, "intervention_linear_domain", budget)
    ledger.add("experiment", "fit", inter["recipe_id"], inter["fit_seconds"], 1)
    assert verify_trial(OUT, base) and verify_trial(OUT, inter)
    rel = 1 - inter["selection_mae"] / base["selection_mae"]
    early_ok = inter["slices"]["age<=7d"]["mae"] < sl["age<=7d"]["mae"]
    supported = rel >= THRESHOLD and early_ok
    print(f"[fit 2/2] intervention {inter['recipe_id']}: selection MAE = {inter['selection_mae']:.3f} "
          f"(relative reduction {rel:.1%}; early-age slice improved: {early_ok})")
    rows = []
    for k in sl:
        rows.append({"slice": k, "n": sl[k]["n"], "baseline_mae": sl[k]["mae"], "intervention_mae": inter["slices"][k]["mae"],
                     "change": inter["slices"][k]["mae"] - sl[k]["mae"]})
    rows.insert(0, {"slice": "ALL (selection)", "n": base["n_selection"], "baseline_mae": base["selection_mae"],
                    "intervention_mae": inter["selection_mae"], "change": inter["selection_mae"] - base["selection_mae"]})
    bar_compare(["linear/raw", "linear/domain"], [base["selection_mae"], inter["selection_mae"]],
                OUT / "hypothesis_test.png", "10.18 Abrams/maturity features in a fixed linear recipe",
                colors=["#94a3b8", "#22c55e"])
    verdict = ("SUPPORTED (conditional predictive observation)" if supported else "REJECTED by the predeclared rule")
    conclusion = f"""# CONCLUSION.md (10.18)

* Hypothesis file hash: `{hh}` (frozen before fit 2).
* Relative selection-MAE reduction: **{rel:.1%}** (threshold {THRESHOLD:.0%}). Early-age slice improved: **{early_ok}**.
* Verdict: **{verdict}**.
* Conditional statement (the "try one change" rewrite): *For ridge regression on the UCI concrete data (row-level split,
  seed 2026), adding water/binder ratio and log-age features lowered selection MAE from {base['selection_mae']:.2f} to
  {inter['selection_mae']:.2f} MPa.* It does not say that changing a real mix's water content causes a given
  strength change, nor that the gain holds for other models or for new mix designs.
"""
    (OUT / "CONCLUSION.md").write_text(conclusion)
    write_json(OUT / "RESULT.json", {"baseline": base, "intervention": inter, "relative_reduction": rel,
                                     "early_age_improved": early_ok, "supported": supported})
    (OUT / "RESULTS.md").write_text("# 10.18 results (generated)\n\n" +
                                    md_table(rows, ["slice", "n", "baseline_mae", "intervention_mae", "change"]) +
                                    "\n\n" + conclusion.split("\n", 2)[2] + "\n## Ledger\n\n" + ledger.totals_markdown() + "\n")
    print("\n" + md_table(rows, ["slice", "n", "baseline_mae", "intervention_mae", "change"]))
    print(f"\nVerdict: {verdict}")


if __name__ == "__main__":
    main()
