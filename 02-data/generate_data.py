"""Generate a reproducible QuickCart marketplace with realistic zone-hour patterns."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
N_ZONES = 20
DAYS = 90
CONSTRAINED = {"Zone 03", "Zone 07", "Zone 14", "Zone 18"}


def logistic(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))


def generate(output_dir: Path, seed: int = SEED) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    Faker.seed(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    zones = [f"Zone {i:02d}" for i in range(1, N_ZONES + 1)]
    timestamps = pd.date_range("2025-01-01", periods=DAYS * 24, freq="h")
    grid = pd.MultiIndex.from_product([zones, timestamps], names=["zone", "hour"]).to_frame(index=False)
    grid["zone_id"] = grid["zone"].str[-2:].astype(int)
    grid["hour_of_day"] = grid["hour"].dt.hour
    grid["day_of_week"] = grid["hour"].dt.dayofweek
    grid["is_weekend"] = grid["day_of_week"].ge(5)

    base = 24 + (grid["zone_id"] % 6) * 3.2
    morning = 1 + 0.55 * np.exp(-((grid["hour_of_day"] - 8) / 2.2) ** 2)
    evening = 1 + 0.85 * np.exp(-((grid["hour_of_day"] - 19) / 2.6) ** 2)
    lunch = 1 + 0.20 * np.exp(-((grid["hour_of_day"] - 13) / 2.0) ** 2)
    weekend = np.where(grid["is_weekend"], 1.16, 1.0)
    trend = 1 + 0.0012 * (grid["hour"] - grid["hour"].min()).dt.days
    demand_lambda = base * morning * evening * lunch * weekend * trend
    grid["requests"] = rng.poisson(demand_lambda).clip(3)

    supply_ratio = 0.90 + rng.normal(0, 0.04, len(grid))
    supply_ratio -= np.where(grid["zone"].isin(CONSTRAINED), 0.22, 0)
    supply_ratio -= 0.08 * np.exp(-((grid["hour_of_day"] - 19) / 2.8) ** 2)
    supply_ratio += np.where(grid["is_weekend"], -0.025, 0)

    eligible = grid["zone"].isin(CONSTRAINED) & grid["hour_of_day"].between(17, 21)
    zone_day = grid["zone"] + "|" + grid["hour"].dt.strftime("%Y-%m-%d")
    assignments = {key: rng.integers(0, 2) for key in zone_day[eligible].unique()}
    grid["treatment_flag"] = [assignments.get(k, 0) if e else 0 for k, e in zip(zone_day, eligible)]
    treatment_supply_lift = np.where(grid["treatment_flag"].eq(1), 0.065, 0.0)
    grid["active_drivers"] = rng.poisson((grid["requests"] * (supply_ratio + treatment_supply_lift)).clip(2)).clip(1)
    grid["gap"] = grid["requests"] - grid["active_drivers"]
    pressure = (grid["requests"] / grid["active_drivers"].clip(lower=1)).clip(0.7, 2.5)
    grid["surge_multiplier"] = (1 + 0.42 * (pressure - 1).clip(lower=0) + rng.normal(0, 0.035, len(grid))).clip(1, 1.8).round(2)
    capacity_rate = (grid["active_drivers"] / grid["requests"]).clip(0, 1)
    fulfillment_prob = (0.96 * capacity_rate + 0.018 * (grid["surge_multiplier"] - 1)).clip(0.35, 0.97)
    grid["fulfilled_orders"] = rng.binomial(grid["requests"], fulfillment_prob)
    grid["incentive_payout"] = np.where(grid["treatment_flag"].eq(1),
                                         np.maximum(grid["active_drivers"] - grid["requests"] * supply_ratio, 0) * 4, 0).round(2)

    demand = grid[["zone", "hour", "requests"]].copy()
    supply = grid[["zone", "hour", "active_drivers"]].copy()
    experiment = grid.loc[eligible, ["zone", "hour", "treatment_flag", "incentive_payout", "requests", "fulfilled_orders"]].copy()
    experiment["assignment"] = np.where(experiment.pop("treatment_flag").eq(1), "treatment", "control")
    experiment["fulfillment_rate"] = experiment["fulfilled_orders"] / experiment["requests"]

    order_chunks = []
    order_id = 1
    for row in grid.itertuples(index=False):
        n = int(row.requests)
        fulfilled = int(row.fulfilled_orders)
        remaining = n - fulfilled
        cancelled = rng.binomial(remaining, 0.28) if remaining else 0
        statuses = np.array(["fulfilled"] * fulfilled + ["cancelled"] * cancelled + ["no_driver"] * (remaining - cancelled))
        rng.shuffle(statuses)
        base_price = rng.lognormal(mean=3.05, sigma=0.28, size=n)
        prices = np.where(statuses == "fulfilled", base_price * row.surge_multiplier, 0)
        order_chunks.append(pd.DataFrame({
            "order_id": np.arange(order_id, order_id + n), "zone": row.zone,
            "timestamp": row.hour + pd.to_timedelta(rng.integers(0, 60, n), unit="m"),
            "status": statuses, "price": prices.round(2), "surge_multiplier": row.surge_multiplier,
        }))
        order_id += n
    orders = pd.concat(order_chunks, ignore_index=True)

    outputs = {"orders": orders, "driver_supply": supply, "demand_requests": demand, "incentive_experiment": experiment}
    for name, frame in outputs.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False)
    return outputs


def validate(outputs: dict[str, pd.DataFrame]) -> None:
    demand = outputs["demand_requests"].merge(outputs["driver_supply"], on=["zone", "hour"])
    demand["gap"] = demand["requests"] - demand["active_drivers"]
    demand["hod"] = pd.to_datetime(demand["hour"]).dt.hour
    zone_gap = demand.groupby("zone")["gap"].mean().sort_values(ascending=False)
    peak = demand[demand["hod"].isin([7, 8, 9, 17, 18, 19, 20])]["requests"].mean()
    offpeak = demand[demand["hod"].isin([1, 2, 3, 4])]["requests"].mean()
    observed_top = set(zone_gap.head(6).index)
    if len(observed_top & CONSTRAINED) < 4:
        raise AssertionError(f"Constrained zones not visible in top gaps: {zone_gap.head(6).to_dict()}")
    if peak / offpeak < 1.45:
        raise AssertionError(f"Rush-hour spike too weak: {peak / offpeak:.2f}x")
    exp = outputs["incentive_experiment"].groupby("assignment").apply(
        lambda x: x["fulfilled_orders"].sum() / x["requests"].sum(), include_groups=False)
    lift = exp["treatment"] / exp["control"] - 1
    if not 0.08 <= lift <= 0.18:
        raise AssertionError(f"Treatment lift outside target range: {lift:.1%}")
    print(f"Validated {len(demand):,} zone-hours and {len(outputs['orders']):,} orders")
    print(f"Rush/off-peak demand ratio: {peak / offpeak:.2f}x")
    print(f"Top gap zones: {', '.join(zone_gap.head(6).index)}")
    print(f"Observed incentive relative lift: {lift:.1%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).parent / "generated")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    generated = generate(args.output_dir, args.seed)
    validate(generated)
    print("So what? Rush peaks and chronic zones are intentionally observable, while experiment outcomes retain noise.")
