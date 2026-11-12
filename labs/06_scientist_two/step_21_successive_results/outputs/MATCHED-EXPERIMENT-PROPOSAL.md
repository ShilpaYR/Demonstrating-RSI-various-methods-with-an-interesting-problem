# MATCHED-EXPERIMENT-PROPOSAL.md (UNEXECUTED)

**Question:** is a revised research procedure (v2) a better scientist than v1 (`f97bddfc36e9`)?

* **v2 candidate:** v1 + "run the leakage-aware (mix-design) split from the start, and screen 3 ideas instead of 2"
  - derived from what 10.20 taught us, so it must be tested on fresh problems.
* **Matched start:** both procedures start from the same fresh baseline (`linear/raw`) on a problem neither has seen
  (e.g. a different public materials dataset, or concrete *slump* instead of strength).
* **Matched resources:** identical fit budget (e.g. 8 fits), same evaluator, same seeds; final partition sealed.
* **Outcome:** retained model's error on unseen mix designs + whether the final written claim survives an independent
  review. Repeat over >= 5 problems/seeds and report paired differences with uncertainty.
* **Decision rule (predeclared):** call v2 better only if it wins on the majority of problems with no regression in
  claim validity.
