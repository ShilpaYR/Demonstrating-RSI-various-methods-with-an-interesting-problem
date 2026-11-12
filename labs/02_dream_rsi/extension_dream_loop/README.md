# Extension · The full Dream-RSI loop (explore → dream → redeploy → dream)

Labs 10.07–10.09 teach each piece separately. This script closes the loop the way Dream-RSI does. **Only the exploration policy changes.** The discovery agent that proposes child recipes, the models and the evaluator stay fixed.

```bash
python labs/02_dream_rsi/extension_dream_loop/run.py      # ~6 s
```

## Code walkthrough

| Piece | Code | Notes |
|---|---|---|
| Fixed discovery agent | `candidate_children(parent)` | From the root it drafts median, linear, tree, linear/domain. From a node it proposes feature swaps and model swaps. 21 distinct recipes exist, more than one 12-fit run can cover. |
| Policy (the improved object) | `run_policy(policy, env)` | Parameters: `select` (best / breadth / newest first), `k` children per expansion, `root_drafts`, `patience` (early stop after *n* non-improving fits). The **same function** runs online and in replay. |
| Online world | `OnlineEnv.expand` | Really fits recipes, under a hard `Budget(12)` |
| Replay simulator | `ReplayEnv.expand` | Reveals only *recorded* children of the selected node. Asking for more than history holds counts as a **coverage miss**, not a score. |
| Dreaming | `dream(history)` | Replays all 54 policies on every simulator. Score = mean regret (MPa) + β·mean fits, with β = 0.10 declared beforehand (`DECLARED.json`). No fits. |

## Results (measured)

| Stage | What happened |
|---|---|
| Round 0 online | π0 = `breadth_first, k=2, root=4, never stop` explored conventional concrete with 12 fits (best: forest/raw, 4.06 MPa) → simulator T0 |
| Dream 1 | 54 policies × 1 simulator in ~3 ms, 0 fits. π0's score is 1.20; the best, **π1 = `breadth_first, k=1, root=2, stop after 2`**, scores 0.60 (same regret, half the fits) |
| Round 1 online (fresh fly-ash work) | π0: 12 fits, retained gbm/raw, eval MAE 3.640. **π1: 5 fits**, the same recipe, eval MAE 3.640 |
| Dream 2 | The pool grew to 3 simulators. π1 is still #1, so the loop has converged. |
| Round 2 online (fresh: unseen mix designs) | π0: 12 fits, eval MAE 4.879. **π1: 5 fits**, eval MAE 4.879 |

**Result:** the dreamed policy matched the baseline's quality on two fresh tasks with **58% fewer fits** (5 vs 12). That is the kind of cost-at-equal-quality gain Dream-RSI reports, at toy scale.

**Honest limits.**
1. The best recipe sits two levels deep, where an early-stopping policy finds it quickly. A task whose best recipe is deep in the tree would punish π1.
2. π1 has one coverage miss in dream 1. Its replay score is partly unsupported, which the ranking file reports.
3. The replay score (β) is a fixed choice. Changing β changes which policy wins.
4. Round 2 reuses research-pool rows that earlier rounds saw under other splits. The policies do not memorise rows, but the tasks are not independent.

Outputs: `tree_round*.png`, `dream1_ranking.csv`, `dream2_ranking.csv`, `LOOP-SUMMARY.json`, `RESULTS.md`, `LEDGER.csv`.
