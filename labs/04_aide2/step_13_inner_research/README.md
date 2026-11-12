# 10.13 · Inspect an inner ML researcher (AIDE² 1/3)

**What you build:** a small inner researcher with explicit proposal operators and candidate selection.
**Starting state:** the `main` concrete task, a fixed evaluator and a four-fit inner budget.

```bash
python labs/04_aide2/step_13_inner_research/run.py
```

## Code walkthrough

1. **Write the procedure first.** `INNER-RESEARCHER.md` (frozen with a hash) defines R0 = `D:median → D:linear → D:tree → I:domain`, the parent-selection rule (IMPROVE edits the current best), the retention rule (lowest selection MAE), the debug behaviour, and the four-fit budget.
2. **Execute it** with `run_researcher(R0, split, …)` from `rsi_concrete/researcher.py`. For each token, `propose()` turns the operator into a concrete recipe and parent, `fit_and_score` runs it under the budget, and the trace records operator, parent, candidate, outcome, decision, best-so-far and both cost types.
3. **Try one change.** `replay_program(ALT_ORDER, known)` replays the *same* operators in a different order using only recorded outcomes, and stops at the first candidate nobody executed.

## Results (measured)

| Step | Operator | Parent | Candidate | Selection MAE | Decision |
|---:|---|---|---|---:|---|
| 1 | D:median | root | median/raw | 14.816 | retain |
| 2 | D:linear | root | linear/raw | 9.231 | retain |
| 3 | D:tree | root | tree/raw | 6.087 | retain |
| 4 | I:domain | R0_s3 (tree) | tree/domain | **5.227** | retain (final) |

**Try one change:** order `D:median, D:linear, I:domain, D:tree`. At step 3, `I:domain` would improve the best-so-far *linear* model and produce **linear/domain, which was never executed → UNKNOWN**. The history cannot say whether the new order is better. Moving one operator changed which parent the IMPROVE step acts on.

## Check your result

- [x] Operator choices and budget are visible (`INNER-RESEARCHER.md`, `TRACE.csv`, `LEDGER.csv`).
- [x] The retained result is identifiable: tree/domain, 5.227 MPa.
- [x] Labelled as a small adaptation of the nested-research idea.

## Check your understanding (answers)

1. **What makes this a research *procedure* and not a list of scores?** The operators, their order, the parent rule and the retention rule. Together they explain *how* tree/domain was reached.
2. **Can changing the order alter the result under a small budget?** Yes. IMPROVE acts on the current best, so its parent depends on what has already run.
3. **Why keep rejected candidates?** They are part of the search cost, and later procedure edits (10.14) are motivated by them.
4. **Is this AIDE²?** No. It is a 4-token, rule-based adaptation; AIDE is an LLM agent with draft/debug/improve tree search.

**Research connection:** [Weco's AIDE² report](https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement), 14 Jul 2026. **Activity type:** mechanism exercise.
