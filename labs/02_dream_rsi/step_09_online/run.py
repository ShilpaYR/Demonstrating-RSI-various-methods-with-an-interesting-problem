"""Lab 10.09 - Test the replay winner on fresh work (Dream-RSI, part 3 of 3).

Starting state: the frozen replay selection from 10.08 and the baseline policy.
Fresh work: *fly-ash concrete* - a greener material regime (cement partly
replaced by coal fly ash) whose rows were never in the 10.07 history.
Budget: four fits total, two per policy. Policies stay frozen.
The full ledger includes the 10.07 discovery and 10.08 replay costs.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import pandas as pd  # noqa: E402

from rsi_concrete import Budget, Ledger, check_frozen, fit_and_score, freeze, get_split, verify_trial  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import bar_compare  # noqa: E402
from rsi_concrete.sealed import evaluate_frozen  # noqa: E402

DISC = HERE.parent / "step_07_discovery_tree" / "outputs"
REPLAY = HERE.parent / "step_08_replay" / "outputs"
OUT = HERE / "outputs"
FITS_PER_POLICY = 2
PREDICTION = (
    "Q: Could a replay winner lose online even if the replay implementation is correct?\n"
    "Prediction (recorded before online fits): Yes. Replay only ranked policies on conventional concrete; "
    "fly-ash mixes gain strength more slowly and differently, so the ranking could flip. My guess is that "
    "the tree-first policy P1 still wins, but by a smaller margin."
)


def main():
    banner("Lab 10.09 - Online confirmation on fresh fly-ash concrete (4 fits)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()}, before execution)\n\n{PREDICTION}\n")

    # ---- Step 1: freeze policies and declare the new task BEFORE executing ------------------
    replay_summary = json.load(open(REPLAY / "REPLAY-SUMMARY.json"))
    check_frozen(REPLAY / "SELECTED.json", replay_summary["selected_hash"])  # unchanged since 10.08
    selected = json.load(open(REPLAY / "SELECTED.json"))
    tree = pd.read_csv(DISC / "TREE.csv", keep_default_na=False).set_index("node")
    policies = {}
    for name in ("P0", "P1"):
        pol = json.load(open(REPLAY / "policies" / f"{name}.json"))
        recipes = [json.loads(tree.loc[n, "recipe_json"]) for n in pol["order"]]  # recipes recorded in 10.07
        policies[name] = {"order": pol["order"], "recipes": recipes, "description": pol["description"]}
    hist = get_split("conventional")
    fresh = get_split("flyash")
    overlap = set(hist.train.row_id) & set(fresh.train.row_id) | set(hist.selection.row_id) & set(fresh.selection.row_id)
    contract = {
        "fresh_task": fresh.describe(),
        "history_task": hist.describe(),
        "what_is_new": "Every fresh row contains fly ash (ash > 0). No fresh row appeared in the 10.07 history "
                       f"(row overlap = {len(overlap)}). Fly ash slows early strength gain, so the input-output "
                       "relationship differs from conventional concrete.",
        "what_the_author_knew": "The UCI concrete dataset is public and well known; the author has general knowledge "
                                "that tree ensembles do well on it. No fly-ash outcome was inspected before this run.",
        "policies": {k: {"order": v["order"], "recipes": v["recipes"]} for k, v in policies.items()},
        "selected_from_replay": selected["selected_policy"],
        "baseline": "P0",
        "fits_per_policy": FITS_PER_POLICY,
        "choice_rule": "each arm retains its lower selection-MAE candidate; choices are frozen before the "
                       "evaluation partition of the fresh task is read",
        "frozen_at": now(),
    }
    contract_hash = freeze(OUT / "CONTRACT.json", contract)
    print(f"[contract] fresh task = fly-ash concrete ({fresh.describe()}), overlap with history = {len(overlap)} rows")
    print(f"[contract] frozen hash={contract_hash}; replay-selected policy = {selected['selected_policy']}")

    # ---- Step 2: run both frozen policies online ---------------------------------------
    ledger = Ledger(OUT / "LEDGER.csv")
    online = {}
    for name, pol in policies.items():
        budget = Budget(FITS_PER_POLICY, f"10.09 {name}")
        recs = []
        for node, recipe in zip(pol["order"], pol["recipes"]):
            rec = fit_and_score(recipe, fresh, OUT / name, f"{name}_{node}", budget)
            ledger.add("online", "fit", f"{name} {rec['recipe_id']}", rec["fit_seconds"], 1)
            assert verify_trial(OUT / name, rec)
            recs.append(rec)
            print(f"[online {name}] {rec['recipe_id']:<14} selection MAE = {rec['selection_mae']:.3f}")
        best = min((r for r in recs if r["status"] == "ok"), key=lambda r: r["selection_mae"])
        online[name] = {"records": recs, "retained": best}

    choices = {k: {"retained_recipe": v["retained"]["recipe"], "selection_mae": v["retained"]["selection_mae"]}
               for k, v in online.items()}
    choices["frozen_at"] = now()
    ch_hash = freeze(OUT / "CHOICES-FREEZE.json", choices)
    print(f"[freeze] retained choices frozen hash={ch_hash} - now reading the fresh task's evaluation rows")

    rows = []
    for name, v in online.items():
        ev = evaluate_frozen(v["retained"]["recipe"], fresh, OUT / "CHOICES-FREEZE.json", ch_hash)
        ledger.add("online", "check", f"{name} evaluation", ev["seconds"], 0, "re-fit of frozen choice + eval")
        v["evaluation"] = ev
        rows.append({"policy": name, "role": "replay winner" if name == selected["selected_policy"] else
                     ("baseline" if name == "P0" else "challenger"),
                     "retained": v["retained"]["recipe_id"], "selection_mae": v["retained"]["selection_mae"],
                     "evaluation_mae": ev["final_mae"]})
        print(f"[evaluate {name}] retained {v['retained']['recipe_id']}: evaluation MAE = {ev['final_mae']:.3f}")

    online_winner = min(rows, key=lambda r: r["evaluation_mae"])["policy"]
    agree = online_winner == selected["selected_policy"]

    # ---- Full ledger: discovery + replay + online -----------------------------------------
    full = pd.concat([pd.read_csv(DISC / "LEDGER.csv").assign(lab="10.07"),
                      pd.read_csv(REPLAY / "LEDGER.csv").assign(lab="10.08"),
                      pd.read_csv(OUT / "LEDGER.csv").assign(lab="10.09")])
    full.to_csv(OUT / "FULL-LEDGER.csv", index=False)
    summary = full.groupby(["lab", "phase", "kind"]).agg(units=("item", "count"), fits=("fits", "sum"),
                                                          seconds=("seconds", "sum")).reset_index()
    summary_md = md_table(summary.to_dict(orient="records"), ["lab", "phase", "kind", "units", "fits", "seconds"])

    write_json(OUT / "ONLINE-RESULTS.json", {"contract_hash": contract_hash, "choices_hash": ch_hash,
                                             "results": rows, "online_winner": online_winner,
                                             "replay_winner": selected["selected_policy"],
                                             "agree": agree})
    bar_compare([f"{r['policy']} ({r['retained']})" for r in rows], [r["evaluation_mae"] for r in rows],
                OUT / "online_comparison.png", "10.09 fresh fly-ash task: evaluation MAE of each frozen policy",
                ylabel="Evaluation MAE (MPa)", colors=["#94a3b8", "#22c55e"])

    # ---- Try one change: propose (do NOT run) a next policy version ------------------------
    worst = max(online[online_winner]["retained"]["slices"].items(), key=lambda kv: kv[1]["mae"] or 0)
    (OUT / "NEXT-POLICY-PROPOSAL.md").write_text(f"""# Next-policy proposal (UNEXECUTED)

Written after the online comparison. It is **not** part of this result.

* Observation: the online winner `{online_winner}` retained `{online[online_winner]['retained']['recipe_id']}`;
  its worst selection slice on fly-ash concrete is `{worst[0]}` (MAE {worst[1]['mae']:.2f} MPa, n={worst[1]['n']}).
* Proposal P2: `median/raw -> tree/raw -> forest/domain` (spend a third unit on an ensemble with
  water/binder and log-age features, which should help early-age fly-ash mixes).
* Why it needs a NEW confirmation set: P2 was designed after looking at this fly-ash run. Testing it on the same
  fly-ash rows would reuse the evidence that motivated it. It must be frozen and run on a task neither
  replay nor this online run has seen (see the `dream_loop` extension, which does exactly this).
""")
    table = md_table(rows, ["policy", "role", "retained", "selection_mae", "evaluation_mae"])
    (OUT / "RESULTS.md").write_text(
        "# 10.09 results (generated)\n\n" + table +
        f"\n\nReplay winner: **{selected['selected_policy']}**. Online winner on fresh fly-ash work: "
        f"**{online_winner}**. Agreement: **{agree}**.\n\n## Full ledger (discovery + replay + online)\n\n"
        + summary_md + "\n\nAgent/LLM inference cost: unknown (outside the measured loop).\n")
    print("\n" + table)
    print(f"\nReplay winner {selected['selected_policy']} vs online winner {online_winner}: agree={agree}")
    print("\n" + summary_md)


if __name__ == "__main__":
    main()
