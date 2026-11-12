"""Payoff demo: use the confirmed model to look for LOWER-CEMENT mixes.

Why: every kg of Portland cement emits roughly 0.8-0.9 kg CO2. If fly ash and slag can
replace part of it while keeping the required strength, the concrete is greener.

Method (deliberately conservative):
  * candidates are blends of two REAL 28-day mixes from the training partition (convex
    combinations), so they stay inside the range of data the model has seen;
  * strength is predicted at 28 days by TWO models (the ScientistTwo-confirmed boosted model
    and a random forest, both on domain features); a candidate is accepted only if BOTH
    predict >= target + 5 MPa safety margin;
  * we report cement saved versus the median real 28-day mix that reaches the target.

This is a screening aid for an educational project, NOT structural engineering advice:
any candidate must be cast and crushed in a lab before use.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from rsi_concrete import get_split  # noqa: E402
from rsi_concrete.contract import RAW_FEATURES  # noqa: E402
from rsi_concrete.ledger import banner, md_table  # noqa: E402
from rsi_concrete.recipes import _xy, add_engineered, make_model  # noqa: E402

TARGET_MPA = 40.0
MARGIN = 5.0
CO2_PER_KG_CEMENT = 0.85  # approximate, kg CO2 per kg Portland cement
N_CANDIDATES = 20000
OUT = Path(__file__).resolve().parent / "outputs"


def main():
    banner(f"Green mix designer: >= {TARGET_MPA:.0f} MPa at 28 days with as little cement as possible")
    OUT.mkdir(exist_ok=True)
    split = get_split("main")
    train = split.train
    models = []
    for name in ("gbm", "forest"):
        X, y = _xy(train, "domain")
        m = make_model(name, 17)
        m.fit(X, y)
        models.append((name, m))
    base = train[train.age == 28].reset_index(drop=True)
    rng = np.random.default_rng(7)
    i, j = rng.integers(0, len(base), N_CANDIDATES), rng.integers(0, len(base), N_CANDIDATES)
    w = rng.uniform(0, 1, N_CANDIDATES)[:, None]
    cols = [c for c in RAW_FEATURES if c != "age"]
    mix = w * base.loc[i, cols].to_numpy() + (1 - w) * base.loc[j, cols].to_numpy()
    cand = pd.DataFrame(mix, columns=cols)
    cand["age"] = 28
    cand["strength"] = np.nan
    feats = add_engineered(cand)
    from rsi_concrete.recipes import FEATURE_GROUPS
    Xc = feats[FEATURE_GROUPS["domain"]].to_numpy()
    for name, m in models:
        cand[f"pred_{name}"] = m.predict(Xc)
    ok = cand[(cand.pred_gbm >= TARGET_MPA + MARGIN) & (cand.pred_forest >= TARGET_MPA + MARGIN)]
    best = ok.sort_values("cement").head(5).copy()
    real = base[base.strength >= TARGET_MPA]
    ref_cement = float(real.cement.median())
    best["cement_saved_vs_median_real"] = ref_cement - best.cement
    best["co2_saved_kg_per_m3"] = best.cement_saved_vs_median_real * CO2_PER_KG_CEMENT
    show = best[["cement", "slag", "ash", "water", "superplastic", "pred_gbm", "pred_forest",
                 "cement_saved_vs_median_real", "co2_saved_kg_per_m3"]].round(1)
    show.to_csv(OUT / "low_cement_candidates.csv", index=False)
    print(f"Real 28-day training mixes reaching {TARGET_MPA:.0f} MPa: {len(real)}; median cement = {ref_cement:.0f} kg/m3")
    print(f"Candidates screened: {N_CANDIDATES}; passing both models with +{MARGIN:.0f} MPa margin: {len(ok)}")
    print(show.to_string(index=False))
    (OUT / "RESULTS.md").write_text(
        f"# Green mix designer (generated)\n\nTarget >= {TARGET_MPA:.0f} MPa at 28 days, both models >= "
        f"{TARGET_MPA + MARGIN:.0f} MPa. Reference: median cement of real qualifying training mixes = "
        f"{ref_cement:.0f} kg/m3.\n\n" + md_table(show.to_dict(orient="records"), list(show.columns)) +
        "\n\nScreening aid only - not engineering advice; candidates must be verified by physical testing.\n")


if __name__ == "__main__":
    main()
