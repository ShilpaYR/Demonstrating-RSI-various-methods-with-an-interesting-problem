# 10.09 · Test the replay winner on fresh work (Dream-RSI 3/3)

**What you build:** an online confirmation comparison after replay selection.
**Starting state:** the frozen replay-selected policy (P1) and the baseline (P0). New task conditions are declared before running.
**Fresh work:** *fly-ash concrete*, where cement is partly replaced by coal fly ash: greener concrete that gains strength more slowly. None of its rows were in the 10.07 history (overlap = 0 rows, checked in code).
**Budget:** four fits in total, two per policy. Earlier replay-selection overhead is included in the full ledger.

```bash
python labs/02_dream_rsi/step_09_online/run.py
```

## Code walkthrough (`run.py`)

1. **Re-verify** `SELECTED.json` against the hash stored by 10.08, and load the frozen policy files. Each policy's nodes are mapped back to the exact recipes recorded in 10.07 (`recipe_json`).
2. **Declare the contract** (`CONTRACT.json`, frozen). It states what is new (fly-ash regime, zero row overlap), what the author already knew (public dataset; no fly-ash outcome inspected), the policies, the budget, and the choice rule.
3. **Run online.** Each frozen policy gets its own `Budget(2)` and fits its two recipes on the fly-ash task. Each arm keeps its lower selection-MAE candidate.
4. **Freeze the choices** (`CHOICES-FREEZE.json`), then call `sealed.evaluate_frozen`. It re-checks the hash and only then reads the fresh task's evaluation rows.
5. **Full ledger** (`FULL-LEDGER.csv`) concatenates the 10.07 discovery, 10.08 replay and 10.09 online costs.
6. **Try one change** (`NEXT-POLICY-PROPOSAL.md`). Online failures motivate a P2, which is **not run**. It explains why P2 needs a new confirmation set. The extension does that.

## Results (measured)

| Policy | Role | Retained | Selection MAE | Evaluation MAE (fresh) |
|---|---|---|---:|---:|
| P0 | baseline | linear/domain | 4.577 | **4.477** |
| P1 | **replay winner** | tree/raw | 5.126 | 5.068 |

![online](outputs/online_comparison.png)

**The replay winner lost online.** On fly-ash concrete, the binder-aware water/binder ratio (which counts fly ash as binder) let the *linear* model beat the raw-input tree by 0.59 MPa. The replay was implemented correctly. Its history simply came from a different material regime. My recorded prediction (that P1 would still win) was wrong, and that is kept.

## Check your result

- [x] New outcomes come from real fits (4 trial records, each verified from its predictions file).
- [x] Policies stayed frozen (hash-checked before running; choices frozen before evaluation).
- [x] The conclusion reports both phases and their costs (`RESULTS.md` → full ledger).

## Check your understanding (answers)

1. **Why freeze the policies?** If online results could edit them, the confirmation would partly become a new search.
2. **Can a correct replay still pick a loser?** Yes, as happened here. Replay is correct *about the recorded history*, but the world changed (a new material regime).
3. **What does a fair cost report include?** History collection (3 fits), replay (5 replays), online fits (4) and checks, without double counting.
4. **Is this a Dream-RSI reproduction?** No. It is a classroom mechanism with two fixed policies.

**Research connection:** [Dream-RSI](https://arxiv.org/abs/2609.14858). **Activity type:** mechanism exercise.
