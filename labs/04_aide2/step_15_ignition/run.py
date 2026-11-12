"""Lab 10.15 - Test the ignition claim separately (AIDE², part 3 of 3).

Question: the child researcher R1 beat R0 at *task search* in 10.14. Is R1 also a
better *improver of researchers*? That is a different outcome and needs a
different comparison - we must not recycle the 10.14 MAE as proof.

Role swap (declared in IGNITION-PLAN.md before running):
  * both frozen researchers act as improvers of the SAME starting researcher T0;
  * each produces exactly one edit via a declared projection of its operator preference;
  * the edited targets are scored on (a) three constructed decision fixtures (no fits) and
    (b) an optional, separately declared budget of real fits on three held-out tasks.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from rsi_concrete import Ledger, freeze, get_split  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.researcher import procedure_hash, replay_program, run_researcher  # noqa: E402

OUTER = HERE.parent / "step_14_outer_research" / "outputs"
OUT = HERE / "outputs"
T0 = ["D:median", "D:linear", "D:poly_linear", "D:forest"]
HELDOUT = [("conventional", 2026), ("flyash", 2026), ("main_grouped", 2026)]
PREDICTION = (
    "Q: Can the researcher that wins on task search lose at designing a better search procedure?\n"
    "Prediction (before running): Yes, in principle. Here I expect R1's edit (which inserts I:domain) to help on "
    "fixtures where domain features matter and to hurt where they do not, so the fixture result may be a tie. "
    "The held-out fits may favour R1, but three tasks cannot establish ignition."
)

# Constructed decision fixtures: complete known-outcome tables (recipe -> MAE) for imaginary tasks.
# They are hand-made to exercise one decision each; they are NOT measurements.
FIXTURES = {
    "F1 domain features help a non-linear model": {
        "median/raw": 15, "linear/raw": 9, "poly_linear/raw": 7, "tree/raw": 6, "forest/raw": 5,
        "forest/domain": 3.5, "tree/domain": 4.5, "linear/domain": 6, "poly_linear/domain": 5},
    "F2 domain features hurt (noisy engineered columns)": {
        "median/raw": 15, "linear/raw": 9, "poly_linear/raw": 7, "tree/raw": 6, "forest/raw": 4,
        "forest/domain": 4.6, "tree/domain": 6.5, "linear/domain": 9.5, "poly_linear/domain": 7.5},
    "F3 everything simple is enough (linear world)": {
        "median/raw": 12, "linear/raw": 3, "poly_linear/raw": 3.2, "tree/raw": 5, "forest/raw": 4,
        "forest/domain": 4, "tree/domain": 5, "linear/domain": 2.9, "poly_linear/domain": 3.1},
}


def preference(program):
    """The improver's operator preference = its non-median tokens in order."""
    return [t for t in program if t != "D:median"]


def project_edit(improver, target, budget=4):
    """Declared projection: keep the target's first token, then the improver's preferred tokens
    (deduplicated), then the target's remaining tokens; truncate to the budget."""
    out = [target[0]]
    for t in preference(improver) + target[1:]:
        if t not in out:
            out.append(t)
    return out[:budget]


def fixture_score(program):
    rows = {}
    for name, table in FIXTURES.items():
        rep = replay_program(program, table)
        best_possible = min(table.values())
        rows[name] = {"retained": rep["best"], "complete": rep["complete"],
                      "pass": rep["complete"] and rep["best"] is not None and rep["best"] <= best_possible * 1.05}
    return rows


def main():
    banner("Lab 10.15 - Ignition: are better researchers better improvers?")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    plan = json.load(open(OUTER / "COMPARISON-PLAN.json"))
    R0, R1 = plan["parent_R0"]["program"], plan["child_R1"]["program"]

    # ---- Step 1: define the new outcome BEFORE running ---------------------------------
    edits = {"T0 edited by R0": project_edit(R0, T0), "T0 edited by R1": project_edit(R1, T0)}
    ign = {
        "question": "Does the researcher that won task search (R1) also produce the better researcher when it acts "
                    "as the improver?",
        "improvers": {"R0": R0, "R1": R1}, "starting_researcher_T0": T0,
        "allowed_edits": "reorder/replace tokens via the declared projection; program length (= fit budget) stays 4; "
                         "evaluator, data and operators cannot be changed",
        "edited_targets": edits,
        "outcome_a": "pass/fail on 3 constructed fixtures (retained MAE within 5% of the fixture's best recipe), no fits",
        "outcome_b": "retained selection MAE of each edited target on 3 held-out tasks; separately declared budget "
                     "= 2 targets x 3 tasks x 4 fits = 24 fits",
        "decision_rule": "call R1 the better improver only if it wins on BOTH outcomes; otherwise inconclusive",
        "not_reused": "the 10.14 task-search MAE is NOT used as evidence here",
        "frozen_at": now(),
    }
    h = freeze(OUT / "IGNITION-PLAN.json", ign)
    print(f"[plan] frozen hash {h}")
    for k, v in edits.items():
        print(f"[edit] {k:<16}: {v}  (hash {procedure_hash(v)})")

    # ---- Step 2a: fixtures (no fits) -------------------------------------------------
    fx_rows = []
    for k, prog in edits.items():
        sc = fixture_score(prog)
        for f, r in sc.items():
            fx_rows.append({"target": k, "fixture": f, "retained_mae": r["retained"], "pass": r["pass"]})
    fx = pd.DataFrame(fx_rows)
    fx.to_csv(OUT / "FIXTURES.csv", index=False)
    fx_pass = fx.groupby("target")["pass"].sum().to_dict()
    print("[fixtures] passes:", fx_pass)

    # ---- Step 2b: separately budgeted real fits on held-out tasks ---------------------------
    ledger = Ledger(OUT / "LEDGER.csv")
    held = []
    for k, prog in edits.items():
        for task, seed in HELDOUT:
            res = run_researcher(prog, get_split(task, seed), OUT / "runs" / k.replace(" ", "_") / task,
                                 k.split()[-1] + "_" + task, ledger, "ignition:heldout")
            held.append({"target": k, "task": task, "retained": res["retained"], "mae": res["retained_mae"]})
    hd = pd.DataFrame(held)
    hd.to_csv(OUT / "HELDOUT.csv", index=False)
    piv = hd.pivot(index="task", columns="target", values="mae")
    diff = (piv["T0 edited by R0"] - piv["T0 edited by R1"])  # >0 means R1's edit is better
    print("[held-out]\n" + piv.round(3).to_string())

    r1_fix = fx_pass["T0 edited by R1"] > fx_pass["T0 edited by R0"]
    r1_held = bool((diff > 0).all())
    if r1_fix and r1_held:
        verdict = "R1 produced the better target on both outcomes (still only one edit, three tasks)."
    elif not r1_fix and not r1_held and (diff < 0).all() and fx_pass["T0 edited by R0"] > fx_pass["T0 edited by R1"]:
        verdict = "R0 - the LOSER of task search - produced the better target on both outcomes."
    else:
        verdict = ("INCONCLUSIVE: the two outcomes disagree or are mixed, so this exercise does not show that the "
                   "better task researcher is the better improver.")
    summary = {"fixture_passes": fx_pass, "heldout_mae": piv.round(4).to_dict(),
               "heldout_diff_R0_minus_R1": diff.round(4).to_dict(), "mean_diff": float(diff.mean()),
               "verdict": verdict, "fits": int(sum(r["fits"] for r in ledger.rows))}
    write_json(OUT / "SUMMARY.json", summary)

    # ---- Try one change: an over-complicated improver ------------------------------------
    overcomplicated = ["D:median", "I:gbm", "I:forest", "I:gbm"]  # strong optimiser habits, but duplicates
    oc = fixture_score(overcomplicated)
    oc_rows = [{"fixture": f, "retained_mae": r["retained"], "pass": r["pass"]} for f, r in oc.items()]
    (OUT / "RESULTS.md").write_text(
        "# 10.15 results (generated)\n\n## Edited targets\n\n" +
        "\n".join(f"* **{k}:** `{v}`" for k, v in edits.items()) +
        "\n\n## Outcome (a) - constructed fixtures (no fits)\n\n" + md_table(fx_rows, ["target", "fixture", "retained_mae", "pass"]) +
        "\n\n## Outcome (b) - held-out tasks (24 declared fits)\n\n" +
        md_table([{"task": t, **{c: float(piv.loc[t, c]) for c in piv.columns}, "R0_minus_R1": float(diff[t])}
                  for t in piv.index], ["task"] + list(piv.columns) + ["R0_minus_R1"]) +
        f"\n\n**Verdict:** {verdict}\n\n## Try one change - an over-complicated improver\n\n"
        f"Program `{overcomplicated}` (gradient boosting twice -> a duplicate wastes a fit):\n\n" +
        md_table(oc_rows, ["fixture", "retained_mae", "pass"]) +
        "\n\nA strong task optimiser can still write procedures that waste budget; task skill and improvement skill "
        "can diverge.\n")
    print(f"[verdict] {verdict}")


if __name__ == "__main__":
    main()
