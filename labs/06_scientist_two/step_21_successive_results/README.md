# 10.21 · Distinguish better discoveries from a better scientist (ScientistTwo 4/4)

**What you build:** a two-step research lineage and an audit of the researcher's own changes.
**Starting state:** the completed studies 10.18–10.20 and their research instructions.
**Budget:** no fits. The optional fresh test is only *proposed*.

```bash
python labs/06_scientist_two/step_21_successive_results/run.py
```

## Code walkthrough

1. **`SCIENTIST-PROCEDURE.md`** writes down the research procedure used in 10.18–10.20 and hashes it.
2. **`DISCOVERY-LINEAGE.md`** has one edge per study: hypothesis, baseline, retained artifact, MAE, split, fits and the **procedure hash**. It also lists what changed besides the procedure: the baseline, the author's accumulated context, and the split in 10.20. It is rendered to `lineage.png`.
3. **`CLAIM-AUDIT.md`** applies the `audit-rsi-claim` checklist to our lineage *and* to ScientistTwo's evaluations (what changes, what stays fixed, feedback, persistence, promotion, classification, supported claim, missing evidence, a counterexample, the next experiment).
4. **`MATCHED-EXPERIMENT-PROPOSAL.md`** (try one change): old vs new procedure from the same fresh baseline on unseen problems, with matched budgets. **Not executed.**

## Results

| Edge | Study | Retained | Selection MAE | Split | Procedure hash |
|---|---|---|---:|---|---|
| L0 → L1 | 10.18 | linear/domain | 6.027 | row | `f97bddfc36e9` |
| L1 → L2 | 10.19 | gbm/domain | 3.534 | row | `f97bddfc36e9` |
| L2 → L3 | 10.20 | gbm/domain, claim narrowed | 3.844 | by mix design | `f97bddfc36e9` |

![lineage](outputs/lineage.png)

**Audit verdict:** better *artifacts* from one *unchanged* procedure. The mechanism is "solver improvement under a fixed improver" plus retained context, not an improved scientist. ScientistTwo's evaluations, as described in the sources we could access, likewise assess outputs (86/107 problems improved over the human baseline, plus review scores), not a revised research procedure.

## Check your result

- [x] The audit names the evaluated object (the task artifacts).
- [x] It does not infer researcher self-improvement from successive task gains.

## Check your understanding (answers)

1. **Can a fixed procedure produce several better solutions in sequence?** Yes. That is exactly what the identical hash on every edge shows.
2. **What would show a better scientist?** Two procedure versions compared from the same fresh start with matched resources (see the proposal).
3. **What does the unchanged hash *not* tell you?** Whether memory, context, tools or model versions changed. Those are recorded separately.
4. **Is L3's higher MAE a regression?** No. It is a more honest measurement on a stricter split.

**Research connection:** [ScientistTwo](https://arxiv.org/abs/2609.19644). **Activity type:** result audit.
