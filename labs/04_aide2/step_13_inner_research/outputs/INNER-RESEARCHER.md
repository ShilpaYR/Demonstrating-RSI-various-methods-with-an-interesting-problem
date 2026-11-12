# INNER-RESEARCHER.md - procedure R0 (frozen before execution)

**Task:** predict concrete compressive strength (MPa) on the `main` task; score = selection MAE.
**Data and evaluator:** fixed (contract in `rsi_concrete/contract.py`); the final partition is sealed.

| Step | Operator | Meaning |
|---|---|---|
| 1 | `D:median` | DRAFT a trivial baseline (training median) |
| 2 | `D:linear` | DRAFT ridge regression on the 8 raw inputs |
| 3 | `D:tree`   | DRAFT a decision tree on the raw inputs |
| 4 | `I:domain` | IMPROVE the current best: add water/binder ratio, log(age), cement-replacement share, superplasticizer/binder |

* **Parent selection:** IMPROVE always edits the candidate with the lowest selection MAE so far.
* **Retention:** keep the lowest selection-MAE candidate; rejected candidates stay in the trace.
* **Debug:** if a fit fails, it is recorded as failed and the next IMPROVE uses the last good parent.
* **Budget:** four fits (one per operator). No result cache: duplicates are executed and wasted.
* **Procedure hash:** `62c26861f25b`
