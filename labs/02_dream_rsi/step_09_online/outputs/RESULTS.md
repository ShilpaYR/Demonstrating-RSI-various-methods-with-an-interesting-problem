# 10.09 results (generated)

| policy | role | retained | selection_mae | evaluation_mae |
|---|---|---|---|---|
| P0 | baseline | linear/domain | 4.577 | 4.477 |
| P1 | replay winner | tree/raw | 5.126 | 5.068 |

Replay winner: **P1**. Online winner on fresh fly-ash work: **P0**. Agreement: **False**.

## Full ledger (discovery + replay + online)

| lab | phase | kind | units | fits | seconds |
|---|---|---|---|---|---|
| 10.07 | discovery | fit | 3 | 3 | 0.020 |
| 10.07 | discovery | proposal | 2 | 0 | 2.00e-05 |
| 10.08 | replay:primary | replay | 2 | 0 | 4.90e-04 |
| 10.08 | replay:reduced-coverage | replay | 2 | 0 | 3.78e-04 |
| 10.08 | replay:unsupported | replay | 1 | 0 | 2.06e-04 |
| 10.09 | online | check | 2 | 0 | 8.12e-03 |
| 10.09 | online | fit | 4 | 4 | 0.015 |

Agent/LLM inference cost: unknown (outside the measured loop).
