"""Lab 10.08 - Replay only what the history can answer (Dream-RSI, part 2 of 3).

Starting state: the frozen discovery tree from 10.07 (hash-checked).
Budget: NO new model fits. Two primary policy replays, one unsupported query,
and two replays on a reduced-coverage copy (the "try one change").

The replay tool is the Dream-RSI "replay simulator" in miniature: a policy
asks for nodes in its own order; the tool reveals a node's *recorded* outcome
only if the node was executed and its parent has already been revealed.
Anything else returns UNKNOWN and the policy's walk stops there.
"""
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import pandas as pd  # noqa: E402

from rsi_concrete import Ledger, check_frozen, freeze  # noqa: E402
from rsi_concrete.contract import sha256_text  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402

TREE_DIR = HERE.parent / "step_07_discovery_tree" / "outputs"
OUT = HERE / "outputs"
PREDICTION = (
    "Q: Can replay alone decide whether a brand-new model family would win?\n"
    "Prediction (recorded before replay): No. Replay can only rank policies over nodes that were "
    "actually executed; a new family (e.g. the proposed forest D) returns UNKNOWN. I expect the "
    "tree-first policy P1 to win replay because C had the lower recorded MAE."
)

# Exploration policies = executable node orders (fixed code, no peeking at scores).
POLICIES = {
    "P0": {"description": "declared baseline: median baseline, then the interpretable linear+domain model",
           "order": ["A", "B"], "max_units": 2},
    "P1": {"description": "challenger: median baseline, then a non-linear tree on raw inputs",
           "order": ["A", "C"], "max_units": 2},
}
UNSUPPORTED_QUERY = {"description": "follow P1 and then the proposed forest D", "order": ["A", "C", "D"],
                     "max_units": 3}


class ReplayTool:
    """Read-only replay over a recorded tree. It never fits a model."""

    def __init__(self, tree: pd.DataFrame):
        self.tree = tree.set_index("node")

    def run(self, order, max_units):
        revealed = {"R"}
        trace, best, units, reused_fit_seconds = [], None, 0, 0.0
        for step, node in enumerate(order, start=1):
            if units >= max_units:
                trace.append({"step": step, "node": node, "result": "not requested: unit budget reached"})
                break
            if node not in self.tree.index:
                trace.append({"step": step, "node": node, "result": "UNKNOWN: node absent from history"})
                break
            row = self.tree.loc[node]
            if row["parent"] not in revealed:
                trace.append({"step": step, "node": node, "result": "UNKNOWN: parent not revealed"})
                break
            if row["status"] == "proposed" or pd.isna(row["selection_mae"]) or row["selection_mae"] == "":
                trace.append({"step": step, "node": node, "result": "UNKNOWN: proposed, never executed"})
                break
            units += 1
            revealed.add(node)
            if row["status"] == "failed":
                trace.append({"step": step, "node": node, "result": "recorded failure"})
                continue
            mae = float(row["selection_mae"])
            reused_fit_seconds += float(row["fit_seconds"])
            best = mae if best is None else min(best, mae)
            trace.append({"step": step, "node": node, "recipe": row["recipe"], "result": f"recorded MAE {mae:.3f}",
                          "best_so_far": round(best, 6)})
        return {"trace": trace, "best_mae": best, "units": units, "reused_fit_seconds": round(reused_fit_seconds, 6),
                "new_fits": 0}


def replay_and_log(tool, name, policy, ledger, phase, folder):
    t0 = time.perf_counter()
    res = tool.run(policy["order"], policy["max_units"])
    secs = time.perf_counter() - t0
    ledger.add(phase, "replay", name, secs, 0, f"reused {res['units']} recorded outcomes")
    res["replay_seconds"] = round(secs, 6)
    folder.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(res["trace"]).to_csv(folder / f"{name}_TRACE.csv", index=False)
    return res


def main():
    banner("Lab 10.08 - Replay policies over the frozen 10.07 tree (no new fits)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before replay)\n\n{PREDICTION}\n")
    checks = json.load(open(TREE_DIR / "CHECKS.json"))
    check_frozen(TREE_DIR / "TREE.frozen.json", checks["tree_frozen_hash"])
    print(f"[history] tree hash verified: {checks['tree_frozen_hash']}")
    tree = pd.read_csv(TREE_DIR / "TREE.csv", keep_default_na=False)
    tree["selection_mae"] = tree["selection_mae"].replace("", float("nan")).astype(float)
    ledger = Ledger(OUT / "LEDGER.csv")
    for name, pol in POLICIES.items():
        pol["hash"] = freeze(OUT / "policies" / f"{name}.json", {k: pol[k] for k in ("description", "order", "max_units")})
        print(f"[policy] {name} frozen hash={pol['hash']}: {pol['order']}  ({pol['description']})")

    # ---- Step 2: compare policies on the full recorded tree --------------------------------
    tool = ReplayTool(tree)
    results = {}
    for name, pol in POLICIES.items():
        results[name] = replay_and_log(tool, name, pol, ledger, "replay:primary", OUT / "primary")
        print(f"[replay] {name}: best recorded MAE = {results[name]['best_mae']:.3f}  units={results[name]['units']}  "
              f"new fits=0  replay compute={results[name]['replay_seconds']*1000:.2f} ms  "
              f"(historical fit seconds reused={results[name]['reused_fit_seconds']:.4f})")
    winner = min(results, key=lambda k: (results[k]["best_mae"], results[k]["units"]))
    loser = [k for k in results if k != winner][0]
    print(f"[select] replay winner = {winner} ({POLICIES[winner]['description']})")

    # ---- Unsupported query ---------------------------------------------------------------
    uq = replay_and_log(tool, "UNSUPPORTED_A_C_D", UNSUPPORTED_QUERY, ledger, "replay:unsupported", OUT / "unsupported")
    print(f"[query] A->C->D: {[t['result'] for t in uq['trace']]}")
    assert uq["trace"][-1]["result"].startswith("UNKNOWN"), "D must be unknown"

    selected = {
        "selected_policy": winner,
        "selected_policy_hash": POLICIES[winner]["hash"],
        "baseline_policy": "P0",
        "baseline_policy_hash": POLICIES["P0"]["hash"],
        "is_update": winner != "P0",
        "replay_scores": {k: v["best_mae"] for k, v in results.items()},
        "selection_rule": "lowest best recorded MAE; tie -> fewer units",
        "tree_hash": checks["tree_frozen_hash"],
        "frozen_at": now(),
    }
    sel_hash = freeze(OUT / "SELECTED.json", selected)
    print(f"[freeze] SELECTED.json hash={sel_hash}  (10.09 must test exactly this choice)")

    # ---- Try one change: remove the winner's best node from a COPY of the history --------------
    win_node = POLICIES[winner]["order"][-1]
    reduced = tree[tree.node != win_node].copy()
    reduced.to_csv(OUT / f"TREE_without_{win_node}.csv", index=False)
    tool2 = ReplayTool(reduced)
    cov = {}
    for name, pol in POLICIES.items():
        cov[name] = replay_and_log(tool2, f"{name}_without_{win_node}", pol, ledger, "replay:reduced-coverage",
                                   OUT / "reduced_coverage")
        print(f"[coverage copy without {win_node}] {name}: best = {cov[name]['best_mae']:.3f}  "
              f"trace={[t['result'] for t in cov[name]['trace']]}")
    cov_winner = min(cov, key=lambda k: (cov[k]["best_mae"], cov[k]["units"]))

    rows = [
        {"history": "original tree", "P0_best": results["P0"]["best_mae"], "P1_best": results["P1"]["best_mae"],
         "winner": winner, "new_fits": 0},
        {"history": f"copy without {win_node}", "P0_best": cov["P0"]["best_mae"], "P1_best": cov["P1"]["best_mae"],
         "winner": cov_winner, "new_fits": 0},
    ]
    table = md_table(rows, ["history", "P0_best", "P1_best", "winner", "new_fits"],
                     ["Recorded coverage", "P0 best MAE", "P1 best MAE", "Replay winner", "New fits"])
    write_json(OUT / "REPLAY-SUMMARY.json", {"primary": results, "unsupported": uq, "reduced": cov,
                                             "selected": selected, "selected_hash": sel_hash})
    (OUT / "RESULTS.md").write_text(
        "# 10.08 results (generated)\n\n" + table +
        f"\n\nUnsupported query A->C->D: `{uq['trace'][-1]['result']}`.\n\n"
        f"The ranking {'changed' if cov_winner != winner else 'did not change'} when the history lost node "
        f"{win_node}, although no model was trained: only the *evidence available to replay* changed.\n\n"
        "## Cost ledger (replay phase)\n\n" + ledger.totals_markdown() +
        "\n\nZero new fits does not mean zero cost: replay computation, policy design and checking still cost "
        "time, and the reused outcomes were paid for in 10.07.\n")
    print("\n" + table)
    print(f"\nRanking changed under reduced coverage: {cov_winner != winner}")


if __name__ == "__main__":
    main()
