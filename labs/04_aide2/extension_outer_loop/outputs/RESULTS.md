# AIDE²-style outer loop (generated)

## Accepted lineage (development tasks)

| generation | program | dev_mean_mae | change |
|---|---|---|---|
| 0 | D:median D:linear D:tree I:domain | 5.092 | start (R0 from lab 10.13) |
| 1 | D:median D:linear D:forest I:domain | 4.048 | replace low-gain D:tree (step 3, mean gain 2.30 MPa) with D:forest |
| 2 | D:median D:linear D:forest D:gbm | 3.865 | replace low-gain I:domain (step 4, mean gain 0.17 MPa) with D:gbm |

## Held-out transfer (tasks never scored by the outer loop)

| researcher | program | heldout_mean_mae | conventional:2026 | flyash:2026 | main_grouped:2026 |
|---|---|---|---|---|---|
| R0 | D:median D:linear D:tree I:domain | 4.962 | 4.918 | 4.531 | 5.437 |
| R_human | D:linear D:forest I:domain D:gbm | 3.700 | 3.569 | 3.380 | 4.150 |
| gen1 | D:median D:linear D:forest I:domain | 3.787 | 3.569 | 3.641 | 4.150 |
| gen2 | D:median D:linear D:forest D:gbm | 4.005 | 4.056 | 3.380 | 4.578 |

Final accepted researcher beats R0 on 3/3 held-out tasks and the hand-written R_human on 0/3.

Total fits: 312
