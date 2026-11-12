# 10.08 results (generated)

| Recorded coverage | P0 best MAE | P1 best MAE | Replay winner | New fits |
|---|---|---|---|---|
| original tree | 5.638 | 5.513 | P1 | 0 |
| copy without C | 5.638 | 15.791 | P0 | 0 |

Unsupported query A->C->D: `UNKNOWN: proposed, never executed`.

The ranking changed when the history lost node C, although no model was trained: only the *evidence available to replay* changed.

## Cost ledger (replay phase)

| Phase | Kind | Units | Fits | Seconds |
|---|---|---:|---:|---:|
| replay:primary | replay | 2 | 0 | 0.0005 |
| replay:unsupported | replay | 1 | 0 | 0.0002 |
| replay:reduced-coverage | replay | 2 | 0 | 0.0004 |
| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |

Zero new fits does not mean zero cost: replay computation, policy design and checking still cost time, and the reused outcomes were paid for in 10.07.
