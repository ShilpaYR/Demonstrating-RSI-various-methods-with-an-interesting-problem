"""An explicit, inspectable *inner ML researcher* (used by the AIDE² labs).

A research procedure is a short program of operator tokens, executed in order,
one fit per token (the fit budget equals the program length):

    D:<model>      DRAFT   - a fresh candidate: <model> on the raw inputs (parent = root)
    I:<change>     IMPROVE - take the current best candidate (parent selection rule)
                             and apply <change>:
                               I:domain       switch features to the domain group
                               I:abrams_only  switch features to the Abrams/maturity group
                               I:gbm          switch model to gradient boosting
                               I:forest       switch model to random forest
                               I:tree         switch model to a decision tree
    DEBUG          (automatic) if a fit fails, the next IMPROVE uses the last good parent.

Retention rule: the researcher retains the candidate with the lowest selection MAE.
There is no result cache: a duplicate proposal is executed again and wastes a fit
(it is marked ``duplicate`` in the trace). This makes the *order* of operators matter.
"""
from __future__ import annotations

import time
from pathlib import Path

from .contract import Split, sha256_text
from .recipes import Budget, fit_and_score, recipe_id

SEED = 17
IMPROVE_CHANGES = {
    "domain": ("features", "domain"),
    "abrams_only": ("features", "abrams_only"),
    "gbm": ("model", "gbm"),
    "forest": ("model", "forest"),
    "tree": ("model", "tree"),
}
DRAFT_MODELS = ["median", "linear", "poly_linear", "tree", "forest", "gbm"]
VOCAB = [f"D:{m}" for m in DRAFT_MODELS] + [f"I:{c}" for c in IMPROVE_CHANGES]


def procedure_hash(program: list[str]) -> str:
    return sha256_text("|".join(program))[:12]


def propose(token: str, best: dict | None) -> tuple[dict, str | None]:
    """Turn one operator token into a concrete recipe and its parent node id."""
    kind, arg = token.split(":")
    if kind == "D":
        return {"model": arg, "features": "raw", "seed": SEED}, "root"
    if best is None:  # nothing to improve yet -> fall back to a linear draft
        return {"model": "linear", "features": "raw", "seed": SEED}, "root"
    field, value = IMPROVE_CHANGES[arg]
    rec = dict(best["recipe"])
    rec[field] = value
    if rec["model"] == "median":  # improving a median baseline means giving it a real model
        rec["model"] = "linear"
    return rec, best["trial_id"]


def run_researcher(program: list[str], split: Split, out_dir: Path, tag: str,
                   ledger=None, phase: str = "inner") -> dict:
    budget = Budget(len(program), f"{tag} inner budget")
    trace, best, tried = [], None, set()
    for step, token in enumerate(program, start=1):
        t0 = time.perf_counter()
        rec, parent = propose(token, best)
        prop_s = time.perf_counter() - t0
        rid = recipe_id(rec)
        duplicate = rid in tried
        tried.add(rid)
        tid = f"{tag}_s{step}"
        r = fit_and_score(rec, split, out_dir, tid, budget)
        if ledger is not None:
            ledger.add(phase, "fit", f"{tid} {token} -> {rid}", r["fit_seconds"], 1,
                       "duplicate" if duplicate else "")
        improved = r["status"] == "ok" and (best is None or r["selection_mae"] < best["selection_mae"])
        trace.append({
            "step": step, "operator": token, "parent": parent, "candidate": rid, "status": r["status"],
            "selection_mae": r["selection_mae"], "duplicate": duplicate,
            "decision": "retain (new best)" if improved else ("wasted duplicate" if duplicate else "reject"),
            "best_so_far": (r["selection_mae"] if improved else (best or {}).get("selection_mae")),
            "fit_seconds": r["fit_seconds"], "proposal_seconds": round(prop_s, 6),
        })
        if improved:
            best = r
    return {"program": program, "procedure_hash": procedure_hash(program), "trace": trace,
            "retained": None if best is None else best["recipe_id"],
            "retained_recipe": None if best is None else best["recipe"],
            "retained_mae": None if best is None else best["selection_mae"],
            "fits": budget.used, "duplicates": sum(t["duplicate"] for t in trace)}


def replay_program(program: list[str], known: dict[str, float]) -> dict:
    """Replay a program over KNOWN outcomes only (recipe_id -> MAE). No fits.

    The walk stops at the first candidate whose outcome was never recorded.
    """
    best, trace = None, []
    for step, token in enumerate(program, start=1):
        rec, _ = propose(token, None if best is None else {"recipe": best[0], "trial_id": "?"})
        rid = recipe_id(rec)
        if rid not in known:
            trace.append({"step": step, "operator": token, "candidate": rid, "result": "UNKNOWN (never executed)"})
            return {"trace": trace, "best": None if best is None else best[1], "complete": False}
        m = known[rid]
        if best is None or m < best[1]:
            best = (rec, m)
        trace.append({"step": step, "operator": token, "candidate": rid, "result": f"recorded MAE {m:.3f}"})
    return {"trace": trace, "best": best[1], "complete": True}
