"""Transparent zone-hour surge policy with customer and economic guardrails."""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "03-etl-and-analysis" / "outputs" / "zone_hour_metrics.csv"
OUTPUT = ROOT / "05-product-strategy" / "pricing_recommendations.csv"


def simulate(requests: float, drivers: float, current_rate: float, multiplier: float,
             avg_price: float = 25, demand_elasticity: float = -0.12,
             supply_elasticity: float = 0.18) -> dict[str, float]:
    delta = multiplier - 1
    projected_requests = requests * max(0.70, 1 + demand_elasticity * delta)
    projected_drivers = drivers * (1 + supply_elasticity * delta)
    capacity_rate = min(projected_drivers / max(projected_requests, 1), 1)
    projected_rate = min(0.97, max(current_rate, 0.96 * capacity_rate))
    fulfilled = projected_requests * projected_rate
    baseline_fulfilled = requests * current_rate
    gross_bookings = fulfilled * avg_price * multiplier
    baseline_gross = baseline_fulfilled * avg_price
    return {"projected_requests": projected_requests, "projected_drivers": projected_drivers,
            "projected_fulfillment_rate": projected_rate, "incremental_orders": fulfilled - baseline_fulfilled,
            "revenue_impact": gross_bookings - baseline_gross,
            "demand_loss_rate": 1 - projected_requests / requests}


def recommend(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    candidates = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8]
    for row in frame.itertuples(index=False):
        outcomes = [(m, simulate(row.requests, row.active_drivers, row.fulfillment_rate, m)) for m in candidates]
        valid = [(m, o) for m, o in outcomes if o["demand_loss_rate"] <= 0.08]
        multiplier, best = max(valid, key=lambda x: x[1]["revenue_impact"] + 50 * x[1]["incremental_orders"])
        action = "hold"
        if row.gap_rate > 0.20 and multiplier > 1:
            action = "bounded_surge"
        if row.gap_rate > 0.28 and row.hour_of_day in range(17, 22):
            action = "incentive_plus_surge"
        rows.append({"zone": row.zone, "hour": row.hour, "recommended_multiplier": multiplier,
                     "action": action, **best})
    return pd.DataFrame(rows)


def run() -> pd.DataFrame:
    df = pd.read_csv(INPUT)
    output = recommend(df)
    output.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(output):,} governed zone-hour recommendations")
    print("So what? Explicit elasticities and guardrails make recommendations interview-auditable rather than a black box.")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.parse_args()
    run()
