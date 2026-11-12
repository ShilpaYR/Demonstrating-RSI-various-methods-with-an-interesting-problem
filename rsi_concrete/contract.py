"""The fixed task contract shared by every lab.

Problem: predict the 28-day-style compressive strength (MPa) of a concrete mix
from its recipe (kg per cubic metre of each ingredient) and its curing age.
Lower MAE (mean absolute error, in MPa) is better.

Why this problem: cement production is responsible for roughly 8% of global CO2
emissions. Replacing cement with industrial by-products (fly ash, blast-furnace
slag) makes "greener" concrete, but engineers need to know whether the mix will
still be strong enough. A good strength model is the first step toward
low-cement mix design.

The contract never changes inside a lab:
  * the source file and its SHA-256 hash,
  * the input columns and the target,
  * the train / selection / final partitions (seeded, hashed),
  * the metric (MAE on the selection partition while researching).
The *final* partition is sealed: only ``final_check.py`` reads its targets,
and only for choices that were frozen beforehand.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = REPO_ROOT / "data" / "concrete.csv"
DATA_SHA256 = "d7d8bd087f832935e902bcb2687667238cac3fe06799677a93ca2f46dce8db02"

RAW_FEATURES = [
    "cement", "slag", "ash", "water", "superplastic", "coarseagg", "fineagg", "age",
]
MIX_COLUMNS = RAW_FEATURES[:-1]  # every column that defines a mix design (not age)
TARGET = "strength"
CONTRACT_SEED = 2026


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_data() -> pd.DataFrame:
    """Load the dataset and refuse to continue if the file was modified."""
    actual = sha256_file(DATA_PATH)
    if actual != DATA_SHA256:
        raise RuntimeError(
            f"data/concrete.csv hash mismatch: {actual} != {DATA_SHA256}. "
            "The source data is part of the contract and must not change."
        )
    df = pd.read_csv(DATA_PATH)
    df.insert(0, "row_id", np.arange(len(df)))
    # A mix-design identifier: rows with identical ingredients (tested at
    # different ages) share it. Used by the ScientistTwo leakage review.
    key = df[MIX_COLUMNS].round(3).astype(str).agg("|".join, axis=1)
    df.insert(1, "mix_id", pd.factorize(key)[0])
    return df


@dataclass(frozen=True)
class Split:
    """Three disjoint partitions of one task."""

    name: str
    train: pd.DataFrame
    selection: pd.DataFrame
    final: pd.DataFrame

    def fingerprint(self) -> str:
        ids = {
            "train": self.train.row_id.tolist(),
            "selection": self.selection.row_id.tolist(),
            "final": self.final.row_id.tolist(),
        }
        return sha256_text(json.dumps(ids))[:16]

    def describe(self) -> dict:
        return {
            "task": self.name,
            "n_train": len(self.train),
            "n_selection": len(self.selection),
            "n_final": len(self.final),
            "split_fingerprint": self.fingerprint(),
        }


def _row_split(df: pd.DataFrame, name: str, seed: int) -> Split:
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(df))
    n_train = int(round(0.6 * len(df)))
    n_sel = int(round(0.2 * len(df)))
    tr = df.iloc[order[:n_train]].reset_index(drop=True)
    se = df.iloc[order[n_train:n_train + n_sel]].reset_index(drop=True)
    fi = df.iloc[order[n_train + n_sel:]].reset_index(drop=True)
    return Split(name, tr, se, fi)


def _group_split(df: pd.DataFrame, name: str, seed: int) -> Split:
    """Split by mix design so no recipe appears in two partitions."""
    rng = np.random.default_rng(seed)
    mixes = df.mix_id.unique()
    rng.shuffle(mixes)
    n = len(mixes)
    tr_m = set(mixes[: int(round(0.6 * n))])
    se_m = set(mixes[int(round(0.6 * n)): int(round(0.8 * n))])
    tr = df[df.mix_id.isin(tr_m)].reset_index(drop=True)
    se = df[df.mix_id.isin(se_m)].reset_index(drop=True)
    fi = df[~df.mix_id.isin(tr_m | se_m)].reset_index(drop=True)
    return Split(name, tr, se, fi)


def research_pool(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """All rows EXCEPT the sealed final partition of the main task.

    Every other task (and every resplit used by an outer loop) is built from this
    pool, so the main task's final partition is never touched by any research
    activity in any lab - it stays a genuine one-shot check for final_check.py.
    """
    df = load_data() if df is None else df
    sealed = set(_row_split(df, "main", CONTRACT_SEED).final.row_id)
    return df[~df.row_id.isin(sealed)].reset_index(drop=True)


def get_split(task: str = "main", seed: int = CONTRACT_SEED) -> Split:
    """Return one of the declared task splits.

    * ``main``         all 1030 mixes, row-level 60/20/20 split (the usual practice
                       in the literature for this dataset). Its ``final`` partition is
                       sealed and read only by final_check.py.
    The other tasks are built from the *research pool* (main minus its sealed final rows):
    * ``main_grouped`` pool split by MIX DESIGN (no recipe in two partitions) - introduced
                       in lab 10.20 to answer a reviewer's leakage criticism.
    * ``conventional`` pool mixes with no fly ash - the Dream-RSI history task.
    * ``flyash``       pool mixes that contain fly ash - Dream-RSI's *fresh* online task:
                       a greener material regime the history never saw.
    * ``pool``         pool row split with a different seed (outer-loop development tasks).
    """
    df = load_data()
    if task == "main":
        return _row_split(df, task, seed)
    pool = research_pool(df)
    if task == "main_grouped":
        return _group_split(pool, task, seed)
    if task == "conventional":
        return _row_split(pool[pool.ash == 0].reset_index(drop=True), task, seed)
    if task == "flyash":
        return _row_split(pool[pool.ash > 0].reset_index(drop=True), task, seed)
    if task == "pool":
        return _row_split(pool, f"pool_seed{seed}", seed)
    raise ValueError(f"unknown task {task!r}")


def contract_summary() -> dict:
    out = {
        "data_file": "data/concrete.csv",
        "data_sha256": DATA_SHA256,
        "inputs": RAW_FEATURES,
        "target": TARGET,
        "metric": "MAE in MPa (lower is better)",
        "research_partition": "selection",
        "sealed_partition": "final (read only by final_check.py)",
        "tasks": {},
    }
    for t in ["main", "main_grouped", "conventional", "flyash"]:
        out["tasks"][t] = get_split(t).describe()
    return out
