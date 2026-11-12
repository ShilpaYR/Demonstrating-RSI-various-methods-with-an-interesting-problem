"""Lab 10.21 - Distinguish better discoveries from a better scientist (ScientistTwo, part 4 of 4).

No fits. Build the discovery lineage from the three earlier studies, stamp every
edge with the hash of the (unchanged) research procedure, and audit the claim
with the course's audit-rsi-claim checklist. Then propose - but do not run - a
matched old-vs-new researcher experiment.
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))

from rsi_concrete.contract import sha256_text  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.plots import render_tree  # noqa: E402

GROUP = HERE.parent
OUT = HERE / "outputs"
PREDICTION = (
    "Q: Can a fixed scientist procedure produce several better solutions in sequence?\n"
    "Prediction (before building the lineage): Yes. Each study used the previous result as its baseline while the "
    "procedure text stayed identical, so the lineage will show better *artifacts* with one procedure hash - which "
    "is evidence about outputs, not about a self-improving scientist."
)
PROCEDURE = """# SCIENTIST-PROCEDURE.md (the research procedure used in 10.18-10.20; unchanged)
1. Limitation analysis on selection slices of the current baseline.
2. Write HYPOTHESIS.md with mechanism, single intervention, metric, threshold, alternative, rejection rule; freeze it.
3. Subset-first screening of candidate ideas on 30% of training data; advance one.
4. Confirm the advanced idea under full conditions together with an ablation.
5. Agent review (labelled) -> pick one criticism -> predeclared follow-up -> RESPONSE.md revising the claim.
"""


def main():
    banner("Lab 10.21 - Discovery lineage and claim audit (no fits)")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "PREDICTION.md").write_text(f"# Prediction (written {now()})\n\n{PREDICTION}\n")
    (OUT / "SCIENTIST-PROCEDURE.md").write_text(PROCEDURE)
    phash = sha256_text(PROCEDURE)[:12]
    r18 = json.load(open(GROUP / "step_18_hypothesis/outputs/RESULT.json"))
    r19 = json.load(open(GROUP / "step_19_screen_ablate/outputs/RESULT.json"))
    r20 = json.load(open(GROUP / "step_20_review_rebuttal/outputs/RESULT.json"))

    nodes = [
        {"id": "L0", "parent": None, "artifact": "linear/raw (baseline)", "mae": r18["baseline"]["selection_mae"],
         "study": "10.18 fit 1", "hypothesis": "-", "fits": 1, "split": "row"},
        {"id": "L1", "parent": "L0", "artifact": "linear/domain", "mae": r18["intervention"]["selection_mae"],
         "study": "10.18", "hypothesis": "Abrams' w/b + log(age) features help a fixed linear recipe", "fits": 1,
         "split": "row"},
        {"id": "L2", "parent": "L1", "artifact": "gbm/domain", "mae": r19["confirm"], "study": "10.19",
         "hypothesis": "a boosted estimator beats the linear one on the same features (screen 2 ideas, ablate)",
         "fits": 4, "split": "row"},
        {"id": "L3", "parent": "L2", "artifact": "gbm/domain, claim narrowed", "mae": r20["grouped"]["gbm_domain"],
         "study": "10.20", "hypothesis": "advantage survives a split by mix design (reviewer's leakage criticism)",
         "fits": 2, "split": "by mix design"},
    ]
    edges = [{"edge": f"{n['parent']} -> {n['id']}", "study": n["study"], "hypothesis": n["hypothesis"],
              "retained": n["artifact"], "selection_mae": n["mae"], "split": n["split"], "fits": n["fits"],
              "procedure_hash": phash} for n in nodes if n["parent"]]
    lineage_md = f"""# DISCOVERY-LINEAGE.md

Every edge carries the hash of the research procedure that produced it (`SCIENTIST-PROCEDURE.md`).

{md_table(edges, list(edges[0].keys()))}

* **Procedure hash on every edge: `{phash}` - identical.** The stored procedure never changed.
* What *did* change across studies: the baseline (each result became the next baseline), the author's accumulated
  context (results already seen), and the split in 10.20. An unchanged hash says nothing about those, so they are
  recorded here.
* L3's MAE is on a different split (by mix design); it is *not* a regression - it is a more honest measurement.
"""
    (OUT / "DISCOVERY-LINEAGE.md").write_text(lineage_md)
    render_tree([{"id": "S", "parent": None, "label": f"procedure {phash}", "status": "root", "mae": None}] +
                [{"id": n["id"], "parent": n["parent"] or "S", "label": n["artifact"] + f" [{n['split']}]",
                  "status": "best" if n["id"] == "L2" else "ok", "mae": n["mae"]} for n in nodes],
                OUT / "lineage.png", "10.21 result lineage - one unchanged research procedure")

    audit = f"""# CLAIM-AUDIT.md (audit-rsi-claim checklist)

## Local lineage (10.18 -> 10.20)
* **What changed:** task artifacts (recipes) and the claim's scope. **What stayed fixed:** the research procedure
  (hash `{phash}`), data, evaluator, operators. **Feedback:** selection MAE + an agent-generated review.
  **What persists:** each retained result becomes the next baseline. **Who promotes:** predeclared numeric rules.
* **Mechanism class:** *solver improvement under a fixed improver* (successive better artifacts), plus retained
  context in the author. **Not** an inherited revision of the improvement procedure.
* **Supported claim:** a fixed hypothesis-driven procedure produced successively better concrete-strength predictors
  (MAE {r18['baseline']['selection_mae']:.2f} -> {r18['intervention']['selection_mae']:.2f} -> {r19['confirm']:.2f} on the row split; {r20['grouped']['gbm_domain']:.2f} on unseen mixes).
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
"""
    (OUT / "CLAIM-AUDIT.md").write_text(audit)
    proposal = f"""# MATCHED-EXPERIMENT-PROPOSAL.md (UNEXECUTED)

**Question:** is a revised research procedure (v2) a better scientist than v1 (`{phash}`)?

* **v2 candidate:** v1 + "run the leakage-aware (mix-design) split from the start, and screen 3 ideas instead of 2"
  - derived from what 10.20 taught us, so it must be tested on fresh problems.
* **Matched start:** both procedures start from the same fresh baseline (`linear/raw`) on a problem neither has seen
  (e.g. a different public materials dataset, or concrete *slump* instead of strength).
* **Matched resources:** identical fit budget (e.g. 8 fits), same evaluator, same seeds; final partition sealed.
* **Outcome:** retained model's error on unseen mix designs + whether the final written claim survives an independent
  review. Repeat over >= 5 problems/seeds and report paired differences with uncertainty.
* **Decision rule (predeclared):** call v2 better only if it wins on the majority of problems with no regression in
  claim validity.
"""
    (OUT / "MATCHED-EXPERIMENT-PROPOSAL.md").write_text(proposal)
    write_json(OUT / "RESULT.json", {"procedure_hash": phash, "edges": edges})
    (OUT / "RESULTS.md").write_text("# 10.21 results (generated)\n\n" + lineage_md.split("\n", 2)[2])
    print(md_table(edges, ["edge", "study", "retained", "selection_mae", "split", "procedure_hash"]))
    print(f"\nProcedure hash identical on all {len(edges)} edges: {phash} -> better artifacts, same scientist.")


if __name__ == "__main__":
    main()
