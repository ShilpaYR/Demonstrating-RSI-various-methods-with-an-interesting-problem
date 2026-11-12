# 10.14 · Improve the inner researcher under a total budget (AIDE² 2/3)

**What you build:** an outer comparison of two inner-researcher procedures.
**Starting state:** researcher R0, its failure-free 4-fit trace from 10.13, and the unchanged evaluator.
**Budget:** two researchers × three fits each, plus the outer proposal and checking costs.

```bash
python labs/04_aide2/step_14_outer_research/run.py
```

## Code walkthrough

1. **Outer proposal.** `outer_propose(program, trace)` is the fixed outer researcher, documented in `OUTER-RULE.md`. It finds draft operators whose candidate was superseded and never used as a parent, and removes the earliest one (the median is kept as a sanity anchor). On the 10.13 trace it removes **`D:linear`**, so `I:domain` runs one fit earlier.
2. **Freeze the comparison** (`COMPARISON-PLAN.json`): parent R0 (first 3 tokens) vs child R1, the same start, the same evaluator and seed, three fits each.
3. **Run both researchers** with `run_researcher`. Their traces go to `TRACE_R0.csv` and `TRACE_R1.csv`.
4. **Whole nested ledger** (`FULL-LEDGER.csv`). It includes the 10.13 trace that *motivated* the edit, the outer proposal, both researchers, and the illustration below.
5. **Try one change.** R1 gets **twice** the budget in a separate illustration.

## Results (measured)

| Researcher | Program | Fits | Retained | Selection MAE |
|---|---|---:|---|---:|
| R0 (parent) | D:median D:linear D:tree | 3 | tree/raw | 6.087 |
| **R1 (child)** | D:median D:tree I:domain | 3 | tree/domain | **5.227** |
| R1×2 (illustration, *unfair*) | … + I:gbm I:forest D:gbm | 6 | gbm/domain | 3.534 |

![comparison](outputs/researcher_comparison.png)

**Total fits behind this one comparison: 16** (the 4-fit trace in 10.13, 3 + 3 here, and 6 for the illustration), not just the 3 of the winning search.

**Honest reading:** R1 wins at a matched 3-fit budget, but the edit was designed from a trace on *this same task* (exposed data). That supports "this one procedure change helped here", not ignition and not general superiority. The extension tests transfer properly.

**Try one change:** with double the budget, R1×2 reaches 3.53 MPa. That gain mixes the procedure change with twice the compute, so it no longer isolates the procedure change.

## Check your result

- [x] Starting artifacts and declared budgets match (3 = 3, same split, same seed).
- [x] All nested attempts remain in the ledger.
- [x] The claim is limited to this comparison.

## Check your understanding (answers)

1. **What is the edited object?** The researcher's procedure, not a task candidate.
2. **What cost is missing if only the winning search is counted?** The discovery trace (10.13), the outer proposal, the losing parent run and any checks: 16 fits instead of 3.
3. **Why matched budgets?** Otherwise a better score could come from more compute (see R1×2).
4. **Why is this weak evidence?** The outer rule saw the same task's trace. Exposed-data improvements need held-out confirmation.

**Research connection:** [Weco AIDE²](https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement). **Activity type:** mechanism exercise.
