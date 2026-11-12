"""Extension - the full Dream-RSI loop: explore online -> build replay simulators ->
dream (evaluate many candidate exploration policies offline) -> redeploy online ->
add the new trees to the simulator pool -> dream again.

What is recursively improved: the *exploration policy* (which node to expand,
how many children per expansion, when to stop). The discovery agent that
proposes child recipes, the models and the evaluator stay FIXED - as in
Dream-RSI, "only the exploration policy code changes".

Tasks (each online round uses work the previous rounds did not score):
  round 0  history     conventional concrete (no fly ash)   baseline policy pi0
  round 1  fresh       fly-ash concrete                     pi0 vs dreamed pi1
  round 2  fresh       all mixes, split by MIX DESIGN       pi1 vs dreamed pi2 (if pi2 != pi1)
Online budget: at most 12 fits per policy per round. The fixed discovery agent can
propose 21 distinct recipes (5 model families x 4 feature groups + the median), so no
single online run covers the space and replay will hit coverage limits.
"""
import itertools
import json
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

import pandas as pd  # noqa: E402

from rsi_concrete import Budget, Ledger, fit_and_score, freeze, get_split, recipe_id  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import render_tree  # noqa: E402
from rsi_concrete.sealed import evaluate_frozen  # noqa: E402

OUT = HERE / "outputs"
K_MAX = 12          # online fit budget per policy per round
BETA = 0.10         # replay score: regret (MPa) + BETA * fits  (declared before dreaming)
SEED = 17

PREDICTION = (
    "Prediction (before running): dreaming will prefer a policy that stops early or expands the best node "
    "first, because replay rewards reaching the tree's best recipe with fewer fits. Online, I expect the dreamed "
    "policy to use clearly fewer fits than pi0 with a similar (maybe slightly worse) best MAE. Replay cannot "
    "score recipes that pi0 never tried, so any policy that wants them will show coverage misses."
)


# ----------------------------------------------------------------------------------------
# The FIXED discovery agent: proposes child recipes of a node in a deterministic order.
# ----------------------------------------------------------------------------------------
ROOT_DRAFTS = [("median", "raw"), ("linear", "raw"), ("tree", "raw"), ("linear", "domain")]


def candidate_children(parent):
    if parent is None:  # root
        return [{"model": m, "features": f, "seed": SEED} for m, f in ROOT_DRAFTS]
    m, f = parent["model"], parent["features"]
    alt = [g for g in ["domain", "raw", "abrams_only", "domain_no_logage"] if g != f]
    out = [(m, alt[0]), ("gbm", f), ("forest", f), (m, alt[1]), ("poly_linear", f), ("tree", f), (m, alt[2])]
    return [{"model": mm, "features": ff, "seed": SEED} for mm, ff in out if (mm, ff) != (m, f) and mm != "median"]


# ----------------------------------------------------------------------------------------
# Environments: online (really fits) and replay (reveals recorded children only)
# ----------------------------------------------------------------------------------------
class OnlineEnv:
    def __init__(self, split, out_dir, budget, ledger, phase):
        self.split, self.out_dir, self.budget, self.ledger, self.phase = split, out_dir, budget, ledger, phase
        self.nodes = {"R": {"id": "R", "parent": None, "recipe": None, "mae": None, "children": []}}
        self.seen = set()
        self.fits = 0

    def expand(self, node_id, k):
        parent = self.nodes[node_id]
        made = []
        for rec in candidate_children(parent["recipe"]):
            if len(made) >= k or self.budget.remaining == 0:
                break
            rid = recipe_id(rec)
            if rid in self.seen:
                continue
            self.seen.add(rid)
            nid = f"n{len(self.nodes)}"
            r = fit_and_score(rec, self.split, self.out_dir, nid, self.budget)
            self.fits += 1
            self.ledger.add(self.phase, "fit", f"{nid} {rid}", r["fit_seconds"], 1)
            self.nodes[nid] = {"id": nid, "parent": node_id, "recipe": rec, "mae": r["selection_mae"],
                               "children": [], "fit_seconds": r["fit_seconds"]}
            parent["children"].append(nid)
            made.append(nid)
        return made, 0

    def can_spend(self):
        return self.budget.remaining > 0


class ReplayEnv:
    """Replay simulator built from one recorded tree. Never fits anything."""

    def __init__(self, recorded):
        self.rec = recorded  # dict id -> node (with ordered 'children')
        self.nodes = {"R": {"id": "R", "parent": None, "recipe": None, "mae": None, "children": []}}
        self.cursor = {}
        self.fits = 0  # recorded outcomes revealed (would-be fits)

    def expand(self, node_id, k):
        recorded_kids = self.rec[node_id]["children"]
        c = self.cursor.get(node_id, 0)
        revealed = recorded_kids[c:c + k]
        self.cursor[node_id] = c + len(revealed)
        for nid in revealed:
            src = self.rec[nid]
            self.nodes[nid] = {"id": nid, "parent": node_id, "recipe": src["recipe"], "mae": src["mae"],
                               "children": []}
            self.nodes[node_id]["children"].append(nid)
            self.fits += 1
        # coverage miss: the policy asked for more children than history recorded
        wanted_more = len(revealed) < k
        generator_has_more = len(candidate_children(self.rec[node_id]["recipe"])) > len(recorded_kids)
        return revealed, int(wanted_more and generator_has_more)

    def can_spend(self):
        return self.fits < K_MAX


# ----------------------------------------------------------------------------------------
# The exploration policy (the object that is improved)
# ----------------------------------------------------------------------------------------
def run_policy(policy, env):
    """Shared by online execution and replay - identical decision code in both worlds."""
    exhausted, order, best, since_improve, misses = set(), 0, None, 0, 0
    root_expansions = 0
    while env.can_spend():
        if root_expansions < policy["root_drafts"]:
            target = "R"
            k = 1
            root_expansions += 1
        else:
            cands = [n for n in env.nodes.values() if n["id"] != "R" and n["mae"] is not None
                     and n["id"] not in exhausted]
            if not cands:
                break
            if policy["select"] == "best_first":
                target = min(cands, key=lambda n: n["mae"])["id"]
            elif policy["select"] == "breadth_first":
                target = sorted(cands, key=lambda n: int(n["id"][1:]))[0]["id"]
            else:  # newest_first (depth-first-like)
                target = sorted(cands, key=lambda n: -int(n["id"][1:]))[0]["id"]
            k = policy["k"]
        made, miss = env.expand(target, k)
        misses += miss
        if not made:
            exhausted.add(target)
            if target == "R":
                root_expansions = policy["root_drafts"]
            continue
        order += 1
        for nid in made:
            m = env.nodes[nid]["mae"]
            if m is None:
                continue
            if best is None or m < best * 0.99:
                best, since_improve = m, 0
            else:
                since_improve += 1
        if policy["patience"] is not None and since_improve >= policy["patience"]:
            break
    return {"best_mae": best, "fits": env.fits, "coverage_misses": misses}


def policy_name(p):
    pat = "never" if p["patience"] is None else p["patience"]
    return f"{p['select']}|k={p['k']}|root={p['root_drafts']}|stop={pat}"


POLICY_SPACE = [
    {"select": s, "k": k, "root_drafts": r, "patience": pat}
    for s, k, r, pat in itertools.product(["best_first", "breadth_first", "newest_first"], [1, 2], [2, 3, 4],
                                          [None, 2, 4])
]
PI0 = {"select": "breadth_first", "k": 2, "root_drafts": 4, "patience": None}  # broad, never stops early


def online_round(policy, split, tag, ledger, phase):
    budget = Budget(K_MAX, tag)
    env = OnlineEnv(split, OUT / "online" / tag, budget, ledger, phase)
    res = run_policy(policy, env)
    best_node = min((n for n in env.nodes.values() if n["mae"] is not None), key=lambda n: n["mae"])
    res.update(retained=recipe_id(best_node["recipe"]), retained_recipe=best_node["recipe"], tree=env.nodes)
    viz = [{"id": n["id"], "parent": n["parent"], "label": "root" if n["recipe"] is None else recipe_id(n["recipe"]),
            "status": "root" if n["id"] == "R" else ("best" if n is best_node else "ok"), "mae": n["mae"]}
           for n in env.nodes.values()]
    render_tree(viz, OUT / f"tree_{tag}.png", f"{tag}: {policy_name(policy)}  ({env.fits} fits)")
    return res


def dream(history, ledger, phase):
    """Evaluate every candidate policy in every replay simulator. No fits."""
    rows = []
    t0 = time.perf_counter()
    for p in POLICY_SPACE:
        regrets, fits, misses = [], [], 0
        for tname, tree in history.items():
            tree_best = min(n["mae"] for n in tree.values() if n["mae"] is not None)
            r = run_policy(p, ReplayEnv(tree))
            regrets.append(r["best_mae"] - tree_best)
            fits.append(r["fits"])
            misses += r["coverage_misses"]
        mean_regret = sum(regrets) / len(regrets)
        mean_fits = sum(fits) / len(fits)
        rows.append({"policy": policy_name(p), "mean_regret_mpa": round(mean_regret, 4), "mean_fits": mean_fits,
                     "coverage_misses": misses, "score": round(mean_regret + BETA * mean_fits, 4), "_p": p})
    secs = time.perf_counter() - t0
    ledger.add(phase, "replay", f"{len(POLICY_SPACE)} policies x {len(history)} simulators", secs, 0)
    rows.sort(key=lambda r: (r["score"], r["coverage_misses"], r["policy"]))
    return rows, secs


def finalize(res, split, tag, ledger):
    path = OUT / "online" / tag / "CHOICE.json"
    h = freeze(path, {"retained_recipe": res["retained_recipe"], "selection_mae": res["best_mae"]})
    ev = evaluate_frozen(res["retained_recipe"], split, path, h)
    ledger.add(tag.split("_")[0], "check", f"{tag} evaluation", ev["seconds"])
    return ev["final_mae"]


def main():
    banner("Extension - full Dream-RSI loop (online -> replay -> dream -> redeploy -> dream)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()})\n\n{PREDICTION}\n")
    ledger = Ledger(OUT / "LEDGER.csv")
    freeze(OUT / "DECLARED.json", {"K_MAX": K_MAX, "BETA": BETA, "policy_space_size": len(POLICY_SPACE),
                                   "pi0": PI0, "score": "mean regret (MPa) + BETA * mean fits; lower is better",
                                   "tasks": ["conventional", "flyash", "main_grouped"]})
    summary = []

    # Round 0 - online exploration with pi0 on the history task -------------------------------
    hist_split = get_split("conventional")
    r0 = online_round(PI0, hist_split, "round0_pi0_conventional", ledger, "round0")
    print(f"[round 0 online] pi0={policy_name(PI0)} fits={r0['fits']} best={r0['best_mae']:.3f} ({r0['retained']})")
    history = {"T0_conventional": r0["tree"]}

    # Dream 1 ----------------------------------------------------------------------------
    ranking1, s1 = dream(history, ledger, "dream1")
    pi1 = ranking1[0]["_p"]
    pd.DataFrame([{k: v for k, v in r.items() if k != "_p"} for r in ranking1]).to_csv(OUT / "dream1_ranking.csv", index=False)
    pi0_row = next(r for r in ranking1 if r["_p"] == PI0)
    print(f"[dream 1] replayed {len(POLICY_SPACE)} policies in {s1*1000:.1f} ms, 0 fits. "
          f"pi0 score={pi0_row['score']} -> pi1={ranking1[0]['policy']} score={ranking1[0]['score']}")
    freeze(OUT / "pi1.json", pi1)

    # Round 1 - redeploy online on fresh fly-ash work: pi0 vs pi1 ---------------------------
    fresh1 = get_split("flyash")
    r1a = online_round(PI0, fresh1, "round1_pi0_flyash", ledger, "round1")
    r1b = online_round(pi1, fresh1, "round1_pi1_flyash", ledger, "round1")
    e1a, e1b = finalize(r1a, fresh1, "round1_pi0_flyash", ledger), finalize(r1b, fresh1, "round1_pi1_flyash", ledger)
    for name, r, e in [("pi0", r1a, e1a), ("pi1", r1b, e1b)]:
        print(f"[round 1 online] {name}: fits={r['fits']:>2} best selection MAE={r['best_mae']:.3f} "
              f"retained={r['retained']:<16} evaluation MAE={e:.3f}")
        summary.append({"round": 1, "task": "flyash", "policy": name, "rule": policy_name(PI0 if name == "pi0" else pi1),
                        "fits": r["fits"], "best_selection_mae": r["best_mae"], "retained": r["retained"],
                        "evaluation_mae": e})
    history["T1_flyash_pi0"] = r1a["tree"]
    history["T1_flyash_pi1"] = r1b["tree"]

    # Dream 2 - the simulator pool has grown ------------------------------------------------
    ranking2, s2 = dream(history, ledger, "dream2")
    pi2 = ranking2[0]["_p"]
    pd.DataFrame([{k: v for k, v in r.items() if k != "_p"} for r in ranking2]).to_csv(OUT / "dream2_ranking.csv", index=False)
    pi1_rank = next(i for i, r in enumerate(ranking2) if r["_p"] == pi1) + 1
    print(f"[dream 2] pool={len(history)} simulators; pi2={ranking2[0]['policy']} (pi1 now ranks #{pi1_rank})")
    freeze(OUT / "pi2.json", pi2)

    # Round 2 - fresh: new mix designs (grouped split). pi1 vs pi2 (or pi0 vs pi1 if converged)
    fresh2 = get_split("main_grouped")
    contenders = [("pi1", pi1), ("pi2", pi2)] if pi2 != pi1 else [("pi0", PI0), ("pi1", pi1)]
    for name, pol in contenders:
        tag = f"round2_{name}_grouped"
        r = online_round(pol, fresh2, tag, ledger, "round2")
        e = finalize(r, fresh2, tag, ledger)
        print(f"[round 2 online] {name}: fits={r['fits']:>2} best selection MAE={r['best_mae']:.3f} "
              f"retained={r['retained']:<16} evaluation MAE={e:.3f}")
        summary.append({"round": 2, "task": "main_grouped", "policy": name, "rule": policy_name(pol),
                        "fits": r["fits"], "best_selection_mae": r["best_mae"], "retained": r["retained"],
                        "evaluation_mae": e})

    write_json(OUT / "LOOP-SUMMARY.json", {"pi0": PI0, "pi1": pi1, "pi2": pi2, "rounds": summary,
                                           "round0": {"fits": r0["fits"], "best": r0["best_mae"], "retained": r0["retained"]},
                                           "dream1_top5": [{k: v for k, v in r.items() if k != "_p"} for r in ranking1[:5]],
                                           "dream2_top5": [{k: v for k, v in r.items() if k != "_p"} for r in ranking2[:5]]})
    table = md_table(summary, ["round", "task", "policy", "rule", "fits", "best_selection_mae", "retained", "evaluation_mae"])
    d1 = md_table([{k: v for k, v in r.items() if k != "_p"} for r in ranking1[:5]],
                  ["policy", "mean_regret_mpa", "mean_fits", "coverage_misses", "score"])
    d2 = md_table([{k: v for k, v in r.items() if k != "_p"} for r in ranking2[:5]],
                  ["policy", "mean_regret_mpa", "mean_fits", "coverage_misses", "score"])
    (OUT / "RESULTS.md").write_text(
        "# Dream-RSI loop extension (generated)\n\n"
        f"Round 0: pi0 `{policy_name(PI0)}` explored conventional concrete online with {r0['fits']} fits "
        f"(best {r0['best_mae']:.3f} MPa, {r0['retained']}).\n\n"
        f"## Dream 1 - top 5 of {len(POLICY_SPACE)} policies (1 simulator, 0 fits, {s1*1000:.1f} ms)\n\n{d1}\n\n"
        f"pi0 replay score: {pi0_row['score']}\n\n"
        f"## Dream 2 - top 5 ({len(history)} simulators, 0 fits, {s2*1000:.1f} ms)\n\n{d2}\n\n"
        f"## Online rounds\n\n{table}\n\n## Ledger\n\n{ledger.totals_markdown()}\n")
    print("\n" + table)


if __name__ == "__main__":
    main()
