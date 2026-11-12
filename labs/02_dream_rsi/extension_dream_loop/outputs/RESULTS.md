# Dream-RSI loop extension (generated)

Round 0: pi0 `breadth_first|k=2|root=4|stop=never` explored conventional concrete online with 12 fits (best 4.056 MPa, forest/raw).

## Dream 1 - top 5 of 54 policies (1 simulator, 0 fits, 2.3 ms)

| policy | mean_regret_mpa | mean_fits | coverage_misses | score |
|---|---|---|---|---|
| breadth_first|k=1|root=2|stop=2 | 0.000 | 6.000 | 1 | 0.600 |
| breadth_first|k=1|root=3|stop=2 | 0.000 | 7.000 | 1 | 0.700 |
| breadth_first|k=2|root=2|stop=2 | 0.000 | 7.000 | 2 | 0.700 |
| best_first|k=1|root=2|stop=2 | 0.000 | 7.000 | 7 | 0.700 |
| best_first|k=1|root=2|stop=4 | 0.000 | 7.000 | 7 | 0.700 |

pi0 replay score: 1.2

## Dream 2 - top 5 (3 simulators, 0 fits, 4.8 ms)

| policy | mean_regret_mpa | mean_fits | coverage_misses | score |
|---|---|---|---|---|
| breadth_first|k=1|root=2|stop=2 | 0.000 | 5.333 | 1 | 0.533 |
| breadth_first|k=2|root=2|stop=2 | 0.000 | 5.667 | 4 | 0.567 |
| breadth_first|k=1|root=3|stop=2 | 0.000 | 6.000 | 2 | 0.600 |
| breadth_first|k=2|root=3|stop=2 | 0.000 | 6.333 | 5 | 0.633 |
| breadth_first|k=1|root=2|stop=4 | 0.000 | 6.333 | 13 | 0.633 |

## Online rounds

| round | task | policy | rule | fits | best_selection_mae | retained | evaluation_mae |
|---|---|---|---|---|---|---|---|
| 1 | flyash | pi0 | breadth_first|k=2|root=4|stop=never | 12 | 3.380 | gbm/raw | 3.640 |
| 1 | flyash | pi1 | breadth_first|k=1|root=2|stop=2 | 5 | 3.380 | gbm/raw | 3.640 |
| 2 | main_grouped | pi0 | breadth_first|k=2|root=4|stop=never | 12 | 4.578 | gbm/raw | 4.879 |
| 2 | main_grouped | pi1 | breadth_first|k=1|root=2|stop=2 | 5 | 4.578 | gbm/raw | 4.879 |

## Ledger

| Phase | Kind | Units | Fits | Seconds |
|---|---|---:|---:|---:|
| round0 | fit | 12 | 12 | 0.6067 |
| dream1 | replay | 1 | 0 | 0.0023 |
| round1 | fit | 17 | 17 | 0.8868 |
| round1 | check | 2 | 0 | 0.3386 |
| dream2 | replay | 1 | 0 | 0.0048 |
| round2 | fit | 17 | 17 | 1.3536 |
| round2 | check | 2 | 0 | 0.5228 |
| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |
