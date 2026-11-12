# 10.15 results (generated)

## Edited targets

* **T0 edited by R0:** `['D:median', 'D:linear', 'D:tree', 'D:poly_linear']`
* **T0 edited by R1:** `['D:median', 'D:tree', 'I:domain', 'D:linear']`

## Outcome (a) - constructed fixtures (no fits)

| target | fixture | retained_mae | pass |
|---|---|---|---|
| T0 edited by R0 | F1 domain features help a non-linear model | 6 | False |
| T0 edited by R0 | F2 domain features hurt (noisy engineered columns) | 6 | False |
| T0 edited by R0 | F3 everything simple is enough (linear world) | 3 | True |
| T0 edited by R1 | F1 domain features help a non-linear model | 4.500 | False |
| T0 edited by R1 | F2 domain features hurt (noisy engineered columns) | 6 | False |
| T0 edited by R1 | F3 everything simple is enough (linear world) | 3 | True |

## Outcome (b) - held-out tasks (24 declared fits)

| task | T0 edited by R0 | T0 edited by R1 | R0_minus_R1 |
|---|---|---|---|
| conventional | 5.513 | 4.918 | 0.595 |
| flyash | 5.126 | 4.531 | 0.595 |
| main_grouped | 5.679 | 5.437 | 0.242 |

**Verdict:** INCONCLUSIVE: the two outcomes disagree or are mixed, so this exercise does not show that the better task researcher is the better improver.

## Try one change - an over-complicated improver

Program `['D:median', 'I:gbm', 'I:forest', 'I:gbm']` (gradient boosting twice -> a duplicate wastes a fit):

| fixture | retained_mae | pass |
|---|---|---|
| F1 domain features help a non-linear model | 15 | False |
| F2 domain features hurt (noisy engineered columns) | 15 | False |
| F3 everything simple is enough (linear world) | 12 | False |

A strong task optimiser can still write procedures that waste budget; task skill and improvement skill can diverge.
