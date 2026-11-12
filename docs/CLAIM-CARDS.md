# Reading the frontier claims (course labs 10.01–10.02 applied to the three chosen methods)

The course says to study the mechanism before the headline. For each method this card keeps four things apart: the publication facts, the mechanism, the reported result, and any independent verification. Numbers marked *reported* come from the authors or from secondary write-ups; they are **not** reproduced here. The arXiv and Weco pages were not directly reachable from the build environment, so these cards were assembled from search-indexed copies of the papers and from secondary summaries. Read the primary sources before relying on any reported number.

---

## 1. Dream-RSI: *Recursive Self-Improvement through Evolving Worlds*

| Field | Value |
|---|---|
| Source / type | arXiv 2609.14858 (v1, 14 Sep 2026), preprint; project site dream-rsi.com |
| Authors / affiliations | Tong Zheng et al.; University of Maryland, Google, Google DeepMind, University of Virginia |
| What changes (mutable object) | The **exploration policy**: executable code that decides which discovery-tree node to expand, how much to run in parallel, and when to stop. The coding agent, models and evaluator stay fixed. |
| Feedback | Online discovery trees (each node = one attempt + its observation). Each tree is turned into a **replay simulator**. Candidate policies are scored offline ("dreaming") from recorded outcomes. |
| Inheritance | The improved policy is redeployed online. Its new trees join the simulator pool, which closes the loop. |
| Evaluation | 8–9 discovery tasks across algorithm engineering, mathematical optimisation and GPU-kernel engineering, with different Gemini backbones |
| Reported result | Competitive or better discovery quality at much lower discovery cost in several settings. Secondary summaries cite up to ~162× fewer agent calls and >50× budget savings in some settings (*reported*). |
| Key limit (from the mechanism) | Replay returns only *recorded* children. It cannot score branches that were never executed, so a replay winner still needs online confirmation. |
| Independent verification | None found at the time of writing |
| **Our adaptation** | Labs 10.07–10.09 plus `extension_dream_loop`: recipe trees for concrete strength; a replay tool that returns UNKNOWN for missing nodes; online confirmation on fly-ash concrete; a full explore → dream (54 policies) → redeploy → dream loop. It keeps the mechanism, not the scale. |

## 2. AIDE²: *First Evidence of Recursive Self-Improvement* (Weco AI)

| Field | Value |
|---|---|
| Source / type | Weco AI blog report, 14 July 2026 (first-party, not peer-reviewed). A longer arXiv write-up, 2609.26457, followed on 22 Sep 2026. |
| What changes | The **inner research agent's code** (AIDE harness: draft / debug / improve tree search). An **outer** agent rewrites it and keeps only budget-bounded score wins. No weights change. |
| Feedback | Inner-agent scores under fixed budgets, with public/private score splits so the outer loop cannot see the true objective |
| Inheritance | Each accepted rewrite is the agent that the next outer step edits (AIDE₀ → … → AIDE₉₉ over 100 steps in about 8 days) |
| Evaluation | Held-out benchmarks never used in the loop: MLE-Bench Lite, ALE-Bench Lite, WeatherBench 2, plus KernelBench reward-hacking rate |
| Reported result | AIDE₄₇ and AIDE₈₅ beat both AIDE₀ and Weco's two-year human-tuned agent on all three external benchmarks (e.g. MLE-Bench Lite +0.053, p = 0.0024 for AIDE₄₇). Reward hacking fell from 63% to 34%. AIDE₈₅ was *not* uniformly better than AIDE₄₇ (*reported*). |
| Ignition | Weco places AIDE² at **Level 1** ("net positive") on its own 4-level ladder. The "ignition" comparison (is the improved agent a better *improver*?) was not statistically significant. |
| Independent verification | None found. Secondary press calls it narrow and self-reported. |
| **Our adaptation** | Labs 10.13–10.15 plus `extension_outer_loop`: an inner researcher as an operator program; a trace-informed outer researcher; matched budgets; an 8-generation loop with held-out tasks and a hand-written "human" baseline; a separate ignition (role-transfer) test. |

## 3. ScientistTwo: *Pioneering the Human Knowledge Frontier with Autonomous AI*

| Field | Value |
|---|---|
| Source / type | arXiv 2609.19644 (v1, 17 Sep 2026), preprint; project site scientist-two.github.io |
| Authors / affiliations | Jaehyun Nam, Jinsung Yoon, Yanzhou Pan, Yubo Wang, Rui Meng, Parthasarathy Ranganathan, Tomas Pfister; Google Cloud AI Research and University of Waterloo |
| What changes | **Research artifacts** (code and paper) for a given research problem, through dependent stages: limitation analysis → idea generation → subset-first experiments → ablations → paper writing → review → rebuttal through supplementary experiments. Prior discoveries can become new baselines. |
| Feedback | Experiment results, automated review, integrity checks (inherited from ScientistOne's chain-of-evidence audit) |
| Evaluation | 107 problems derived from published ICLR/ICML/NeurIPS papers, compared with the human method; automated review scores of generated papers; a separate human manuscript study |
| Reported result | Beat the human baseline on 86 of 107 problems (≈80%). Secondary reports cite a ≈25% mean relative improvement and roughly US$3.8k and 2.5 days per problem (*reported*). |
| Key limit | The evaluations assess **outputs** from a fixed research system. They do not show that the research procedure itself was revised and became a better scientist. Automated review is not conference acceptance. |
| Independent verification | None found. Critiques circulating shortly after release were themselves AI-generated. |
| **Our adaptation** | Labs 10.18–10.21: Abrams'-law hypothesis → screening and ablation → agent review that finds mix-design leakage → grouped-split rebuttal → lineage audit with procedure hashes |

---

## 10.01: Classify the three mechanisms in our own experiments (a framework, not a ladder)

The categories come from the course's `audit-rsi-claim` skill. They are overlapping dimensions, not ranks.

| Our experiment | Changed object | Classification | Is the improver itself revised? |
|---|---|---|---|
| Dream-RSI loop (`extension_dream_loop`) | exploration policy (code parameters) | **inherited revision to an improvement procedure**: π1 is selected by replay, deployed, and its trees feed the next dream | Yes, at the meta-exploration layer. The selector rule (replay score) stays fixed. |
| AIDE² outer loop (`extension_outer_loop`) | inner researcher program | **inherited revision to an improvement procedure** (the inner researcher improves task solutions; each accepted program is the next parent) | The inner improver is revised. The **outer** proposer is fixed, so there is no ignition. |
| ScientistTwo lineage (10.18–10.21) | task artifacts (recipes) and claim scope | **solver improvement under a fixed improver** plus retained context | No. The procedure hash is identical on every edge. |

## 10.02: Claim card (announcement → evidence)

| Step | Dream-RSI | AIDE² | ScientistTwo |
|---|---|---|---|
| Announcement | HF "paper of the day", project site | Blog post and CEO thread, "first experimental evidence of RSI" | arXiv, Google Research social posts (COLM demo, Oct 2026) |
| Preprint / report | arXiv 2609.14858 | Blog (Jul); arXiv 2609.26457 (Sep) | arXiv 2609.19644 |
| Methods available | Paper describes the replay and score definitions | Blog plus open `weco` CLI (Apache-2.0); full agent lineage described | Paper and project page; pipeline described stage by stage |
| Benchmark entry / reproduction | No independent reproduction found | No independent reproduction found | No independent reproduction found |
| **What the evidence supports** | Replay can rank exploration policies cheaply *within recorded coverage*, with reported cost savings | One outer/inner system produced inner agents that transferred to held-out benchmarks (Level 1). Ignition is not established. | A fixed multi-stage research system produced improved artifacts on most of 107 problems. A self-improving scientist is not established. |

Sources (accessed 11 Nov 2026): arXiv abs/pdf pages for 2609.14858 and 2609.19644 via search index; huggingface.co/papers/2609.14858; hyper.ai and emergentmind summaries of Dream-RSI; weco.ai/blog/first-evidence-of-recursive-self-improvement (via ai-tldr.dev, noqta.tn, fourweekmba.com, diariobitcoin.com summaries); alphaxiv.org/abs/2609.26457; alphaxiv.org/abs/2609.19644; scientist-two.github.io (via secondary reports).
