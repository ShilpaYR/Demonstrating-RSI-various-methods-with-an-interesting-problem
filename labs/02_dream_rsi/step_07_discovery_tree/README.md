# 10.07 · Build a tree of attempted solutions (Dream-RSI 1/3)

**What you build:** a small discovery tree whose nodes link to actual ML trial outcomes.
**Why it matters:** a flat best-score list hides which proposals descended from which observations.
**Starting state:** a fresh workspace on the *conventional concrete* task (no fly ash; 276 train / 92 selection rows) and a three-attempt plan.
**Budget:** three fits maximum. Proposal cost and fit cost are recorded separately.

```bash
python labs/02_dream_rsi/step_07_discovery_tree/run.py
```

## Code walkthrough (`run.py`)

1. **Prediction first.** `PREDICTION` is written to `outputs/PREDICTION.md` before anything runs.
2. **Define the tree** (`PLAN.csv`, `PLAN.json`). It holds only R (unscored workspace root) and A (baseline), with every outcome blank. The plan is frozen with a hash.
3. **Fit A** with `fit_and_score(median/raw)`. Each call charges the hard `Budget(3)`, scores only the *selection* partition, and writes `trials/A.json` and `trials/A_predictions.csv`.
4. **Actor proposes children.** `actor_propose_children()` is the fixed "discovery agent". It reads A's slice errors and proposes **B = linear/domain** (Abrams' law features, so a linear model can bend) and **C = tree/raw** (a non-linear learner with no hand-made features). The rationale goes to `BRANCH-DECISION.md`, and the proposal time to `LEDGER.csv` as `kind=proposal`.
5. **Fit B and C** (fits 2 and 3). A failed fit would stay in the tree with status `failed` and its cost.
6. **Propose D** (forest/domain) under the best node. It is **not fitted** because the budget is spent, and it is recorded as `proposed` with no outcome.
7. **Check and render.** `TREE.csv` and the frozen `TREE.frozen.json` (whose hash 10.08 verifies). `CHECKS.json` confirms that parent links resolve and that every MAE is recomputed from its predictions file (`verify_trial`). The tree is drawn to `tree.png` and `COVERAGE.md` is written.

## Results (measured)

| Node | Parent | Recipe | Status | Selection MAE (MPa) |
|---|---|---|---|---:|
| R | – | initial workspace | root | unscored |
| A | R | median/raw | ok | 15.791 |
| B | A | linear/domain | ok | 5.638 |
| C | A | tree/raw | ok (**best**) | 5.513 |
| D | C | forest/domain | proposed | **UNKNOWN (no fit)** |

![discovery tree](outputs/tree.png)

## Check your result

- [x] Parent links and trial identities agree (`CHECKS.json`).
- [x] Failed attempts would remain in the tree. None failed in this run, which `COVERAGE.md` states explicitly.
- [x] No outcome of an unexplored branch is fabricated. D is "unknown (no fit)".

## Try one change

`tree_try_one_change.png` adds another unexecuted branch E (gbm/raw, an idea under the weakest node A). It is drawn as UNKNOWN; it is not given B's or C's score.

![try one change](outputs/tree_try_one_change.png)

## Check your understanding (answers)

1. **What does a node represent?** R is the initial workspace. Every other node is an attempted recipe with a trial record, or an explicitly unexecuted proposal (D).
2. **Why keep parent links?** They show which observation produced which proposal. B and C exist *because* A was weak on high-strength mixes.
3. **Can the tree prove a counterfactual outcome?** No. D's score is unknown, however similar it looks to C.
4. **Is this a paper reproduction?** No. It is a mechanism exercise on a different task, with different models and budget.

**Research connection:** [Dream-RSI](https://arxiv.org/abs/2609.14858), 14 Sep 2026. **Activity type:** mechanism exercise.
