# Data card: Concrete Compressive Strength

| Field | Value |
|---|---|
| Source | I-Cheng Yeh, *Concrete Compressive Strength* dataset, UCI Machine Learning Repository (DOI 10.24432/C5PK67) |
| Original paper | I-C. Yeh, "Modeling of strength of high-performance concrete using artificial neural networks", *Cement and Concrete Research* 28(12), 1998 |
| License | CC BY 4.0 (UCI). The file is redistributed here unchanged, with attribution. |
| Copy used | `data/concrete.csv`, the column-renamed CSV mirrored in `stedy/Machine-Learning-with-R-datasets` |
| SHA-256 | `d7d8bd087f832935e902bcb2687667238cac3fe06799677a93ca2f46dce8db02` (checked on every load) |
| Rows | 1030 lab-tested specimens; 427 distinct mix designs (the same recipe is crushed at several ages); 25 exact duplicate rows |

| Column | Unit | Meaning |
|---|---|---|
| cement | kg/m³ | Portland cement (main source of CO₂) |
| slag | kg/m³ | ground granulated blast-furnace slag (cement replacement) |
| ash | kg/m³ | coal fly ash (cement replacement; 464 of 1030 rows contain it) |
| water | kg/m³ | mixing water |
| superplastic | kg/m³ | superplasticizer admixture |
| coarseagg / fineagg | kg/m³ | coarse / fine aggregate |
| age | days | curing age at test (1–365) |
| **strength** | MPa | **target**: compressive strength |

## Why this problem

About 8% of global CO₂ emissions come from cement. Replacing part of the cement with fly ash or slag gives "greener" concrete, but the mix still has to be strong enough. Predicting strength from the recipe is the first step toward designing low-cement mixes. It is also a good testbed for RSI methods:

* **Domain science matters.** Abrams' law (strength falls with the water-to-binder ratio) and roughly logarithmic strength gain with age give falsifiable hypotheses (ScientistTwo).
* **Regimes shift.** Fly-ash mixes behave differently from conventional ones, which makes a genuine "fresh work" test for a replay-selected policy (Dream-RSI).
* **There is a trap.** Repeated mix designs leak information across a row-level split, which gives a real reviewer criticism to answer (ScientistTwo 10.20).
* **It runs on a laptop.** Every fit takes well under a second on a CPU, so whole outer loops of researchers are affordable (AIDE²).

## Task contract (see `rsi_concrete/contract.py`)

| Task | Rows used | Split | Used by |
|---|---|---|---|
| `main` | all 1030 | rows, 60/20/20, seed 2026 → 618 / 206 / **206 sealed** | AIDE² 10.13–10.14, ScientistTwo 10.18–10.19, `final_check.py` |
| research pool | 824 = `main` minus its sealed final rows | – | everything below |
| `conventional` | pool rows with no fly ash | rows 60/20/20 → 276 / 92 / 92 | Dream-RSI history (10.07–10.08) |
| `flyash` | pool rows with fly ash | rows 60/20/20 → 218 / 73 / 73 | Dream-RSI fresh online work (10.09) |
| `main_grouped` | pool | **by mix design** → 500 / 163 / 161 | ScientistTwo review follow-up (10.20), held-out tasks |
| `pool:<seed>` | pool | rows, seeds 101–103 | AIDE² outer-loop development tasks |

The metric is mean absolute error (MPa) on the **selection** partition. Research code cannot score a final partition. `fit_and_score` refuses to, and only `rsi_concrete/sealed.py` reads final targets, and only for a choice that was frozen to a hashed file beforehand.
