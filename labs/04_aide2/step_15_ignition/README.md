# 10.15 · Test the ignition claim separately (AIDE² 3/3)

**What you build:** a comparison that uses the old and new researchers as *improvers*.
**Starting state:** parent R0 and child R1 and their 10.14 evidence. The 10.14 MAE is **not** reused as proof.
**Budget:** two outer proposals and matched fixture evaluations (no fits), plus a separately declared optional budget of 24 fits.

```bash
python labs/04_aide2/step_15_ignition/run.py
```

## Code walkthrough

1. **`IGNITION-PLAN.json` (frozen first)** records the question, the improvers, the starting researcher **T0 = D:median D:linear D:poly_linear D:forest**, the allowed edits, the two outcomes, and the decision rule: *R1 is the better improver only if it wins on both outcomes; otherwise the result is inconclusive.*
2. **Role swap.** `project_edit(improver, T0)` is a declared, narrow adapter. The improver's operator preference is projected into T0: keep T0's first token, then the improver's preferred tokens, then T0's remaining tokens, truncated to four.
   * T0 edited by R0 → `D:median D:linear D:tree D:poly_linear`
   * T0 edited by R1 → `D:median D:tree I:domain D:linear`
3. **Outcome (a): constructed fixtures.** Three hand-made, complete outcome tables (F1: domain features help a non-linear model; F2: domain features hurt; F3: a linear world) are walked by `replay_program`. *These are constructed, not measured.*
4. **Outcome (b): held-out fits.** Each edited target runs on conventional, fly-ash and unseen-mix tasks (24 declared fits).
5. **Try one change.** An "over-complicated" improver whose procedure repeats `I:gbm` wastes a fit on a duplicate.

## Results

| Outcome | T0 edited by R0 | T0 edited by R1 |
|---|---|---|
| (a) fixtures passed (of 3) | 1 | 1 |
| (b) held-out MAE, conventional | 5.513 | **4.918** |
| (b) held-out MAE, fly-ash | 5.126 | **4.531** |
| (b) held-out MAE, unseen mixes | 5.679 | **5.437** |

**Verdict (by the predeclared rule): INCONCLUSIVE.** R1's edit produced the better target on all three held-out tasks, but the fixtures tie: both edits fail F1 and F2 and pass F3. Three tasks and one projection rule cannot establish that the better task researcher is the better improver. This mirrors Weco's own finding that ignition was not statistically significant.

## Check your result

- [x] The audit does not call the paper's ignition result established.
- [x] The comparison uses a new outcome (the quality of the *produced* researcher), not the recycled 10.14 MAE.

## Check your understanding (answers)

1. **Why can't the 10.14 MAE answer this?** It measures R1 as a *researcher*. Ignition asks about R1 as an *improver of researchers*, which is a different role and a different outcome.
2. **Can the task-search winner lose as an improver?** Yes. The try-one-change example shows how strong optimiser habits (repeating a strong operator) can write wasteful procedures.
3. **Why does an inconclusive result not invalidate 10.14?** The two labs answer different questions.
4. **What would strengthen the claim?** More targets, more held-out tasks, an outcome measured over several improvement *rounds*, and paired statistics.

**Research connection:** [Weco AIDE²](https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement); Weco reports insufficient ignition evidence. **Activity type:** mechanism exercise.
