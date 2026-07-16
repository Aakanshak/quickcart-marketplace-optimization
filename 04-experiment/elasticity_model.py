"""Estimate observational fulfillment response to surge with controls."""
from pathlib import Path
import json
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "03-etl-and-analysis" / "outputs" / "zone_hour_metrics.csv"
OUTPUT = ROOT / "04-experiment" / "elasticity_results.json"


def run() -> dict:
    df = pd.read_csv(INPUT, parse_dates=["hour"])
    df["hour_of_day"] = df["hour"].dt.hour.astype("category")
    df["day_of_week"] = df["hour"].dt.dayofweek.astype("category")
    df["zone"] = df["zone"].astype("category")
    model = smf.wls(
        "fulfillment_rate ~ surge_multiplier + gap_rate + C(zone) + C(hour_of_day) + C(day_of_week)",
        data=df, weights=df["requests"]
    ).fit(cov_type="HC3")
    coef = float(model.params["surge_multiplier"])
    ci = [float(x) for x in model.conf_int().loc["surge_multiplier"]]
    result = {"surge_coefficient": coef, "ci_low": ci[0], "ci_high": ci[1],
              "p_value": float(model.pvalues["surge_multiplier"]), "r_squared": float(model.rsquared),
              "n_zone_hours": int(model.nobs),
              "interpretation": "Association after zone/time/gap controls; not causal because surge is endogenous to pressure."}
    OUTPUT.write_text(json.dumps(result, indent=2))
    (ROOT / "04-experiment" / "elasticity_model.txt").write_text(model.summary().as_text())
    print(json.dumps(result, indent=2))
    print("So what? The controlled association informs the simulator, but a randomized pricing test is required for a causal rollout claim.")
    return result


if __name__ == "__main__":
    run()
