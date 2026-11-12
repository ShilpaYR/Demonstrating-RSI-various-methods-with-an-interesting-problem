# Part 1 · Dream-RSI: history, replay, and new evidence (course labs 10.07–10.09)

**Source method:** Dream-RSI, arXiv 2609.14858 (14 Sep 2026). An exploration policy drives a fixed discovery agent. Each recorded discovery tree becomes a *replay simulator*. Many candidate policies are "dreamed" offline against those simulators, and the best one is redeployed online.

**Our question:** *What can a saved history of concrete-mix model attempts answer without running another experiment, and does a policy chosen in replay still win on fresh work (greener fly-ash concrete)?*

| Lab | Folder | What you get | Course lab |
|---|---|---|---|
| 10.07 | [`step_07_discovery_tree`](step_07_discovery_tree/README.md) | 3-fit discovery tree on conventional concrete; unexecuted D stays UNKNOWN | [10.07](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/02_dream_rsi/step_07_discovery_tree/README.md) |
| 10.08 | [`step_08_replay`](step_08_replay/README.md) | Read-only replay tool; P0 vs P1; unsupported query; coverage copy flips the ranking | [10.08](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/02_dream_rsi/step_08_replay/README.md) |
| 10.09 | [`step_09_online`](step_09_online/README.md) | Frozen policies on fresh fly-ash concrete. **The replay winner lost online.** | [10.09](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/02_dream_rsi/step_09_online/README.md) |
| ext | [`extension_dream_loop`](extension_dream_loop/README.md) | The full loop: online → 54-policy dream → redeploy → dream again. **Same quality with 58% fewer fits.** | "Carry forward" extension |

```bash
python run_all.py dream        # ~10 s on a laptop CPU
```

**Carry forward:** keep separate records for history collection (10.07), replay selection (10.08) and online confirmation (10.09), including their costs. A successful replay is no evidence for a branch that was never visited.
