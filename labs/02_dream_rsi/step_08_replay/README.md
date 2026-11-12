# 10.08 · Replay only what the history can answer (Dream-RSI 2/3)

**What you build:** two replay policies evaluated on a recorded discovery tree, with missing coverage made explicit.
**Why it matters:** replay can save environment executions, but it cannot reveal outcomes that were never recorded.
**Starting state:** the frozen tree from 10.07. `run.py` verifies its hash before reading it.
**Budget:** no new model fits. Two primary policy replays, one unsupported query, and two replays on a reduced-coverage copy.

```bash
python labs/02_dream_rsi/step_08_replay/run.py
```

## Code walkthrough (`run.py`)

1. **Load the frozen history.** `check_frozen(TREE.frozen.json, hash from CHECKS.json)` refuses to run if 10.07's tree was edited.
2. **`ReplayTool`** is the replay simulator in miniature. `run(order, max_units)` walks a policy's node order and reveals a node only if (a) it exists, (b) its parent has already been revealed, and (c) it was actually executed. Otherwise it returns `UNKNOWN: …` and the walk stops. It never calls a model; `new_fits` is always 0.
3. **Policies are frozen code**, written to `policies/P0.json` and `P1.json` with hashes. **P0** (declared baseline) is median → linear/domain. **P1** (challenger) is median → tree/raw. The policies do not peek at scores to choose their next node.
4. **Compare.** Each policy is replayed and its trace saved (`primary/P*_TRACE.csv`). `LEDGER.csv` records replay computation time separately from the *reused* historical fit seconds.
5. **Unsupported query.** A → C → D returns `UNKNOWN: proposed, never executed` for D.
6. **Freeze the selection** to `SELECTED.json` (hashed). 10.09 must test exactly this choice.
7. **Try one change.** Copy the history without the winner's node C and replay both policies again.

## Results (measured, 0 new fits)

| Recorded coverage | P0 best MAE | P1 best MAE | Replay winner |
|---|---:|---:|---|
| original tree | 5.638 | **5.513** | **P1** (tree-first) |
| copy without C | **5.638** | 15.791 | **P0** |

Unsupported query A → C → D: `UNKNOWN: proposed, never executed`.

**The ranking flipped without a single new model being trained.** Only the evidence available to replay changed. Replay ranks policies *within its coverage*; it is not a measurement of the world.

## Check your result

- [x] No new fit occurs (`new_fits = 0` in every trace; the ledger has no `fit` rows).
- [x] Unsupported paths return unknown.
- [x] Costs are not reported as zero. Replay computation, checking, and the 10.07 fits that paid for the reused outcomes are all in the ledger.

## Check your understanding (answers)

1. **What does replay save?** Re-running fits whose outcomes are already in the history.
2. **What still costs resources?** Designing policies, running the replay, checking, and the original fits that created the history.
3. **What should an absent branch return?** UNKNOWN or unsupported, never a guessed score.
4. **Why can replay overfit?** A policy can specialise to one small recorded tree. Here a 0.13 MPa gap between B and C, measured on 92 rows, decided the winner.

**Research connection:** [Dream-RSI](https://arxiv.org/abs/2609.14858). **Activity type:** replay.
