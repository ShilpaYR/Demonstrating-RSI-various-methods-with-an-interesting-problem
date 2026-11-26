[README.md](https://github.com/user-attachments/files/35448265/README.md)
# Demonstrating RSI Methods on an Interesting Problem: Greener Concrete

[![Watch the demo](https://img.youtube.com/vi/kdYig_Az7NE/maxresdefault.jpg)](https://youtu.be/kdYig_Az7NE)

**▶ Video demo: [https://youtu.be/kdYig_Az7NE](https://youtu.be/kdYig_Az7NE)** · all three methods + final check, with every lab run live (≈10 min)

**Assignment 5, RSI lecture.** This repo progressively implements the **Section 10 "Research Studio" codelabs** of the [RSI course map](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/COURSE-MAP.md#theme-10). It uses three state-of-the-art 2026 recursive-self-improvement methods on one problem of my own choosing:

| # | Method | Source | Course labs implemented | What is recursively improved |
|---|---|---|---|---|
| 1 | **Dream-RSI** | arXiv 2609.14858 (Sep 2026) | 10.07, 10.08, 10.09, plus the full dream loop | the **exploration policy** (via replay "dreaming") |
| 2 | **AIDE²** | Weco AI report (Jul 2026) | 10.13, 10.14, 10.15, plus an 8-generation outer loop | the **inner ML researcher** (rewritten by an outer researcher) |
| 3 | **ScientistTwo** | arXiv 2609.19644 (Sep 2026) | 10.18, 10.19, 10.20, 10.21 | **research artifacts** through hypothesis → experiment → review → rebuttal |

> **Note on the course link.** The assignment links `rsi/COURSE-MAP.md` on the course repo's `main` branch. That path was later removed from `main` by a revamp. The October version with Section 10 (Dream-RSI, AIDE², ScientistTwo) is preserved on the [`backup-before-october-2026-revamp`](https://github.com/dlmastery/simple-coding-harness/tree/backup-before-october-2026-revamp/rsi) branch, and every lab link below points there.

**Author:** [Shilpa Y R (@ShilpaYR)](https://github.com/ShilpaYR) · Repository: [ShilpaYR/Demonstrating-RSI-various-methods-with-an-interesting-problem](https://github.com/ShilpaYR/Demonstrating-RSI-various-methods-with-an-interesting-problem)

## The problem: can we predict strength well enough to use less cement?

Cement production causes about **8% of global CO₂ emissions**. Concrete can be made "greener" by replacing part of the cement with industrial by-products such as **fly ash** and **blast-furnace slag**, but only if the mix is still strong enough. This repo predicts **concrete compressive strength (MPa)** from the mix recipe and curing age using the public UCI dataset (1030 lab-crushed specimens, 427 mix designs; see the [data card](data/DATA-CARD.md)). It then uses the best model to screen **lower-cement mixes**.

The problem gives each RSI method something real to work with:
- **Materials science gives falsifiable hypotheses:** Abrams' law (water/binder ratio) and log-age strength gain.
- **Material regimes shift:** a policy chosen on conventional concrete is tested on fly-ash concrete.
- **There is a real methodological trap:** the same recipe is tested at several ages, which leaks information across a row split.
- **Everything runs on a laptop CPU in about 70 seconds.**

## Results at a glance (all measured by the code in this repo)

| Method | Headline finding | Honest caveat |
|---|---|---|
| **Dream-RSI** | Replay chose the tree-first policy P1, but **P1 lost online** on fresh fly-ash concrete (4.48 vs 5.07 MPa). Deleting one node from the history flipped the replay ranking with **zero new fits**. In the full loop, the dreamed policy π1 matched the baseline's quality on two fresh tasks with **5 instead of 12 fits (−58%)**. | The best recipe was shallow in the tree, and replay can only rank what was recorded. |
| **AIDE²** | The outer loop improved the inner researcher (dev MAE 5.09 → 3.87). Every accepted generation **beat R0 on 3/3 held-out tasks**. | Gen 2 overfit (worse held-out than gen 1). The hand-written "human" researcher still won. The ignition test (10.15) was **inconclusive**. |
| **ScientistTwo** | The Abrams'-law hypothesis was **supported (−34.7% MAE)**. Boosting was confirmed (+41% vs ablation). The agent review found **72% mix-design leakage**, and the grouped-split rebuttal **narrowed the claim** (3.53 → 3.84 MPa on unseen mixes). | Better *artifacts* came from one *unchanged* procedure: the same hash on every edge. |
| **Sealed final check** | Boosting + domain features: **3.23 MPa** MAE (linear baseline 7.70) | A row-level split ("new ages of known mixes") |
| **Payoff** | Candidate 40 MPa mixes with about **195 kg/m³ of cement vs the 322 median** (≈100 kg CO₂/m³ less) | A screening aid only, not engineering advice |

## Video demo

**[▶ Watch on YouTube](https://youtu.be/kdYig_Az7NE)**: one walkthrough covering every part, with each lab's `run.py` executed live.

| Part | Topic | What is shown running |
|---|---|---|
| Intro | Problem + contract | `data/DATA-CARD.md`, `rsi_concrete/contract.py` (sealed final partition) |
| 1 | Dream-RSI (10.07–10.09 + dream loop) | `python run_all.py dream` |
| 2 | AIDE² (10.13–10.15 + 8-generation outer loop) | `python run_all.py aide2` |
| 3 | ScientistTwo (10.18–10.21) | `python run_all.py scientist2` |
| Payoff | Sealed final check + green-mix designer | `python run_all.py final` |

The recording script is in [`video/VIDEO-SCRIPTS.md`](video/VIDEO-SCRIPTS.md).

## Quick start

```bash
git clone https://github.com/ShilpaYR/Demonstrating-RSI-various-methods-with-an-interesting-problem.git
cd Demonstrating-RSI-various-methods-with-an-interesting-problem
pip install -r requirements.txt
python run_all.py                 # all 12 lab scripts + final check + demo (~70 s)
python -m pytest -q tests         # 13 tests of the contract and evidence boundaries
python run_all.py dream           # or: aide2 | scientist2 | final
```

Every lab can also be run on its own (`python labs/<group>/<step>/run.py`). Executed walkthrough notebooks are in [`notebooks/`](notebooks/) and can be rebuilt with `python tools/build_notebooks.py`.

## Repository map

```
data/                      concrete.csv (hash-locked) + DATA-CARD.md
rsi_concrete/              shared library
  contract.py              tasks, splits, sealed final partition, research pool
  recipes.py               model families, feature groups (Abrams' law), fit_and_score, Budget
  researcher.py            AIDE² inner researcher (operator programs) + replay over known outcomes
  ledger.py / sealed.py    cost ledger, freeze-before-run hashes, hash-gated final evaluation
  plots.py                 discovery-tree and bar/line plots
labs/02_dream_rsi/         Part 1: step_07, step_08, step_09, extension_dream_loop
labs/04_aide2/             Part 2: step_13, step_14, step_15, extension_outer_loop
labs/06_scientist_two/     Part 3: step_18, step_19, step_20, step_21
   each lab: run.py · README.md (walkthrough, results, quiz answers) · LAB-NOTE.md · outputs/
docs/CLAIM-CARDS.md        labs 10.01–10.02 applied: what each paper claims vs. what evidence supports
docs/COMPARISON.md         lab 10.37 applied: the three methods compared side by side
final_check.py             the single sealed check on the main task's final partition
apps/green_mix_designer.py payoff demo: low-cement mix screening
notebooks/                 executed walkthrough notebooks (one per video part, plus the contract)
video/VIDEO-SCRIPTS.md     recording scripts
tests/                     pytest checks of the contract and the evidence boundaries
```

## Assignment checklist

| Requirement (from the assignment) | Where it is satisfied |
|---|---|
| "Progressively implement codelabs for section 10" | 10 codelabs in course order (10.07–10.09, 10.13–10.15, 10.18–10.21), each building on the previous lab's frozen outputs, plus 10.01/10.02 ([claim cards](docs/CLAIM-CARDS.md)) and 10.37/10.38 ([comparison](docs/COMPARISON.md)) |
| "Pick a unique problem area where you will demonstrate RSI" | Greener, low-cement concrete strength prediction ([data card](data/DATA-CARD.md)) instead of the course's bike-demand example |
| "Demonstrate three state-of-the-art RSI methods, like dream-rsi, aide2, scientist2" | Exactly those three. Each also has an extension that closes its full loop (Dream-RSI, AIDE²). |
| "Full code walkthrough of all the codelabs … showing execution of the code" | Each lab README has a step-by-step *Code walkthrough*. Executed notebooks are in `notebooks/`. The video scripts show each `run.py` executing live. |
| "Explain the codelabs step by step" | Lab READMEs (walkthrough, measured results, acceptance checks, try-one-change, quiz answers) + `LAB-NOTE.md` (prediction → observation → explanation → limit) |
| "All deliverables in github repo with a youtube video for each part" | This repo + [video walkthrough](https://youtu.be/kdYig_Az7NE) covering all three parts |
| "You can use AI coding … but explain step by step, recording video is a must" | See *AI assistance* below; the [video](https://youtu.be/kdYig_Az7NE) covers the explanation |

**Course rules followed in every lab:**
- A prediction is written to a file before execution.
- Hard fit budgets are enforced in code (`Budget`).
- Plans, policies and choices are frozen with hashes before they are tested.
- Unexecuted outcomes stay **UNKNOWN**.
- Failed and rejected attempts are kept.
- Costs are ledgered: proposal, fit, replay and check, with LLM cost marked unknown.
- The final partition is sealed (`sealed.py`).
- Every reported score is recomputed from its saved predictions.

## Honesty and limits

These are **laptop adaptations that preserve each method's mechanism, not its scale or headline results**. The research procedures here are small executable rules, not LLM agents. All numbers come from one dataset, mostly one seed. Several labs (10.14 especially) use exposed data, and each says so. Reported paper numbers in `docs/` come from preprints and secondary summaries and are not reproduced here.

## AI assistance

The code and documents were produced with an AI coding assistant, as the assignment allows. The predictions in `outputs/PREDICTION.md` and `LAB-NOTE.md` were written by the assistant *before* each run; one of them (10.09) turned out wrong and is kept that way. The explanation by the author (@ShilpaYR) is in the [recorded video](https://youtu.be/kdYig_Az7NE).

## Sources

- Course: [RSI course map, Section 10](https://github.com/dlmastery/simple-coding-harness/blob/backup-before-october-2026-revamp/rsi/COURSE-MAP.md#theme-10) · [Research studio](https://github.com/dlmastery/simple-coding-harness/tree/backup-before-october-2026-revamp/rsi/10_research_studio)
- Dream-RSI: [arXiv 2609.14858](https://arxiv.org/abs/2609.14858) · [dream-rsi.com](https://www.dream-rsi.com/)
- AIDE²: [Weco AI report](https://www.weco.ai/blog/first-evidence-of-recursive-self-improvement) · [arXiv 2609.26457](https://arxiv.org/abs/2609.26457)
- ScientistTwo: [arXiv 2609.19644](https://arxiv.org/abs/2609.19644) · [scientist-two.github.io](https://scientist-two.github.io/)
- Data: I-C. Yeh, *Concrete Compressive Strength*, UCI ML Repository, [doi:10.24432/C5PK67](https://doi.org/10.24432/C5PK67) (CC BY 4.0)
