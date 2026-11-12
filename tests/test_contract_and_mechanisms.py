"""Fast checks of the contract and of the evidence boundaries the labs rely on."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rsi_concrete import Budget, get_split  # noqa: E402
from rsi_concrete.contract import DATA_SHA256, load_data, research_pool, sha256_file, DATA_PATH  # noqa: E402
from rsi_concrete.recipes import BudgetExceeded, fit_and_score, verify_trial  # noqa: E402
from rsi_concrete.researcher import replay_program  # noqa: E402


def test_data_hash_is_locked():
    assert sha256_file(DATA_PATH) == DATA_SHA256
    assert len(load_data()) == 1030


@pytest.mark.parametrize("task", ["main", "main_grouped", "conventional", "flyash"])
def test_partitions_are_disjoint(task):
    s = get_split(task)
    a, b, c = set(s.train.row_id), set(s.selection.row_id), set(s.final.row_id)
    assert not (a & b) and not (a & c) and not (b & c)


def test_sealed_final_rows_never_enter_other_tasks():
    sealed = set(get_split("main").final.row_id)
    assert not sealed & set(research_pool().row_id)
    for task in ["main_grouped", "conventional", "flyash"]:
        s = get_split(task)
        assert not sealed & (set(s.train.row_id) | set(s.selection.row_id) | set(s.final.row_id))


def test_grouped_split_has_no_shared_mix_designs():
    s = get_split("main_grouped")
    assert not set(s.train.mix_id) & set(s.selection.mix_id)


def test_fresh_flyash_task_never_overlaps_history():
    h, f = get_split("conventional"), get_split("flyash")
    assert (h.train.ash == 0).all() and (f.train.ash > 0).all()


def test_budget_is_hard():
    b = Budget(1)
    b.charge()
    with pytest.raises(BudgetExceeded):
        b.charge()


def test_research_code_cannot_score_final(tmp_path):
    with pytest.raises(ValueError):
        fit_and_score({"model": "median", "features": "raw"}, get_split("main"), tmp_path, "x", eval_partition="final")


def test_trial_score_is_recomputable(tmp_path):
    r = fit_and_score({"model": "linear", "features": "domain"}, get_split("main"), tmp_path, "t")
    assert verify_trial(tmp_path, r)


def test_replay_returns_unknown_for_unexecuted_outcomes():
    known = {"median/raw": 15.0, "linear/raw": 9.0}
    rep = replay_program(["D:median", "D:linear", "I:domain"], known)
    assert rep["complete"] is False
    assert rep["trace"][-1]["result"].startswith("UNKNOWN")


def test_dream_replay_tool_never_invents_scores():
    sys.path.insert(0, str(ROOT / "labs" / "02_dream_rsi" / "step_08_replay"))
    from run import ReplayTool  # noqa: E402
    tree = pd.DataFrame([
        {"node": "R", "parent": "", "status": "root", "selection_mae": float("nan"), "fit_seconds": 0, "recipe": ""},
        {"node": "A", "parent": "R", "status": "ok", "selection_mae": 10.0, "fit_seconds": 0.1, "recipe": "a"},
        {"node": "D", "parent": "A", "status": "proposed", "selection_mae": float("nan"), "fit_seconds": 0, "recipe": "d"},
    ])
    res = ReplayTool(tree).run(["A", "D", "Z"], 3)
    assert res["best_mae"] == 10.0 and res["new_fits"] == 0
    assert res["trace"][-1]["result"].startswith("UNKNOWN")
