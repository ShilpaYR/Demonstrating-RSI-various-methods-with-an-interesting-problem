# Part 2 · AIDE²: researchers as the object of an experiment (course labs 10.13–10.15)

**Source method:** Weco AI's AIDE² report (14 Jul 2026). An **outer** agent rewrites the code of an **inner** ML-research agent, keeps only budget-bounded score wins, and checks transfer to held-out benchmarks. Weco places it at "Level 1". Its *ignition* comparison (is the improved agent a better improver?) was not significant.

**Our question:** *Does a better concrete-strength researcher also become better at improving researchers?*

| Lab | Folder | What you get | Course lab |
|---|---|---|---|
| 10.13 | [`step_13_inner_research`](step_13_inner_research/README.md) | An inspectable inner researcher (operator program), its 4-fit trace, and an order-replay that hits UNKNOWN | [10.13](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/04_aide2/step_13_inner_research/README.md) |
| 10.14 | [`step_14_outer_research`](step_14_outer_research/README.md) | An outer rule edits the researcher; parent vs child at 3 fits each; full nested ledger | [10.14](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/04_aide2/step_14_outer_research/README.md) |
| 10.15 | [`step_15_ignition`](step_15_ignition/README.md) | Role swap: R0 and R1 as *improvers* of the same target. **Inconclusive.** | [10.15](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/04_aide2/step_15_ignition/README.md) |
| ext | [`extension_outer_loop`](extension_outer_loop/README.md) | An 8-generation outer loop with held-out transfer and a hand-written "human" baseline | AIDE²'s second-order generalisation test |

```bash
python run_all.py aide2        # ~50 s on a laptop CPU
```

The inner researcher is implemented in [`rsi_concrete/researcher.py`](../../rsi_concrete/researcher.py). A procedure is a program of operator tokens (`D:<model>` drafts, `I:<change>` improves the current best). There is no result cache, so a duplicate proposal wastes a fit.

**Carry forward:** inner traces, the outer comparison and the ignition audit are three different measured objects. A task-search gain cannot answer the role-transfer question.
