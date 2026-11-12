"""Extension - a multi-generation AIDE²-style outer loop with held-out transfer.

AIDE² runs an OUTER agent that rewrites an INNER research agent, keeps only
budget-bounded score wins, and then checks whether the improved inner agents
also do better on benchmarks the loop never optimised ("second-order
generalisation"). This script is a laptop adaptation of that structure:

  inner agent  = an operator program (see rsi_concrete/researcher.py), 4 fits per task
  outer agent  = a fixed, trace-informed proposer (code below), up to 3 edits per generation
  acceptance   = mean retained selection MAE over 3 DEVELOPMENT tasks improves by > 0.5%
  transfer     = every accepted researcher is re-run on 3 HELD-OUT tasks the loop never scored
  baselines    = R0 (lab 10.13) and R_human (a procedure hand-written by the author)

All development and held-out tasks come from the research pool, so the sealed
final partition of the main task is never used.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from rsi_concrete import Ledger, freeze, get_split  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import line_plot  # noqa: E402
from rsi_concrete.researcher import VOCAB, procedure_hash, run_researcher  # noqa: E402

OUT = HERE / "outputs"
DEV_TASKS = [("pool", 101), ("pool", 102), ("pool", 103)]
HELDOUT_TASKS = [("conventional", 2026), ("flyash", 2026), ("main_grouped", 2026)]
GENERATIONS = 8
CANDIDATES_PER_GEN = 3
ACCEPT_MARGIN = 0.005
R0 = ["D:median", "D:linear", "D:tree", "I:domain"]
R_HUMAN = ["D:linear", "D:forest", "I:domain", "D:gbm"]  # hand-written by the author before running
PREDICTION = (
    "Prediction (before running): the loop will find a researcher that drafts a boosted or forest model early "
    "and applies I:domain to it. I expect it to beat R0 on the held-out tasks by a clear margin, but to beat the "
    "hand-written R_human only slightly or not at all - the search space of 4-token programs is small."
)


def evaluate(program, tasks, ledger, phase, tag):
    rows = []
    for task, seed in tasks:
        split = get_split(task, seed)
        res = run_researcher(program, split, OUT / "runs" / tag / f"{task}_{seed}", tag, ledger, phase)
        rows.append({"task": f"{task}:{seed}", "retained": res["retained"], "mae": res["retained_mae"],
                     "duplicates": res["duplicates"], "trace": res["trace"]})
    return {"program": program, "hash": procedure_hash(program), "mean_mae": float(np.mean([r["mae"] for r in rows])),
            "per_task": rows}


def outer_proposals(program, evaluation, tried, cursor):
    """Fixed trace-informed outer proposer. Returns up to CANDIDATES_PER_GEN new programs."""
    n = len(program)
    gains = np.zeros(n)
    dups = np.zeros(n)
    for r in evaluation["per_task"]:
        prev = None
        for t in r["trace"]:
            i = t["step"] - 1
            bs = t["best_so_far"]
            gains[i] += 0 if prev is None else max(0.0, prev - bs)
            dups[i] += t["duplicate"]
            prev = bs
    unused = [tok for tok in VOCAB if tok not in program]
    out = []

    def add(p, why):
        if tuple(p) not in tried and len(out) < CANDIDATES_PER_GEN:
            tried.add(tuple(p))
            out.append((p, why))

    # 1. a token that produced duplicates is replaced by an unused token
    for i in np.argsort(-dups):
        if dups[i] > 0 and unused:
            p = list(program); p[i] = unused[cursor[0] % len(unused)]; cursor[0] += 1
            add(p, f"replace duplicate-prone {program[i]} (step {i+1}) with {p[i]}")
            break
    # 2. the step with the smallest average gain (excluding step 1) is replaced
    order = [i for i in np.argsort(gains) if i != 0]
    for i in order:
        if not unused:
            break
        p = list(program); p[i] = unused[cursor[0] % len(unused)]; cursor[0] += 1
        add(p, f"replace low-gain {program[i]} (step {i+1}, mean gain {gains[i]/3:.2f} MPa) with {p[i]}")
        if len(out) >= 2:
            break
    # 3. move the highest-gain IMPROVE operator one step earlier
    imp = [i for i in np.argsort(-gains) if program[i].startswith("I:") and i > 0]
    if imp:
        i = imp[0]
        p = list(program); p[i - 1], p[i] = p[i], p[i - 1]
        add(p, f"move high-gain {program[i]} one step earlier")
    # fallback: keep exploring unused tokens at the last position
    while len(out) < CANDIDATES_PER_GEN and unused:
        p = list(program); p[-1] = unused[cursor[0] % len(unused)]; cursor[0] += 1
        add(p, f"explore {p[-1]} at the last step")
        if cursor[0] > 200:
            break
    return out


def main():
    banner("Extension - AIDE²-style outer loop (8 generations) with held-out transfer")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()})\n\n{PREDICTION}\n")
    freeze(OUT / "DECLARED.json", {"dev_tasks": DEV_TASKS, "heldout_tasks": HELDOUT_TASKS, "generations": GENERATIONS,
                                   "candidates_per_generation": CANDIDATES_PER_GEN, "accept_margin": ACCEPT_MARGIN,
                                   "inner_budget_fits": 4, "R0": R0, "R_human": R_HUMAN})
    ledger = Ledger(OUT / "LEDGER.csv")

    current = evaluate(R0, DEV_TASKS, ledger, "dev", "gen0")
    lineage = [{"generation": 0, "program": " ".join(R0), "hash": current["hash"], "dev_mean_mae": current["mean_mae"],
                "change": "start (R0 from lab 10.13)"}]
    history = [{"generation": 0, "candidate": " ".join(R0), "dev_mean_mae": current["mean_mae"], "accepted": True,
                "why": "start"}]
    print(f"[gen 0] R0 {R0} dev mean MAE = {current['mean_mae']:.3f}")
    tried, cursor = {tuple(R0)}, [0]
    for g in range(1, GENERATIONS + 1):
        props = outer_proposals(current["program"], current, tried, cursor)
        ledger.add(f"outer_gen{g}", "outer_proposal", f"{len(props)} proposals", 0.0, 0)
        evals = []
        for k, (p, why) in enumerate(props):
            e = evaluate(p, DEV_TASKS, ledger, f"dev_gen{g}", f"gen{g}_c{k}")
            evals.append((e, why))
            history.append({"generation": g, "candidate": " ".join(p), "dev_mean_mae": e["mean_mae"],
                            "accepted": False, "why": why})
        best_e, best_why = min(evals, key=lambda x: x[0]["mean_mae"])
        if best_e["mean_mae"] < current["mean_mae"] * (1 - ACCEPT_MARGIN):
            current = best_e
            for h in history[::-1]:
                if h["candidate"] == " ".join(best_e["program"]):
                    h["accepted"] = True
                    break
            lineage.append({"generation": g, "program": " ".join(best_e["program"]), "hash": best_e["hash"],
                            "dev_mean_mae": best_e["mean_mae"], "change": best_why})
            print(f"[gen {g}] ACCEPT {best_e['program']} dev mean MAE = {best_e['mean_mae']:.3f}  ({best_why})")
        else:
            print(f"[gen {g}] reject all {len(evals)} proposals (best {best_e['mean_mae']:.3f} vs current "
                  f"{current['mean_mae']:.3f})")

    # ---- Held-out transfer: every accepted researcher + both baselines ------------------------
    contenders = [("R0", R0), ("R_human", R_HUMAN)] + [(f"gen{l['generation']}", l["program"].split())
                                                      for l in lineage[1:]]
    held = []
    for name, prog in contenders:
        e = evaluate(prog, HELDOUT_TASKS, ledger, "heldout", f"heldout_{name}")
        row = {"researcher": name, "program": " ".join(prog), "heldout_mean_mae": e["mean_mae"]}
        for r in e["per_task"]:
            row[r["task"]] = r["mae"]
        held.append(row)
        print(f"[held-out] {name:<8} {' '.join(prog):<40} mean MAE = {e['mean_mae']:.3f}")

    pd.DataFrame(history).to_csv(OUT / "OUTER-HISTORY.csv", index=False)
    pd.DataFrame(lineage).to_csv(OUT / "LINEAGE.csv", index=False)
    pd.DataFrame(held).to_csv(OUT / "HELDOUT.csv", index=False)
    best_dev = [min(h["dev_mean_mae"] for h in history if h["generation"] <= g) for g in range(GENERATIONS + 1)]
    line_plot(list(range(GENERATIONS + 1)), {"best accepted dev mean MAE": best_dev}, OUT / "outer_loop_curve.png",
              "AIDE²-style outer loop: development score by generation", "outer generation", "mean selection MAE (MPa)")
    final = held[-1]
    r0h = next(h for h in held if h["researcher"] == "R0")
    hum = next(h for h in held if h["researcher"] == "R_human")
    task_cols = [c for c in held[0] if ":" in c]
    wins_vs_r0 = sum(final[c] < r0h[c] for c in task_cols)
    wins_vs_h = sum(final[c] < hum[c] for c in task_cols)
    write_json(OUT / "SUMMARY.json", {"lineage": lineage, "heldout": held, "final_vs_R0_task_wins": wins_vs_r0,
                                      "final_vs_human_task_wins": wins_vs_h, "n_heldout_tasks": len(task_cols),
                                      "total_fits": int(sum(r["fits"] for r in ledger.rows))})
    (OUT / "RESULTS.md").write_text(
        "# AIDE²-style outer loop (generated)\n\n## Accepted lineage (development tasks)\n\n" +
        md_table(lineage, ["generation", "program", "dev_mean_mae", "change"]) +
        "\n\n## Held-out transfer (tasks never scored by the outer loop)\n\n" +
        md_table(held, ["researcher", "program", "heldout_mean_mae"] + task_cols) +
        f"\n\nFinal accepted researcher beats R0 on {wins_vs_r0}/{len(task_cols)} held-out tasks and the hand-written "
        f"R_human on {wins_vs_h}/{len(task_cols)}.\n\nTotal fits: {sum(r['fits'] for r in ledger.rows)}\n")
    print(f"\nFinal researcher beats R0 on {wins_vs_r0}/{len(task_cols)} held-out tasks; "
          f"beats R_human on {wins_vs_h}/{len(task_cols)}. Total fits {sum(r['fits'] for r in ledger.rows)}")


if __name__ == "__main__":
    main()
