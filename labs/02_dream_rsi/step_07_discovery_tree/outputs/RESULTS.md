# 10.07 results (generated)

| node | parent | recipe | status | selection_mae | fit_seconds |
|---|---|---|---|---|---|
| R |  | workspace | root |  | 0.000 |
| A | R | median/raw | ok | 15.791 | 0.011 |
| B | A | linear/domain | ok | 5.638 | 4.90e-03 |
| C | A | tree/raw | ok | 5.513 | 4.17e-03 |
| D | C | forest/domain (proposed) | proposed |  | 0.000 |

## Cost ledger

| Phase | Kind | Units | Fits | Seconds |
|---|---|---:|---:|---:|
| discovery | fit | 3 | 3 | 0.0203 |
| discovery | proposal | 2 | 0 | 0.0000 |
| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |
