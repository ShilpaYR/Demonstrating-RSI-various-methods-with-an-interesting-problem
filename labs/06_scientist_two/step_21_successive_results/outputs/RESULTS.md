# 10.21 results (generated)

Every edge carries the hash of the research procedure that produced it (`SCIENTIST-PROCEDURE.md`).

| edge | study | hypothesis | retained | selection_mae | split | fits | procedure_hash |
|---|---|---|---|---|---|---|---|
| L0 -> L1 | 10.18 | Abrams' w/b + log(age) features help a fixed linear recipe | linear/domain | 6.027 | row | 1 | f97bddfc36e9 |
| L1 -> L2 | 10.19 | a boosted estimator beats the linear one on the same features (screen 2 ideas, ablate) | gbm/domain | 3.534 | row | 4 | f97bddfc36e9 |
| L2 -> L3 | 10.20 | advantage survives a split by mix design (reviewer's leakage criticism) | gbm/domain, claim narrowed | 3.844 | by mix design | 2 | f97bddfc36e9 |

* **Procedure hash on every edge: `f97bddfc36e9` - identical.** The stored procedure never changed.
* What *did* change across studies: the baseline (each result became the next baseline), the author's accumulated
  context (results already seen), and the split in 10.20. An unchanged hash says nothing about those, so they are
  recorded here.
* L3's MAE is on a different split (by mix design); it is *not* a regression - it is a more honest measurement.
