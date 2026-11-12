# YouTube video scripts (one video per part)

The assignment asks for "a youtube video for each part" with a full code walkthrough of all the codelabs, **showing the code executing**. Record three required videos (one per RSI method). Video 0 is optional, but the problem intro must appear somewhere (it is folded into the start of Video 1).

## Before you record (one-time setup, ~5 minutes)

```bash
git clone https://github.com/ShilpaYR/Demonstrating-RSI-various-methods-with-an-interesting-problem.git
cd Demonstrating-RSI-various-methods-with-an-interesting-problem
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q tests                               # should print "13 passed"
```

**Apps to have open:**
1. **VS Code** (or any editor) with the repo open, so you can show the `run.py` files and `rsi_concrete/`.
2. **A terminal** inside VS Code, so you can run each lab live.
3. **Jupyter** (`pip install notebook` then `jupyter notebook notebooks/`), optional. The executed notebooks are a backup view if a terminal run is too fast to follow.
4. **Screen recorder:** OBS Studio (free), Loom, or Zoom "record to computer". Use 1080p, enlarge the terminal font, and turn off notifications.
5. A browser tab with the repo on GitHub, for the closing shot.

**Tip:** each lab prints a short log in about 1–3 seconds. Pause after each run and scroll through the printed table while you explain it, then open the `outputs/` folder and show 1–2 files (the PNG and `RESULTS.md`).

**Upload:** YouTube → *Unlisted* (or Public) → paste the three links into the "Videos" table in `README.md` and push.

---

## Video 1 – Dream-RSI (target 12–14 min)

| Time | On screen | What to say (talking points) |
|---|---|---|
| 0:00 | README top | "I'm demonstrating three 2026 recursive-self-improvement methods (Dream-RSI, AIDE² and ScientistTwo) by implementing Section 10 of the course's RSI codelabs on one problem: designing greener, low-cement concrete." |
| 0:45 | `data/DATA-CARD.md` | Cement causes about 8% of CO₂ emissions. Fly ash and slag can replace cement. The task is predicting compressive strength from the recipe: UCI data, 1030 specimens, 427 mix designs. |
| 1:45 | `rsi_concrete/contract.py` | The fixed contract: data hash, the four tasks, and the **sealed final partition**. Show `research_pool()`: no lab ever touches the sealed rows. Show `fit_and_score` refusing `eval_partition="final"`. |
| 3:00 | `labs/02_dream_rsi/README.md` | Dream-RSI in one sentence: record discovery trees, turn them into replay simulators, dream many policies offline, redeploy the best online. |
| 3:30 | **Run** `python labs/02_dream_rsi/step_07_discovery_tree/run.py` | Walk through `run.py`: PREDICTION is written first; `Budget(3)`; A = median; `actor_propose_children` writes BRANCH-DECISION.md; B and C are fitted; D is proposed but not fitted. Open `outputs/tree.png`: "D is UNKNOWN, never a borrowed score." |
| 5:30 | **Run** `…/step_08_replay/run.py` | Show the `ReplayTool.run` code: it reveals only executed nodes whose parent has been revealed. P1 wins replay (5.513 vs 5.638). The A → C → D query returns UNKNOWN. **Key moment:** remove C from a copy and the winner flips to P0, with zero new fits. |
| 7:30 | **Run** `…/step_09_online/run.py` | Fresh work: fly-ash concrete with zero row overlap. Policies and choices are frozen before evaluation. **The replay winner lost online:** P0 4.48 vs P1 5.07. Explain why (w/b counts fly ash as binder). My prediction was wrong, and the repo keeps it. Show FULL-LEDGER. |
| 9:30 | **Run** `…/extension_dream_loop/run.py` | The full loop. `run_policy` is the *same* code online and in replay. 54 policies are dreamed in ~3 ms. π1 = breadth-first, 1 child, stop after 2. **Online on two fresh tasks: the same recipe and MAE with 5 instead of 12 fits (−58%).** |
| 12:00 | ext README "Honest limits" | Coverage misses, β is a design choice, the best recipe was shallow. "This preserves the mechanism, not the paper's scale." |
| 13:00 | close | Point to `docs/CLAIM-CARDS.md` for what the paper itself reports. |

## Video 2 – AIDE² (target 11–13 min)

| Time | On screen | What to say |
|---|---|---|
| 0:00 | `labs/04_aide2/README.md` | AIDE²: an outer agent rewrites an inner research agent, keeps budget-bounded wins, and checks held-out transfer. It reached "Level 1". Ignition was not established. |
| 1:00 | `rsi_concrete/researcher.py` | The inner researcher is a program of operator tokens. Show `propose()`: D = draft, I = improve the current best. No cache, so duplicates waste fits. |
| 2:30 | **Run** `…/step_13_inner_research/run.py` | INNER-RESEARCHER.md is frozen first. Trace: 14.82 → 9.23 → 6.09 → **5.23** (tree/domain). Try one change: the reordered replay hits **UNKNOWN** at linear/domain. |
| 4:30 | **Run** `…/step_14_outer_research/run.py` | Show `outer_propose`: it removes the superseded `D:linear`. Matched 3 fits: R0 6.09 vs **R1 5.23**. **16 fits** in total behind the comparison. Double-budget illustration (3.53) and why it's unfair. Caveat: exposed data. |
| 7:00 | **Run** `…/step_15_ignition/run.py` | A different question: is R1 a better *improver*? The plan is frozen; `project_edit`; fixtures tie 1–1; held-out favours R1 3/3. **Predeclared verdict: INCONCLUSIVE**, which mirrors Weco. |
| 9:00 | **Run** `…/extension_outer_loop/run.py` (≈45 s; talk over it) | Dev tasks vs held-out tasks; `outer_proposals`. Gen 1 swaps the tree for a forest; gen 2 adds boosting. Held-out: both beat R0 3/3, **but gen 2 overfits** (worse than gen 1), and the **hand-written R_human wins**, because the fixed outer agent never edits step 1. "That blind spot is exactly why an improvable *outer* agent, i.e. ignition, matters." |
| 12:00 | close | `docs/COMPARISON.md` AIDE² columns. |

## Video 3 – ScientistTwo, plus the final check and payoff (target 12–14 min)

| Time | On screen | What to say |
|---|---|---|
| 0:00 | `labs/06_scientist_two/README.md` | ScientistTwo turns research into dependent stages: limitation → hypothesis → subset-first experiments → ablation → review → rebuttal. It reports 86/107 problems improved. |
| 1:00 | **Run** `…/step_18_hypothesis/run.py` | Baseline slices: early-age error is 10.8 MPa. HYPOTHESIS.md is frozen *between* fits (show the file): Abrams' law plus log(age), a 10% threshold, and a rejection rule. Result: **−34.7%**; early-age error drops to 4.6. Read the conditional claim aloud. |
| 3:30 | **Run** `…/step_19_screen_ablate/run.py` | Screen on 30% of the data: boosting 4.55 vs polynomial 5.65. Confirm at 100%: **3.53**, and the ablation reproduces 6.027 exactly. Only the selected idea was confirmed. |
| 5:30 | **Run** `…/step_20_review_rebuttal/run.py` | Open REVIEW.md (labelled agent-generated). **72% of selection rows share a recipe with training.** Predeclared 2-fit follow-up on a mix-design split: boosting 3.84 vs linear 5.97. The claim holds comparatively, and the absolute number was about 9% optimistic. Read the revised claim from RESPONSE.md. |
| 8:00 | **Run** `…/step_21_successive_results/run.py` | Lineage with the **same procedure hash** on every edge: better artifacts, same scientist. CLAIM-AUDIT.md on both our work and the paper. |
| 9:30 | **Run** `python final_check.py` | The sealed final check is run once: boosting **3.23 MPa**, linear baseline 7.70. Explain the hash-gated `sealed.py`. |
| 10:30 | **Run** `python apps/green_mix_designer.py` | Payoff: 40 MPa mixes using about 195 kg/m³ of cement instead of the 322 median, ≈100 kg CO₂/m³ less. *Screening aid, not engineering advice.* |
| 11:30 | `docs/COMPARISON.md` | Three methods, three different mutable objects: policy, researcher, artifacts. Only the first two revise an improver, and none show ignition. |
| 12:30 | close | "All code was written with AI coding assistance; I've walked through every lab and its evidence." |

## Optional Video 0 – Overview (3–4 min)

Run `python run_all.py` (about 70 s) while scrolling the README results table, then `python -m pytest -q tests`.
