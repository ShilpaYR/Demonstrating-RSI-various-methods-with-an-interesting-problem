"""The single sealed check on the main task's FINAL partition.

Run after every lab. The choices are taken from the labs' frozen outputs and written
to FINAL-CHOICES.json first; the evaluation function re-checks that hash before reading
any final target. Nothing here feeds back into a lab, so re-running it (e.g. from
run_all.py or the notebook) only reproduces the same numbers.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from rsi_concrete import freeze, get_split  # noqa: E402
from rsi_concrete.ledger import banner, md_table, now, write_json  # noqa: E402
from rsi_concrete.sealed import evaluate_frozen  # noqa: E402

OUT = ROOT / "final_check_outputs"


def main():
    banner("Sealed final check on the main task (run once, after all labs)")
    OUT.mkdir(exist_ok=True)
    labs = ROOT / "labs"
    r13 = json.load(open(labs / "04_aide2/step_13_inner_research/outputs/RESULT.json"))
    r14 = json.load(open(labs / "04_aide2/step_14_outer_research/outputs/RESULT.json"))
    r19 = json.load(open(labs / "06_scientist_two/step_19_screen_ablate/outputs/RESULT.json"))
    choices = {
        "reference: ScientistTwo baseline (10.18)": {"model": "linear", "features": "raw", "seed": 17},
        "AIDE² R0 retained (10.13)": r13["retained_recipe"],
        "AIDE² R1 retained (10.14)": {"model": r14["rows"][1]["retained"].split("/")[0],
                                      "features": r14["rows"][1]["retained"].split("/")[1], "seed": 17},
        "ScientistTwo confirmed (10.19)": r19["selected_recipe"],
    }
    h = freeze(OUT / "FINAL-CHOICES.json", {"choices": choices, "frozen_at": now()})
    split = get_split("main")
    rows = []
    for name, rec in choices.items():
        ev = evaluate_frozen(rec, split, OUT / "FINAL-CHOICES.json", h)
        rows.append({"choice": name, "recipe": ev["recipe_id"], "final_mae": ev["final_mae"], "n_final": ev["n_final"]})
        print(f"[final] {name:<42} {ev['recipe_id']:<14} final MAE = {ev['final_mae']:.3f} MPa")
    write_json(OUT / "FINAL-RESULTS.json", {"choices_hash": h, "rows": rows})
    (OUT / "FINAL-RESULTS.md").write_text(
        "# Sealed final check (generated)\n\n" + md_table(rows, ["choice", "recipe", "final_mae", "n_final"]) +
        "\n\nThe final partition is a row-level split, so (as lab 10.20 showed) many final rows share a mix design "
        "with training rows: read these as 'new ages of known mixes'. Lab 10.20's grouped split is the estimate for "
        "unseen mixes.\n")


if __name__ == "__main__":
    main()
