# Sealed final check (generated)

| choice | recipe | final_mae | n_final |
|---|---|---|---|
| reference: ScientistTwo baseline (10.18) | linear/raw | 7.702 | 206 |
| AIDE² R0 retained (10.13) | tree/domain | 4.515 | 206 |
| AIDE² R1 retained (10.14) | tree/domain | 4.515 | 206 |
| ScientistTwo confirmed (10.19) | gbm/domain | 3.228 | 206 |

The final partition is a row-level split, so (as lab 10.20 showed) many final rows share a mix design with training rows: read these as 'new ages of known mixes'. Lab 10.20's grouped split is the estimate for unseen mixes.
