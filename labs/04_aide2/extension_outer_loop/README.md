# Extension · An AIDE²-style outer loop with held-out transfer

The full AIDE² structure at laptop scale: an outer agent repeatedly rewrites an inner research agent, keeps only budget-bounded wins on **development** tasks, and every accepted agent is then tested on **held-out** tasks that the loop never optimised (Weco's "second-order generalisation" check). A hand-written researcher plays the role of Weco's human-tuned baseline.

```bash
python labs/04_aide2/extension_outer_loop/run.py     # ~45 s, 312 fits
```

## Code walkthrough

| Piece | Code | Notes |
|---|---|---|
| Inner agent | `run_researcher(program, …)` | 4 operator tokens = 4 fits per task |
| Development tasks | `DEV_TASKS` | 3 re-splits of the research pool (seeds 101–103) |
| Held-out tasks | `HELDOUT_TASKS` | conventional, fly-ash and unseen-mix-design tasks; scored only after the loop |
| Outer agent | `outer_proposals()` | Reads the traces, computes the mean gain per step and the duplicates, then proposes ≤ 3 edits: replace a duplicate-prone token, replace the lowest-gain token, or move the highest-gain IMPROVE earlier. Programs it has already tried are skipped. |
| Acceptance | `ACCEPT_MARGIN = 0.5%` | Keep only a budget-matched improvement in mean development MAE |
| Baselines | `R0` (lab 10.13), `R_HUMAN` | R_HUMAN = `D:linear D:forest I:domain D:gbm`, written by the author before running |

## Results (measured)

| Generation | Accepted program | Dev mean MAE | Outer reason |
|---:|---|---:|---|
| 0 | D:median D:linear D:tree I:domain | 5.092 | start (R0) |
| 1 | D:median D:linear **D:forest** I:domain | 4.048 | replace low-gain D:tree with D:forest |
| 2 | D:median D:linear D:forest **D:gbm** | 3.865 | replace low-gain I:domain with D:gbm |
| 3–8 | rejected all proposals | – | no proposal beat 3.865 by 0.5% |

| Researcher | Held-out mean MAE | conventional | fly-ash | unseen mixes |
|---|---:|---:|---:|---:|
| R0 | 4.962 | 4.918 | 4.531 | 5.437 |
| **R_human** | **3.700** | 3.569 | 3.380 | 4.150 |
| gen 1 | 3.787 | 3.569 | 3.641 | 4.150 |
| gen 2 (final) | 4.005 | 4.056 | 3.380 | 4.578 |

![curve](outputs/outer_loop_curve.png)

## Reading the result (what it does and does not show)

* **Transfer is real:** both accepted generations beat their starting point R0 on **3/3 held-out tasks**. Development gains carried over to tasks the loop never saw (−24% mean MAE for gen 1).
* **Later is not always better:** gen 2 was better than gen 1 on the development tasks but *worse* on held-out tasks (4.005 vs 3.787). It overfit the development tasks. Weco reported something similar: AIDE₈₅ was not uniformly better than AIDE₄₇.
* **It did not beat the human:** R_human wins 3/3 against the final generation. The trace explains why. The outer proposer never edits step 1, so every generation keeps spending a fit on `D:median`, which the human did not. That is a blind spot in the **fixed** outer agent, and only an improvable outer agent could fix it, which is exactly the ignition question.
* **Not ignition:** the outer proposer never changes. This is "Level 1"-style evidence at toy scale.

Outputs: `OUTER-HISTORY.csv` (every proposal, accepted or not), `LINEAGE.csv`, `HELDOUT.csv`, `SUMMARY.json`, `LEDGER.csv`.
