"""Lab 10.13 - Inspect an inner ML researcher (AIDE², part 1 of 3).

Starting state: the main concrete task, fixed evaluation, four-fit inner budget.
The researcher's procedure is written down (INNER-RESEARCHER.md) BEFORE it runs,
then executed; every operator, parent, candidate, outcome and cost is traced.
"Try one change": replay the same known outcomes under a different operator
order and mark where unobserved outcomes block a conclusion.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import pandas as pd  # noqa: E402

from rsi_concrete import Ledger, freeze, get_split  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.researcher import procedure_hash, replay_program, run_researcher  # noqa: E402

OUT = HERE / "outputs"
R0 = ["D:median", "D:linear", "D:tree", "I:domain"]
ALT_ORDER = ["D:median", "D:linear", "I:domain", "D:tree"]
PREDICTION = (
    "Q: Could changing the order of the same operators alter the best result under a small budget?\n"
    "Prediction (before running): Yes. IMPROVE operators act on whatever is best *at that moment*, so moving "
    "I:domain earlier changes which parent it improves, and therefore which candidate gets fitted."
)

PROCEDURE_MD = f"""# INNER-RESEARCHER.md - procedure R0 (frozen before execution)

**Task:** predict concrete compressive strength (MPa) on the `main` task; score = selection MAE.
**Data and evaluator:** fixed (contract in `rsi_concrete/contract.py`); the final partition is sealed.

| Step | Operator | Meaning |
|---|---|---|
| 1 | `D:median` | DRAFT a trivial baseline (training median) |
| 2 | `D:linear` | DRAFT ridge regression on the 8 raw inputs |
| 3 | `D:tree`   | DRAFT a decision tree on the raw inputs |
| 4 | `I:domain` | IMPROVE the current best: add water/binder ratio, log(age), cement-replacement share, superplasticizer/binder |

* **Parent selection:** IMPROVE always edits the candidate with the lowest selection MAE so far.
* **Retention:** keep the lowest selection-MAE candidate; rejected candidates stay in the trace.
* **Debug:** if a fit fails, it is recorded as failed and the next IMPROVE uses the last good parent.
* **Budget:** four fits (one per operator). No result cache: duplicates are executed and wasted.
* **Procedure hash:** `{procedure_hash(R0)}`
"""


def main():
    banner("Lab 10.13 - Inner researcher R0 (four fits) on the main concrete task")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    h = freeze(OUT / "INNER-RESEARCHER.md", PROCEDURE_MD)
    freeze(OUT / "R0.json", {"program": R0})
    print(f"[procedure] INNER-RESEARCHER.md frozen (file hash {h}); program = {R0}")

    split = get_split("main")
    ledger = Ledger(OUT / "LEDGER.csv")
    res = run_researcher(R0, split, OUT, "R0", ledger, "inner:R0")
    trace = pd.DataFrame(res["trace"])
    trace.to_csv(OUT / "TRACE.csv", index=False)
    for t in res["trace"]:
        print(f"[step {t['step']}] {t['operator']:<10} parent={t['parent']:<6} -> {t['candidate']:<15} "
              f"MAE={t['selection_mae']:.3f}  {t['decision']}")
    print(f"[retained] {res['retained']} (selection MAE {res['retained_mae']:.3f}) after {res['fits']} fits")
    write_json(OUT / "RESULT.json", {k: v for k, v in res.items() if k != "trace"})

    # ---- Try one change: replay a different order over KNOWN outcomes only -----------------
    known = {t["candidate"]: t["selection_mae"] for t in res["trace"] if t["status"] == "ok"}
    rep = replay_program(ALT_ORDER, known)
    pd.DataFrame(rep["trace"]).to_csv(OUT / "REPLAY_ALT_ORDER.csv", index=False)
    print(f"[replay {ALT_ORDER}]")
    for t in rep["trace"]:
        print(f"    step {t['step']} {t['operator']:<10} -> {t['candidate']:<15} {t['result']}")
    verdict = ("complete: the reordered program only needed recorded outcomes"
               if rep["complete"] else "INCOMPLETE: the reordered program needs an outcome nobody executed, so "
               "the history cannot say whether the new order is better")

    cols = ["step", "operator", "parent", "candidate", "status", "selection_mae", "decision", "best_so_far",
            "fit_seconds"]
    (OUT / "RESULTS.md").write_text(
        "# 10.13 results (generated)\n\n## Search trace of R0\n\n" + md_table(res["trace"], cols) +
        f"\n\nRetained: **{res['retained']}** (selection MAE {res['retained_mae']:.3f} MPa) - "
        f"{res['fits']} fits, {res['duplicates']} duplicates.\n\n"
        f"## Try one change - replay order {ALT_ORDER}\n\n" + md_table(rep["trace"], ["step", "operator", "candidate", "result"]) +
        f"\n\nVerdict: {verdict}.\n\n## Ledger\n\n" + ledger.totals_markdown() + "\n")
    print(f"[verdict] {verdict}")


if __name__ == "__main__":
    main()
