# Comparing the three RSI methods without flattening them (course lab 10.37, applied)

A single "RSI" label hides differences in what changes, what feedback is used, what is inherited, how it is evaluated and what it costs. This matrix compares the three source systems with our own bounded experiments on concrete strength. Every local number is a measured output of this repository. Source numbers are *reported* (see `CLAIM-CARDS.md`).

| Question | Dream-RSI (source) | Dream-RSI (ours) | AIDE² (source) | AIDE² (ours) | ScientistTwo (source) | ScientistTwo (ours) |
|---|---|---|---|---|---|---|
| **Mutable object** | exploration policy code | policy params: branch rule, children per expansion, root drafts, early stop | inner research agent's code | inner researcher's operator program (4 tokens = 4 fits) | research artifacts (code, paper) | model recipe and claim scope |
| **What stays fixed** | coding agent, evaluator, models | recipe generator, models, evaluator, replay score (β = 0.10 MPa/fit) | outer agent, benchmarks, budgets | outer proposer, operators, evaluator | the ScientistTwo pipeline | `SCIENTIST-PROCEDURE.md` (hash identical on every edge) |
| **Feedback** | replay over recorded discovery trees | replay over recorded recipe trees, UNKNOWN beyond coverage | budgeted inner scores, private test split | mean selection MAE on 3 development tasks | experiments, automated review | selection MAE, slice errors, agent-generated review |
| **Inheritance** | redeployed policy; new trees join the pool | π0 → π1 (dream 1); dream 2 on 3 simulators confirms π1 | accepted rewrite → next parent | accepted program → next parent (2 accepted in 8 generations) | discovery → new baseline | each retained recipe → next baseline |
| **Evaluation** | held-out discovery tasks | fresh fly-ash task + unseen-mix-design task, each with its own evaluation rows | held-out external benchmarks | 3 held-out tasks never scored by the loop | human baseline methods, auto-review, human study | predeclared thresholds; grouped-split rebuttal; sealed final check |
| **Headline (ours, measured)** | – | π1 reached the **same** retained recipe and evaluation MAE as π0 with **5 instead of 12 fits** on both fresh tasks (−58%) | – | development MAE 5.09 → 3.87; held-out: beats R0 on 3/3 tasks but the hand-written R_human on 0/3; gen 2 transfers worse than gen 1 | – | linear 9.23 → linear+domain 6.03 → boosting 3.53 MPa; 3.84 on unseen mixes; sealed final 3.23 |
| **Cost (ours)** | – | 10.07–10.09: 7 fits + 5 replays. Loop: 12 + 34 online fits; 216 policy replays (54 policies × 1, then × 3 simulators) in ~10 ms | – | 312 fits (~42 s) for the loop, plus 16 fits in 10.13–10.14 and 24 in 10.15 | – | 8 fits + review checks; 0 fits for the lineage |
| **What it does NOT show** | – | that π1 helps on tasks where the best recipe sits deep in the tree; the selector itself never changes | – | ignition: 10.15 was inconclusive, and the outer proposer is fixed | – | a better scientist: no second procedure version was tested |
| **Classification** | inherited revision of an improvement procedure | same, at small scale | inherited revision (Level 1 on Weco's ladder) | same, no ignition | solver improvement under a fixed improver | same |

## Bottlenecks (course lab 10.38, briefly)

* **Dream-RSI:** replay is nearly free (≈0.1 ms per policy), but it is only as good as the coverage of the history. In 10.08, deleting one node flipped the ranking with zero new fits. Online fits remain the real cost and the only source of new evidence.
* **AIDE²:** the outer loop multiplies cost: every candidate researcher × every development task × every inner fit. On this problem 312 fits is cheap. With LLM agents each "fit" becomes hours of compute, so the evaluation budget, not proposal generation, is the bottleneck.
* **ScientistTwo:** the slow step is evidence quality, not proposal speed. Faster idea generation would not have found the leakage problem. The review-then-experiment loop did.
