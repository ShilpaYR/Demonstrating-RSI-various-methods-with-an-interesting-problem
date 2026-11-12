# Part 3 · ScientistTwo: hypotheses, experiments, and review (course labs 10.18–10.21)

**Source method:** ScientistTwo (arXiv 2609.19644, 17 Sep 2026, Google Cloud AI Research and University of Waterloo). Autonomous research runs as dependent stages: limitation analysis → idea generation → subset-first experiments → ablations → writing → review → rebuttal through supplementary experiments. A discovery can become the next baseline.

**Our question:** *What turns "a better concrete-strength model" into evidence that another researcher can assess?*

| Lab | Folder | What you get | Course lab |
|---|---|---|---|
| 10.18 | [`step_18_hypothesis`](step_18_hypothesis/README.md) | Abrams'-law hypothesis frozen before the test: **−34.7% MAE, supported** | [10.18](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/06_scientist_two/step_18_hypothesis/README.md) |
| 10.19 | [`step_19_screen_ablate`](step_19_screen_ablate/README.md) | 30% data screen of 2 ideas → boosting confirmed (+41% vs ablation) | [10.19](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/06_scientist_two/step_19_screen_ablate/README.md) |
| 10.20 | [`step_20_review_rebuttal`](step_20_review_rebuttal/README.md) | The agent review finds **72% mix-design leakage**; a grouped-split rebuttal narrows the claim | [10.20](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/06_scientist_two/step_20_review_rebuttal/README.md) |
| 10.21 | [`step_21_successive_results`](step_21_successive_results/README.md) | Discovery lineage with an identical procedure hash; claim audit; matched-experiment proposal | [10.21](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/10_research_studio/06_scientist_two/step_21_successive_results/README.md) |

```bash
python run_all.py scientist2     # ~7 s
```

**Carry forward:** the hypothesis, screening and ablation records, the response, and the lineage. Each conclusion names its measured object and stays open to a negative result.
