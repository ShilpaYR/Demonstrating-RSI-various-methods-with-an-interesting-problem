# CLAIM-AUDIT.md (audit-rsi-claim checklist)

## Local lineage (10.18 -> 10.20)
* **What changed:** task artifacts (recipes) and the claim's scope. **What stayed fixed:** the research procedure
  (hash `f97bddfc36e9`), data, evaluator, operators. **Feedback:** selection MAE + an agent-generated review.
  **What persists:** each retained result becomes the next baseline. **Who promotes:** predeclared numeric rules.
* **Mechanism class:** *solver improvement under a fixed improver* (successive better artifacts), plus retained
  context in the author. **Not** an inherited revision of the improvement procedure.
* **Supported claim:** a fixed hypothesis-driven procedure produced successively better concrete-strength predictors
  (MAE 9.23 -> 6.03 -> 3.53 on the row split; 3.84 on unseen mixes).
* **Missing evidence for "a better scientist":** no second procedure version, so no matched comparison of research
  processes. **Counterexample:** a random-search loop over the same recipes could produce the same lineage of
  improving artifacts without any scientific reasoning improving.
* **Smallest next experiment:** see `MATCHED-EXPERIMENT-PROPOSAL.md`.

## The paper (ScientistTwo, arXiv 2609.19644, 17 Sep 2026; Google Cloud AI Research & Univ. of Waterloo)
* **What its evaluations assess:** the *outputs* - improved methods/papers on 107 research problems derived from
  published ICLR/ICML/NeurIPS work, scored against the human baseline method, plus automated review scores of the
  generated papers and a separate human manuscript study (as summarised in secondary sources we could reach; the
  arXiv page itself was not reachable from this environment, so section-level details are not quoted).
* **Classification:** improved scientific *artifacts* produced by a (fixed) multi-stage research system, including
  the paper's "own discovery becomes the new baseline" lineage. That is the same class as our local lineage.
* **Not shown by those evaluations:** that the ScientistTwo procedure itself was revised and the revision made it a
  better researcher. Automated review scores are not conference acceptance.
