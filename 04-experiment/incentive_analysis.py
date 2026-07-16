"""Powered incentive A/B analysis with Welch test and zone-cluster bootstrap."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "03-etl-and-analysis" / "outputs" / "experiment_analysis.csv"
OUTPUT = ROOT / "04-experiment" / "incentive_results.json"


def weighted_rate(x: pd.DataFrame) -> float:
    return x["fulfilled_orders"].sum() / x["requests"].sum()


def run(seed: int = 42, boots: int = 4000) -> dict:
    df = pd.read_csv(INPUT)
    control = df[df.assignment == "control"]
    treatment = df[df.assignment == "treatment"]
    c_rate, t_rate = weighted_rate(control), weighted_rate(treatment)
    abs_lift, rel_lift = t_rate - c_rate, t_rate / c_rate - 1

    # Analysis unit is the randomized zone-hour; Welch test allows unequal variance.
    ttest = stats.ttest_ind(treatment.fulfillment_rate, control.fulfillment_rate, equal_var=False)
    rng = np.random.default_rng(seed)
    zones = df.zone.unique()
    diffs = []
    for _ in range(boots):
        sampled = rng.choice(zones, len(zones), replace=True)
        parts = [df[df.zone == z].assign(boot_zone=i) for i, z in enumerate(sampled)]
        boot = pd.concat(parts)
        diffs.append(weighted_rate(boot[boot.assignment == "treatment"]) - weighted_rate(boot[boot.assignment == "control"]))
    ci_low, ci_high = np.quantile(diffs, [0.025, 0.975])

    alpha, target_power, target_relative = 0.05, 0.80, 0.12
    target_rate = min(c_rate * (1 + target_relative), 0.99)
    effect = proportion_effectsize(target_rate, c_rate)
    required_requests_arm = int(np.ceil(NormalIndPower().solve_power(effect, alpha=alpha, power=target_power, ratio=1)))
    achieved_power = float(NormalIndPower().power(effect, treatment.requests.sum(), alpha=alpha,
                                                   ratio=control.requests.sum() / treatment.requests.sum()))
    incremental_orders = abs_lift * treatment.requests.sum()
    payout = treatment.incentive_payout.sum()
    avg_price = 25.0
    result = {
        "control_rate": c_rate, "treatment_rate": t_rate, "absolute_lift": abs_lift, "relative_lift": rel_lift,
        "welch_t_stat": float(ttest.statistic), "p_value": float(ttest.pvalue),
        "cluster_bootstrap_ci_low": float(ci_low), "cluster_bootstrap_ci_high": float(ci_high),
        "required_requests_per_arm": required_requests_arm, "achieved_power_for_12pct_relative_lift": achieved_power,
        "treatment_requests": int(treatment.requests.sum()), "control_requests": int(control.requests.sum()),
        "incremental_orders": float(incremental_orders), "total_payout": float(payout),
        "cost_per_incremental_order": float(payout / incremental_orders),
        "incremental_gross_bookings": float(incremental_orders * avg_price),
    }
    OUTPUT.write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    print("So what? The test converts reliability lift into a confidence-bounded unit-economic decision, not just a significant p-value.")
    return result


if __name__ == "__main__":
    run()
