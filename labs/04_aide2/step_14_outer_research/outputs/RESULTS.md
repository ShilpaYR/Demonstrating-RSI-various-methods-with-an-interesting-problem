# 10.14 results (generated)

| researcher | program | fits | retained | retained_selection_mae | rejected_or_wasted |
|---|---|---|---|---|---|
| R0 | D:median D:linear D:tree | 3 | tree/raw | 6.087 | 0 |
| R1 | D:median D:tree I:domain | 3 | tree/domain | 5.227 | 0 |
| R1x2 (illustration) | D:median D:tree I:domain I:gbm I:forest D:gbm | 6 | gbm/domain | 3.534 | 2 |

**Outer change:** D:linear (step 2, MAE 9.231) was superseded and never used as a parent, so it is removed; the IMPROVE operator now runs one fit earlier.

## Whole nested ledger

| lab | phase | kind | units | fits | seconds |
|---|---|---|---|---|---|
| 10.13 (trace that motivated the edit) | inner:R0 | fit | 4 | 4 | 0.036 |
| 10.14 | illustration:R1x2 | fit | 6 | 6 | 1.238 |
| 10.14 | inner:R0 | fit | 3 | 3 | 0.013 |
| 10.14 | inner:R1 | fit | 3 | 3 | 0.013 |
| 10.14 | outer | outer_proposal | 1 | 0 | 2.40e-05 |

Total fits behind this one comparison: **16** (not just the 3 of the winning search).
