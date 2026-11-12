"""The only code path that reads a partition's *final* targets.

A caller must first freeze its choice to a file and pass that file's hash.
The function re-checks the hash, so a choice cannot be edited after seeing the
final score. Used by lab 10.09 (online confirmation on the fresh task's own
evaluation rows) and by ``final_check.py`` (the single sealed check on the main
task at the very end).
"""
from __future__ import annotations

import time
from pathlib import Path

from .contract import Split
from .ledger import check_frozen
from .recipes import _xy, make_model, mae, recipe_id


def evaluate_frozen(recipe: dict, split: Split, freeze_path: Path, freeze_hash: str) -> dict:
    check_frozen(freeze_path, freeze_hash)
    t0 = time.perf_counter()
    Xtr, ytr = _xy(split.train, recipe["features"])
    Xfi, yfi = _xy(split.final, recipe["features"])
    model = make_model(recipe["model"], int(recipe.get("seed", 17)))
    model.fit(Xtr, ytr)
    pred = model.predict(Xfi)
    return {
        "recipe_id": recipe_id(recipe),
        "task": split.name,
        "n_final": int(len(yfi)),
        "final_mae": round(mae(yfi, pred), 6),
        "seconds": round(time.perf_counter() - t0, 6),
        "frozen_choice_hash": freeze_hash,
    }
