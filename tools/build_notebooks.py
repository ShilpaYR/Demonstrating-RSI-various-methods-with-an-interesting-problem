"""Generate and execute the walkthrough notebooks (one per video part).

    python tools/build_notebooks.py          # writes + executes notebooks/*.ipynb
"""
import sys
from pathlib import Path

import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"

SETUP = """import os, sys, inspect, json
os.chdir(REPO_ROOT)
sys.path.insert(0, REPO_ROOT)
import pandas as pd
from IPython.display import Image, Markdown, display
def show_md(path): display(Markdown(open(path).read()))
def show_src(obj): print(inspect.getsource(obj))"""


def md(t):
    return nbf.v4.new_markdown_cell(t)


def code(t):
    return nbf.v4.new_code_cell(t)


def lab(folder, title, explain, extra=()):
    cells = [md(f"## {title}\n\n{explain}"), code(f"%run {folder}/run.py")]
    cells += [code(e) for e in extra]
    cells.append(code(f"show_md('{folder}/outputs/RESULTS.md')"))
    return cells


def nb_overview():
    return [
        md("# Part 0 - The problem and the fixed contract\n\n**Problem:** predict concrete compressive strength "
           "(MPa) from the mix recipe, so engineers can design *greener, lower-cement* concrete. Every lab shares "
           "the contract below. The sealed final partition is read only by `final_check.py`."),
        code(SETUP),
        code("from rsi_concrete.contract import load_data, contract_summary\n"
             "df = load_data(); print(df.shape); df.head()"),
        code("print(json.dumps(contract_summary(), indent=1))"),
        md("### Domain features (Abrams' law and maturity) - the same row-wise code is used everywhere"),
        code("from rsi_concrete.recipes import add_engineered, FEATURE_GROUPS\nshow_src(add_engineered)\n"
             "add_engineered(df).head()[['cement','slag','ash','water','age','w_b_ratio','log_age','scm_fraction']]"),
        md("### One trial = one fit, one budget charge, one evidence file"),
        code("from rsi_concrete.recipes import fit_and_score\nshow_src(fit_and_score)"),
        md("### Unit tests of the evidence boundaries"),
        code("!{sys.executable} -m pytest -q tests"),
    ]


def nb_dream():
    d = "labs/02_dream_rsi"
    cells = [md("# Part 1 - Dream-RSI on concrete: discovery tree -> replay -> online -> dream loop"), code(SETUP)]
    cells += lab(f"{d}/step_07_discovery_tree", "10.07 Build a tree of attempted solutions",
                 "Three fits on conventional concrete. D is proposed but never fitted, so it stays UNKNOWN.",
                 [f"Image('{d}/step_07_discovery_tree/outputs/tree.png')",
                  f"show_md('{d}/step_07_discovery_tree/outputs/BRANCH-DECISION.md')"])
    cells += lab(f"{d}/step_08_replay", "10.08 Replay only what the history can answer",
                 "A read-only replay tool. Zero new fits. Watch the ranking flip when one node is removed.",
                 [f"src = open('{d}/step_08_replay/run.py').read()\n"
                  "print('class ReplayTool' + src.split('class ReplayTool')[1].split('def replay_and_log')[0])"])
    cells += lab(f"{d}/step_09_online", "10.09 Test the replay winner on fresh fly-ash concrete",
                 "Policies are frozen; four real fits; the evaluation rows are read only after the choices are frozen.",
                 [f"Image('{d}/step_09_online/outputs/online_comparison.png')"])
    cells += lab(f"{d}/extension_dream_loop", "Extension - the full Dream-RSI loop",
                 "Online exploration -> 54 policies dreamed in replay -> redeploy on two fresh tasks -> dream again.",
                 [f"Image('{d}/extension_dream_loop/outputs/tree_round1_pi1_flyash.png')"])
    return cells


def nb_aide():
    d = "labs/04_aide2"
    cells = [md("# Part 2 - AIDE² on concrete: inner researcher -> outer researcher -> ignition -> outer loop"),
             code(SETUP),
             code("from rsi_concrete.researcher import propose, run_researcher\nshow_src(propose)")]
    cells += lab(f"{d}/step_13_inner_research", "10.13 Inspect an inner ML researcher",
                 "A 4-token procedure, executed and traced. A reordered replay hits an UNKNOWN outcome.",
                 [f"pd.read_csv('{d}/step_13_inner_research/outputs/TRACE.csv')"])
    cells += lab(f"{d}/step_14_outer_research", "10.14 Improve the inner researcher under a total budget",
                 "The outer rule edits the procedure; parent vs child at 3 fits each; the whole nested ledger.",
                 [f"Image('{d}/step_14_outer_research/outputs/researcher_comparison.png')"])
    cells += lab(f"{d}/step_15_ignition", "10.15 Test the ignition claim separately",
                 "The same researchers now act as *improvers*. A new outcome, a predeclared rule, an honest verdict.")
    cells += lab(f"{d}/extension_outer_loop", "Extension - 8-generation outer loop with held-out transfer",
                 "Takes about 45 seconds (312 fits).",
                 [f"Image('{d}/extension_outer_loop/outputs/outer_loop_curve.png')"])
    return cells


def nb_scientist():
    d = "labs/06_scientist_two"
    cells = [md("# Part 3 - ScientistTwo on concrete: hypothesis -> screen/ablate -> review/rebuttal -> lineage"),
             code(SETUP)]
    cells += lab(f"{d}/step_18_hypothesis", "10.18 Turn a limitation into a scientific hypothesis",
                 "Baseline -> slice errors -> HYPOTHESIS.md frozen -> one intervention -> predeclared verdict.",
                 [f"show_md('{d}/step_18_hypothesis/outputs/HYPOTHESIS.md')"])
    cells += lab(f"{d}/step_19_screen_ablate", "10.19 Screen ideas and test their contributions",
                 "Two ideas screened on 30% of the training data; the winner is confirmed and ablated at 100%.",
                 [f"Image('{d}/step_19_screen_ablate/outputs/screen_ablate.png')"])
    cells += lab(f"{d}/step_20_review_rebuttal", "10.20 Answer a criticism with evidence",
                 "An agent-generated review finds mix-design leakage; a 2-fit grouped-split follow-up narrows the claim.",
                 [f"show_md('{d}/step_20_review_rebuttal/outputs/REVIEW.md')",
                  f"show_md('{d}/step_20_review_rebuttal/outputs/RESPONSE.md')"])
    cells += lab(f"{d}/step_21_successive_results", "10.21 Distinguish better discoveries from a better scientist",
                 "A lineage with procedure hashes, and the claim audit.",
                 [f"Image('{d}/step_21_successive_results/outputs/lineage.png')",
                  f"show_md('{d}/step_21_successive_results/outputs/CLAIM-AUDIT.md')"])
    cells += [md("## Sealed final check and the payoff demo"), code("%run final_check.py"),
              code("%run apps/green_mix_designer.py")]
    return cells


def main():
    NB.mkdir(exist_ok=True)
    books = {"00_problem_and_contract.ipynb": nb_overview(), "01_dream_rsi_walkthrough.ipynb": nb_dream(),
             "02_aide2_walkthrough.ipynb": nb_aide(), "03_scientist_two_walkthrough.ipynb": nb_scientist()}
    for name, cells in books.items():
        nb = nbf.v4.new_notebook()
        nb.cells = [code(f"REPO_ROOT = {str('..')!r}  # notebooks/ -> repository root")] + cells
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        ep = ExecutePreprocessor(timeout=900, kernel_name="python3")
        ep.preprocess(nb, {"metadata": {"path": str(NB)}})
        nbf.write(nb, NB / name)
        print("executed", name)


if __name__ == "__main__":
    sys.exit(main())
