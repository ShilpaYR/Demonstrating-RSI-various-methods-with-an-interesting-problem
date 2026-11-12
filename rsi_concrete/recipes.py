"""Task-level ML recipes (the *solutions* that the research procedures search over).

A recipe is a small, readable dictionary::

    {"model": "linear", "features": "domain", "seed": 17}

``fit_and_score`` executes one recipe on one split, scores it on the
*selection* partition only, writes the predictions and a trial record, and
returns that record. Every call is one "fit" for budget purposes, including
calls that fail.
"""
from __future__ import annotations

import json
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.tree import DecisionTreeRegressor

from .contract import RAW_FEATURES, TARGET, Split, sha256_text

# --------------------------------------------------------------------------
# Feature groups
# --------------------------------------------------------------------------
DOMAIN_FEATURES = ["w_b_ratio", "log_age", "scm_fraction", "sp_per_binder"]
FEATURE_GROUPS = {
    # the eight measured inputs
    "raw": RAW_FEATURES,
    # raw + materials-science features (Abrams' law, maturity, cement replacement)
    "domain": RAW_FEATURES + DOMAIN_FEATURES,
    # only the two Abrams/maturity features plus binder amount (used in a review)
    "abrams_only": ["w_b_ratio", "log_age", "cement", "slag", "ash"],
    # domain features *without* log(age) (ablation of the maturity term)
    "domain_no_logage": RAW_FEATURES + ["w_b_ratio", "scm_fraction", "sp_per_binder"],
}


def add_engineered(df: pd.DataFrame) -> pd.DataFrame:
    """Add domain features. Uses only inputs of the same row (no target, no
    cross-row statistics), so it cannot leak between partitions."""
    out = df.copy()
    binder = out["cement"] + out["slag"] + out["ash"]
    out["w_b_ratio"] = out["water"] / binder  # Abrams' law: strength ~ A / B**(w/b)
    out["log_age"] = np.log(out["age"])  # strength gain is roughly logarithmic in age
    out["scm_fraction"] = (out["slag"] + out["ash"]) / binder  # share of cement replaced
    out["sp_per_binder"] = out["superplastic"] / binder
    return out


# --------------------------------------------------------------------------
# Model families
# --------------------------------------------------------------------------
def make_model(name: str, seed: int):
    if name == "median":
        return DummyRegressor(strategy="median")
    if name == "linear":
        return make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    if name == "poly_linear":
        return make_pipeline(StandardScaler(), PolynomialFeatures(2), Ridge(alpha=10.0))
    if name == "tree":
        return DecisionTreeRegressor(min_samples_leaf=3, random_state=seed)
    if name == "forest":
        return RandomForestRegressor(n_estimators=300, random_state=seed, n_jobs=1)
    if name == "gbm":
        return GradientBoostingRegressor(
            n_estimators=400, learning_rate=0.05, max_depth=3, subsample=0.8, random_state=seed
        )
    raise ValueError(f"unknown model family {name!r}")


MODEL_FAMILIES = ["median", "linear", "poly_linear", "tree", "forest", "gbm"]


def recipe_id(recipe: dict) -> str:
    rid = f"{recipe['model']}/{recipe['features']}"
    if recipe.get("train_fraction", 1.0) < 1.0:
        rid += f"@{int(recipe['train_fraction'] * 100)}%"
    return rid


def recipe_hash(recipe: dict) -> str:
    return sha256_text(json.dumps(recipe, sort_keys=True))[:12]


def _xy(df: pd.DataFrame, features: str):
    cols = FEATURE_GROUPS[features]
    d = add_engineered(df)
    return d[cols].to_numpy(dtype=float), d[TARGET].to_numpy(dtype=float)


def mae(y, p) -> float:
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(p))))


def slice_errors(df: pd.DataFrame, pred: np.ndarray) -> dict:
    """MAE on interpretable slices of the selection partition."""
    err = np.abs(df[TARGET].to_numpy() - pred)
    out = {}
    age = df["age"].to_numpy()
    for label, mask in {
        "age<=7d": age <= 7,
        "age_8-28d": (age > 7) & (age <= 28),
        "age>28d": age > 28,
        "contains_flyash": df["ash"].to_numpy() > 0,
        "no_flyash": df["ash"].to_numpy() == 0,
        "high_strength>50MPa": df[TARGET].to_numpy() > 50,
    }.items():
        out[label] = {"n": int(mask.sum()), "mae": float(err[mask].mean()) if mask.any() else None}
    return out


class BudgetExceeded(RuntimeError):
    pass


class Budget:
    """A hard fit budget. Failed fits are charged too."""

    def __init__(self, max_fits: int, name: str = "budget"):
        self.max_fits = max_fits
        self.used = 0
        self.name = name

    def charge(self, n: int = 1):
        if self.used + n > self.max_fits:
            raise BudgetExceeded(f"{self.name}: {self.used}+{n} > {self.max_fits} fits")
        self.used += n

    @property
    def remaining(self) -> int:
        return self.max_fits - self.used


def fit_and_score(
    recipe: dict,
    split: Split,
    out_dir: Path,
    trial_id: str,
    budget: Budget | None = None,
    eval_partition: str = "selection",
) -> dict:
    """Run one recipe; score on the selection partition; persist evidence."""
    if eval_partition not in {"selection"}:
        raise ValueError("research code may only score the selection partition")
    if budget is not None:
        budget.charge()
    out_dir = Path(out_dir)
    (out_dir / "trials").mkdir(parents=True, exist_ok=True)
    seed = int(recipe.get("seed", 17))
    record = {
        "trial_id": trial_id,
        "recipe": recipe,
        "recipe_id": recipe_id(recipe),
        "recipe_hash": recipe_hash(recipe),
        "task": split.name,
        "split_fingerprint": split.fingerprint(),
        "status": "started",
    }
    t0 = time.perf_counter()
    try:
        train = split.train
        frac = float(recipe.get("train_fraction", 1.0))
        if frac < 1.0:  # screening on a cheaper, development-only subset
            train = train.sample(frac=frac, random_state=seed).reset_index(drop=True)
        Xtr, ytr = _xy(train, recipe["features"])
        Xse, yse = _xy(split.selection, recipe["features"])
        model = make_model(recipe["model"], seed)
        model.fit(Xtr, ytr)
        pred = model.predict(Xse)
        fit_seconds = time.perf_counter() - t0
        pred_path = out_dir / "trials" / f"{trial_id}_predictions.csv"
        pd.DataFrame(
            {"row_id": split.selection.row_id, "y_true": yse, "y_pred": pred}
        ).to_csv(pred_path, index=False)
        record.update(
            status="ok",
            n_train=int(len(train)),
            n_selection=int(len(yse)),
            selection_mae=round(mae(yse, pred), 6),
            fit_seconds=round(fit_seconds, 6),
            predictions=str(pred_path.relative_to(out_dir)),
            slices=slice_errors(split.selection, pred),
        )
    except Exception as exc:  # a failed fit is still an attempted node
        record.update(
            status="failed",
            error=f"{type(exc).__name__}: {exc}",
            traceback=traceback.format_exc(limit=3),
            fit_seconds=round(time.perf_counter() - t0, 6),
            selection_mae=None,
        )
    with open(out_dir / "trials" / f"{trial_id}.json", "w") as fh:
        json.dump(record, fh, indent=2)
    return record


def verify_trial(out_dir: Path, record: dict) -> bool:
    """Recompute MAE from the saved predictions - a check that a score has evidence."""
    if record.get("status") != "ok":
        return False
    p = pd.read_csv(Path(out_dir) / record["predictions"])
    return abs(mae(p.y_true, p.y_pred) - record["selection_mae"]) < 1e-5
