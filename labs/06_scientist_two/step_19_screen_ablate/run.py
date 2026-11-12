"""Lab 10.19 - Screen ideas and test their contributions (ScientistTwo, part 2 of 4).

ScientistTwo uses *subset-first experimentation*: ideas are screened cheaply,
and only the promising one gets a full experiment plus an ablation.
Budget: four fits maximum - two screening runs and two confirmation runs.
Screening uses 30% of the training partition (development only); final data untouched.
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
SCREEN_FRACTION = 0.30
IDEAS = {
    "I1 boosted trees": {"model": "gbm", "features": "domain", "seed": 17},
    "I2 pairwise interactions": {"model": "poly_linear", "features": "domain", "seed": 17},
}
ABLATION = {"model": "linear", "features": "domain", "seed": 17}  # remove the proposed component
PREDICTION = (
    "Q: Could the idea that wins a small-data screen lose on the full training period?\n"
    "Prediction (before running): Yes - flexible models (boosting) are data-hungry and can look worse on 30% of "
    "the data than they would at full size, while a polynomial ridge is more stable on small data. I still expect "
    "boosting to win the screen here because the signal is strongly non-linear."
)


def main():
    banner("Lab 10.19 - Screen two ideas on 30% of training data, then confirm + ablate")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    split = get_split("main")
    ledger = Ledger(OUT / "LEDGER.csv")
    budget = Budget(4, "10.19")
    plan = {
        "screen": {"subset": f"random {SCREEN_FRACTION:.0%} of the training partition (seed 17), development only",
                   "metric": "selection MAE", "cost_limit": "2 fits", "advance_rule": "lower screening MAE advances"},
        "confirm": {"conditions": "full training partition, same selection partition and seed",
                    "runs": "selected idea + its ablation (component removed, domain features kept)"},
        "ideas": IDEAS, "ablation": ABLATION, "frozen_at": now(),
    }
    ph = freeze(OUT / "SCREEN-PLAN.json", plan)
    print(f"[plan] frozen SCREEN-PLAN.json hash={ph}")

    screen = {}
    for name, rec in IDEAS.items():
        r = fit_and_score({**rec, "train_fraction": SCREEN_FRACTION}, split, OUT, "screen_" + name.split()[0], budget)
        ledger.add("screen", "fit", r["recipe_id"], r["fit_seconds"], 1)
        screen[name] = r
        print(f"[screen] {name:<26} {r['recipe_id']:<22} n_train={r['n_train']:<4} MAE={r['selection_mae']:.3f}")
    selected = min(screen, key=lambda k: screen[k]["selection_mae"])
    print(f"[advance] {selected}")

    conf = fit_and_score(IDEAS[selected], split, OUT, "confirm_selected", budget)
    abl = fit_and_score(ABLATION, split, OUT, "confirm_ablation", budget)
    for r in (conf, abl):
        ledger.add("confirm", "fit", r["recipe_id"], r["fit_seconds"], 1)
        assert verify_trial(OUT, r)
    gain = 1 - conf["selection_mae"] / abl["selection_mae"]
    print(f"[confirm] selected {conf['recipe_id']:<16} MAE={conf['selection_mae']:.3f}  (n_train={conf['n_train']})")
    print(f"[ablate ] without it {abl['recipe_id']:<14} MAE={abl['selection_mae']:.3f}  -> contribution {gain:.1%}")

    rows = [{"stage": "screen (30%)", "idea": k, "recipe": v["recipe_id"], "n_train": v["n_train"],
             "selection_mae": v["selection_mae"], "fit_seconds": v["fit_seconds"]} for k, v in screen.items()]
    rows += [{"stage": "confirm (100%)", "idea": selected, "recipe": conf["recipe_id"], "n_train": conf["n_train"],
              "selection_mae": conf["selection_mae"], "fit_seconds": conf["fit_seconds"]},
             {"stage": "ablation (100%)", "idea": "component removed", "recipe": abl["recipe_id"], "n_train": abl["n_train"],
              "selection_mae": abl["selection_mae"], "fit_seconds": abl["fit_seconds"]}]
    bar_compare([f"{r['stage']}\n{r['recipe']}" for r in rows], [r["selection_mae"] for r in rows],
                OUT / "screen_ablate.png", "10.19 screening (30%) then confirmation + ablation (100%)",
                colors=["#cbd5e1", "#cbd5e1", "#22c55e", "#94a3b8"])
    write_json(OUT / "RESULT.json", {"screen": {k: v["selection_mae"] for k, v in screen.items()}, "selected": selected,
                                     "confirm": conf["selection_mae"], "ablation": abl["selection_mae"],
                                     "contribution": gain, "selected_recipe": IDEAS[selected]})
    (OUT / "RESULTS.md").write_text(
        "# 10.19 results (generated)\n\n" + md_table(rows, list(rows[0].keys())) +
        f"\n\n* Advanced: **{selected}**. Under full conditions it lowers MAE by **{gain:.1%}** versus its ablation.\n"
        "* Only the selected idea was confirmed, so this is **not** a full-data ranking of both screened ideas.\n"
        "* The screen never touched the final partition.\n\n## Ledger\n\n" + ledger.totals_markdown() + "\n")
    print("\n" + md_table(rows, list(rows[0].keys())))


if __name__ == "__main__":
    main()
