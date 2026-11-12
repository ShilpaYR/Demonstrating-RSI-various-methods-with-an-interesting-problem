"""Lab 10.14 - Improve the inner researcher under a total budget (AIDE², part 2 of 3).

Starting state: researcher R0 and its 4-fit trace from 10.13; unchanged evaluator.
The OUTER researcher reads that trace and proposes one change to the inner
*procedure* (not to a task candidate). Parent R0 and child R1 then each run with
three fits from the same baseline. All nested attempts (including the 10.13 trace
that motivated the edit) stay in the ledger.
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import pandas as pd  # noqa: E402

from rsi_concrete import Ledger, freeze, get_split  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import bar_compare  # noqa: E402
from rsi_concrete.researcher import procedure_hash, run_researcher  # noqa: E402

INNER = HERE.parent / "step_13_inner_research" / "outputs"
OUT = HERE / "outputs"
FITS = 3
PREDICTION = (
    "Q: What cost is missing if only the winning inner search is counted?\n"
    "Prediction (before running): the cost of *discovering* the edit - the 4-fit R0 trace from 10.13 and the "
    "outer proposal step - plus the losing parent run. I expect R1 to retain a better candidate than R0 at 3 fits "
    "on this task, but that is weak evidence because the edit was designed from this same task's trace."
)


def outer_propose(program, trace):
    """The fixed OUTER researcher (executable rule, declared in OUTER-RULE.md).

    1. Find DRAFT operators whose candidate was superseded and never used as an IMPROVE parent.
    2. Remove the earliest such draft, except the median baseline (kept as a sanity anchor).
    3. Truncate/pad to the outer budget so parent and child spend the same number of fits.
    """
    parents_used = {t["parent"] for t in trace}
    retained_step = max((t for t in trace if t["decision"].startswith("retain")), key=lambda t: t["step"])["step"]
    removable = [t for t in trace if t["operator"].startswith("D:") and t["operator"] != "D:median"
                 and f"R0_s{t['step']}" not in parents_used and t["step"] != retained_step]
    child = list(program)
    reason = "no superseded draft found; child = parent"
    if removable:
        drop = removable[0]
        child.remove(drop["operator"])
        reason = (f"{drop['operator']} (step {drop['step']}, MAE {drop['selection_mae']:.3f}) was superseded and never "
                  f"used as a parent, so it is removed; the IMPROVE operator now runs one fit earlier.")
    return child[:FITS], reason


def main():
    banner("Lab 10.14 - Outer research: compare researcher R0 and child R1 (3 fits each)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    r0_program = json.load(open(INNER / "R0.json"))["program"]
    trace = pd.read_csv(INNER / "TRACE.csv").to_dict(orient="records")
    ledger = Ledger(OUT / "LEDGER.csv")

    # ---- Step 1: propose the outer change, freeze both procedures -------------------------
    t0 = time.perf_counter()
    r1_program, reason = outer_propose(r0_program, trace)
    ledger.add("outer", "outer_proposal", "outer rule reads 10.13 trace", time.perf_counter() - t0, 0,
               "rule-based outer researcher; LLM cost none")
    parent3 = r0_program[:FITS]
    comparison = {
        "parent_R0": {"program": parent3, "hash": procedure_hash(parent3)},
        "child_R1": {"program": r1_program, "hash": procedure_hash(r1_program)},
        "outer_reason": reason,
        "fits_each": FITS, "task": "main", "same_start": "empty workspace, same split/evaluator/seed",
        "frozen_at": now(),
    }
    ch = freeze(OUT / "COMPARISON-PLAN.json", comparison)
    (OUT / "OUTER-RULE.md").write_text(
        "# Outer rule (fixed)\n\n" + outer_propose.__doc__ + f"\n\n**Applied to the 10.13 trace:** {reason}\n\n"
        f"* Parent R0 (3 fits): `{parent3}`\n* Child R1 (3 fits): `{r1_program}`\n")
    print(f"[outer] {reason}")
    print(f"[freeze] parent {parent3}  vs  child {r1_program}  (plan hash {ch})")

    # ---- Step 2: run both researchers from the same start -----------------------------------
    split = get_split("main")
    results = {}
    for name, prog in [("R0", parent3), ("R1", r1_program)]:
        res = run_researcher(prog, split, OUT / name, name, ledger, f"inner:{name}")
        pd.DataFrame(res["trace"]).to_csv(OUT / f"TRACE_{name}.csv", index=False)
        results[name] = res
        print(f"[{name}] {prog} -> retained {res['retained']} MAE={res['retained_mae']:.3f} "
              f"(fits={res['fits']}, duplicates={res['duplicates']})")

    # ---- Try one change: child with TWICE the budget (separate illustration) ------------------
    doubled = r1_program + ["I:gbm", "I:forest", "D:gbm"]
    dres = run_researcher(doubled, split, OUT / "R1x2", "R1x2", ledger, "illustration:R1x2")
    print(f"[illustration] R1 with 6 fits {doubled} -> {dres['retained']} MAE={dres['retained_mae']:.3f} "
          "(NOT a fair comparison: budget doubled)")

    # ---- Whole nested ledger (10.13 discovery trace + this lab) ------------------------------
    full = pd.concat([pd.read_csv(INNER / "LEDGER.csv").assign(lab="10.13 (trace that motivated the edit)"),
                      pd.read_csv(OUT / "LEDGER.csv").assign(lab="10.14")])
    full.to_csv(OUT / "FULL-LEDGER.csv", index=False)
    summ = full.groupby(["lab", "phase", "kind"]).agg(units=("item", "count"), fits=("fits", "sum"),
                                                       seconds=("seconds", "sum")).reset_index()
    rows = [{"researcher": k, "program": " ".join(v["program"]), "fits": v["fits"],
             "retained": v["retained"], "retained_selection_mae": v["retained_mae"],
             "rejected_or_wasted": sum(1 for t in v["trace"] if not t["decision"].startswith("retain"))}
            for k, v in results.items()]
    rows.append({"researcher": "R1x2 (illustration)", "program": " ".join(doubled), "fits": dres["fits"],
                 "retained": dres["retained"], "retained_selection_mae": dres["retained_mae"],
                 "rejected_or_wasted": sum(1 for t in dres["trace"] if not t["decision"].startswith("retain"))})
    bar_compare([r["researcher"] for r in rows], [r["retained_selection_mae"] for r in rows],
                OUT / "researcher_comparison.png", "10.14 retained selection MAE by researcher",
                colors=["#94a3b8", "#22c55e", "#fbbf24"])
    write_json(OUT / "RESULT.json", {"rows": rows, "plan_hash": ch})
    total_fits = int(full.fits.sum())
    (OUT / "RESULTS.md").write_text(
        "# 10.14 results (generated)\n\n" + md_table(rows, list(rows[0].keys())) +
        f"\n\n**Outer change:** {reason}\n\n## Whole nested ledger\n\n" +
        md_table(summ.to_dict(orient="records"), ["lab", "phase", "kind", "units", "fits", "seconds"]) +
        f"\n\nTotal fits behind this one comparison: **{total_fits}** (not just the {FITS} of the winning search).\n")
    print("\n" + md_table(rows, list(rows[0].keys())))
    print(f"\nTotal nested fits incl. the 10.13 trace and illustration: {total_fits}")


if __name__ == "__main__":
    main()
