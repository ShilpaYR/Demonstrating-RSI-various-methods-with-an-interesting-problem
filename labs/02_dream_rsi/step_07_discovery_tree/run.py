"""Lab 10.07 - Build a tree of attempted solutions (Dream-RSI, part 1 of 3).

Task: the Dream-RSI *history* task = conventional concrete (mixes with no fly ash).
Budget: three fits maximum. Proposal cost and fit cost are recorded separately.

Steps
  1. Define the tree: unscored root R, baseline A beneath R. Outcomes blank.
  2. Run A. The actor inspects A and proposes two recipe changes B and C.
  3. Run B and C (fits 2 and 3). Propose D under the best node but DO NOT fit it.
  4. Write TREE.csv, render the tree, write a coverage statement.
  5. "Try one change": add an extra unexecuted branch E and render it as unknown.
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import pandas as pd  # noqa: E402

from rsi_concrete import Budget, Ledger, fit_and_score, freeze, get_split, recipe_id, verify_trial  # noqa: E402
from rsi_concrete.ledger import banner, env_info, md_table, write_json  # noqa: E402
from rsi_concrete.plots import render_tree  # noqa: E402

OUT = HERE / "outputs"
MAX_FITS = 3
SEED = 17
PREDICTION = (
    "Q: Can an unvisited branch be assigned the score of a similar visited branch?\n"
    "Prediction (recorded before any fit): No. A proposed node such as D has no execution, so its "
    "outcome must stay UNKNOWN even if a sibling recipe looks similar. I also expect a model that uses the "
    "inputs (B or C) to beat the median baseline A by a wide margin."
)


def actor_propose_children(a_record: dict) -> tuple[list[dict], str]:
    """The fixed 'discovery agent': looks at the baseline and proposes two branches.

    It is executable code, so its proposal cost is measurable (and tiny); its
    rationale is written down so the lineage explains *why* each child exists.
    """
    worst = max(a_record["slices"].items(), key=lambda kv: kv[1]["mae"] or 0)
    children = [
        {"node": "B", "parent": "A", "recipe": {"model": "linear", "features": "domain", "seed": SEED},
         "why": "Median ignores every input. Try the cheapest model that uses inputs, with materials-science "
                "features (water/binder ratio, log age) so a linear model can bend with Abrams' law."},
        {"node": "C", "parent": "A", "recipe": {"model": "tree", "features": "raw", "seed": SEED},
         "why": "Alternative hypothesis: the interactions are better captured by a non-linear learner on the raw "
                "inputs, with no hand-made features."},
    ]
    note = (f"Baseline A has selection MAE {a_record['selection_mae']:.2f} MPa; its worst slice is "
            f"'{worst[0]}' (MAE {worst[1]['mae']:.2f}). Proposed two siblings that test different explanations.")
    return children, note


def main():
    banner("Lab 10.07 - Discovery tree on conventional concrete (no fly ash)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    from rsi_concrete.ledger import now
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")
    split = get_split("conventional")
    ledger = Ledger(OUT / "LEDGER.csv")
    budget = Budget(MAX_FITS, "10.07 discovery")
    write_json(OUT / "environment.json", {**env_info(), **split.describe()})

    # ---- Step 1: plan with blank outcomes ------------------------------------------------
    plan = pd.DataFrame([
        {"node": "R", "parent": "", "recipe": "initial workspace (no model)", "status": "root", "selection_mae": ""},
        {"node": "A", "parent": "R", "recipe": "median/raw", "status": "planned", "selection_mae": ""},
    ])
    plan.to_csv(OUT / "PLAN.csv", index=False)
    plan_hash = freeze(OUT / "PLAN.json", plan.to_dict(orient="records"))
    print(f"[plan] frozen PLAN.json hash={plan_hash}; every outcome is blank before execution")

    nodes = [{"id": "R", "parent": None, "label": "workspace", "status": "root", "mae": None,
              "recipe": None, "proposal_seconds": 0.0, "fit_seconds": 0.0, "trial": ""}]

    # ---- Step 2: fit A, then let the actor propose B and C ----------------------------------
    rec_a = fit_and_score({"model": "median", "features": "raw", "seed": SEED}, split, OUT, "A", budget)
    ledger.add("discovery", "fit", "A median/raw", rec_a["fit_seconds"], 1)
    nodes.append({"id": "A", "parent": "R", "label": rec_a["recipe_id"], "status": rec_a["status"],
                  "mae": rec_a["selection_mae"], "recipe": rec_a["recipe"], "proposal_seconds": 0.0,
                  "fit_seconds": rec_a["fit_seconds"], "trial": "trials/A.json"})
    print(f"[fit 1/3] A {rec_a['recipe_id']:<14} selection MAE = {rec_a['selection_mae']:.3f} MPa")

    t0 = time.perf_counter()
    children, note = actor_propose_children(rec_a)
    prop_s = time.perf_counter() - t0
    ledger.add("discovery", "proposal", "actor proposes B,C", prop_s, 0, "rule-based actor; LLM cost: none")
    with open(OUT / "BRANCH-DECISION.md", "w") as fh:
        fh.write("# Branch decision (written after A, before B and C)\n\n" + note + "\n\n")
        for c in children:
            fh.write(f"- **{c['node']}** (parent {c['parent']}): `{recipe_id(c['recipe'])}` - {c['why']}\n")
    print("[actor] " + note)

    # ---- Step 3: fit B and C ---------------------------------------------------------------
    for i, c in enumerate(children, start=2):
        rec = fit_and_score(c["recipe"], split, OUT, c["node"], budget)
        ledger.add("discovery", "fit", f"{c['node']} {rec['recipe_id']}", rec["fit_seconds"], 1)
        nodes.append({"id": c["node"], "parent": c["parent"], "label": rec["recipe_id"], "status": rec["status"],
                      "mae": rec["selection_mae"], "recipe": rec["recipe"],
                      "proposal_seconds": prop_s / len(children), "fit_seconds": rec["fit_seconds"],
                      "trial": f"trials/{c['node']}.json"})
        mae_txt = f"{rec['selection_mae']:.3f} MPa" if rec["status"] == "ok" else "FAILED: " + rec["error"]
        print(f"[fit {i}/3] {c['node']} {rec['recipe_id']:<14} selection MAE = {mae_txt}")

    measured = [n for n in nodes if n["status"] == "ok"]
    best = min(measured, key=lambda n: n["mae"])
    best["status_display"] = "best"
    # D: proposal under the best node; recorded with its proposal cost but never fitted.
    t0 = time.perf_counter()
    d_recipe = {"model": "forest", "features": "domain", "seed": SEED}
    d_prop = time.perf_counter() - t0
    ledger.add("discovery", "proposal", "actor proposes D (not fitted)", d_prop, 0, "budget exhausted")
    nodes.append({"id": "D", "parent": best["id"], "label": recipe_id(d_recipe) + " (proposed)",
                  "status": "proposed", "mae": None, "recipe": d_recipe, "proposal_seconds": d_prop,
                  "fit_seconds": 0.0, "trial": ""})
    print(f"[proposal] D {recipe_id(d_recipe)} under {best['id']}: NOT fitted (budget {budget.used}/{MAX_FITS} used)")

    # ---- Step 4: write the tree, check it, render it -------------------------------------
    rows = []
    for n in nodes:
        rows.append({
            "node": n["id"], "parent": n["parent"] or "", "recipe": n["label"], "status": n["status"],
            "selection_mae": "" if n["mae"] is None else n["mae"],
            "fit_seconds": n["fit_seconds"], "proposal_seconds": round(n["proposal_seconds"], 6),
            "trial_record": n["trial"],
            "recipe_json": "" if n["recipe"] is None else json.dumps(n["recipe"], sort_keys=True),
        })
    tree = pd.DataFrame(rows)
    tree.to_csv(OUT / "TREE.csv", index=False)
    tree_hash = freeze(OUT / "TREE.frozen.json", rows)

    checks = []
    for n in nodes:
        if n["status"] in ("ok", "failed"):
            rec = json.load(open(OUT / n["trial"]))
            checks.append({"node": n["id"], "trial_id_matches": rec["trial_id"] == n["id"],
                           "mae_recomputed_from_predictions": verify_trial(OUT, rec)})
    parents_ok = all((n["parent"] is None) or any(m["id"] == n["parent"] for m in nodes) for n in nodes)
    write_json(OUT / "CHECKS.json", {"parent_links_resolve": parents_ok, "trials": checks,
                                     "fits_used": budget.used, "fit_budget": MAX_FITS,
                                     "tree_frozen_hash": tree_hash})
    print(f"[check] parent links resolve: {parents_ok}; trial checks: {checks}")

    viz = [{**n, "status": n.get("status_display", n["status"])} for n in nodes]
    render_tree(viz, OUT / "tree.png", "10.07 discovery tree - conventional concrete (3 fits)")

    unknown = [n["id"] for n in nodes if n["status"] == "proposed"]
    failed = [n["id"] for n in nodes if n["status"] == "failed"]
    cov = f"""# Coverage statement (10.07)

* Task: `conventional` concrete (no fly ash), split fingerprint `{split.fingerprint()}`.
* Fits used: {budget.used} of {MAX_FITS}. Each measured node links to a trial record and a predictions file,
  and its MAE was recomputed from that file (see `CHECKS.json`).
* **Measured outcomes:** {', '.join(n['id'] for n in measured)}.
* **Failed attempts:** {', '.join(failed) if failed else 'none in this run (a failure would stay in the tree with its cost)'}.
* **Proposed but never executed (outcome UNKNOWN):** {', '.join(unknown)}.
* Root R is the initial workspace and has no score.
* Nothing in this tree says what D (or any other untried recipe) would score. Its siblings' scores
  are not evidence for it.
* Frozen tree hash: `{tree_hash}` (10.08 replays exactly this file).
"""
    (OUT / "COVERAGE.md").write_text(cov)

    # ---- Step 5: try one change - an extra unexecuted branch E ---------------------------
    worst_measured = max(measured, key=lambda n: n["mae"])
    viz_e = viz + [{"id": "E", "parent": worst_measured["id"], "label": "gbm/raw (idea only)",
                    "status": "proposed", "mae": None}]
    render_tree(viz_e, OUT / "tree_try_one_change.png",
                "Try one change: unexecuted branch E is shown as UNKNOWN, not given a sibling's score")

    table = md_table([{k: r[k] for k in ["node", "parent", "recipe", "status", "selection_mae", "fit_seconds"]}
                      for r in rows], ["node", "parent", "recipe", "status", "selection_mae", "fit_seconds"])
    (OUT / "RESULTS.md").write_text(
        "# 10.07 results (generated)\n\n" + table + "\n\n## Cost ledger\n\n" + ledger.totals_markdown() + "\n")
    print("\n" + table)
    print(f"\nBest measured node: {best['id']} ({best['label']}) MAE {best['mae']:.3f} MPa")
    print(f"Outputs written to {OUT}")


if __name__ == "__main__":
    main()
