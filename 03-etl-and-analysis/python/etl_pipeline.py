"""Create compact, dashboard-ready marts from generated event data."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "02-data" / "generated"
OUT = ROOT / "03-etl-and-analysis" / "outputs"


def run() -> dict[str, pd.DataFrame]:
    OUT.mkdir(parents=True, exist_ok=True)
    demand = pd.read_csv(RAW / "demand_requests.csv", parse_dates=["hour"])
    supply = pd.read_csv(RAW / "driver_supply.csv", parse_dates=["hour"])
    orders = pd.read_csv(RAW / "orders.csv", parse_dates=["timestamp"])
    experiment = pd.read_csv(RAW / "incentive_experiment.csv", parse_dates=["hour"])
    if demand.duplicated(["zone", "hour"]).any() or supply.duplicated(["zone", "hour"]).any():
        raise ValueError("Expected one row per zone-hour")

    status = (orders.assign(hour=orders["timestamp"].dt.floor("h"))
              .groupby(["zone", "hour", "status"]).size().unstack(fill_value=0).reset_index())
    for col in ["fulfilled", "cancelled", "no_driver"]:
        if col not in status:
            status[col] = 0
    revenue = (orders.assign(hour=orders["timestamp"].dt.floor("h"))
               .groupby(["zone", "hour"], as_index=False)["price"].sum().rename(columns={"price": "gross_bookings"}))
    hourly = demand.merge(supply, on=["zone", "hour"], validate="one_to_one")
    hourly = hourly.merge(status, on=["zone", "hour"], validate="one_to_one").merge(revenue, on=["zone", "hour"])
    hourly["supply_demand_gap"] = hourly["requests"] - hourly["active_drivers"]
    hourly["gap_rate"] = hourly["supply_demand_gap"] / hourly["requests"]
    hourly["fulfillment_rate"] = hourly["fulfilled"] / hourly["requests"]
    hourly["date"] = hourly["hour"].dt.date.astype(str)
    hourly["hour_of_day"] = hourly["hour"].dt.hour
    hourly["day_of_week"] = hourly["hour"].dt.day_name()
    hourly["surge_multiplier"] = (orders.assign(hour=orders["timestamp"].dt.floor("h"))
                                   .groupby(["zone", "hour"])["surge_multiplier"].mean().reindex(
                                       pd.MultiIndex.from_frame(hourly[["zone", "hour"]])).to_numpy())
    hourly.to_csv(OUT / "zone_hour_metrics.csv", index=False)

    daily = hourly.groupby(["date", "zone"], as_index=False).agg(
        requests=("requests", "sum"), fulfilled=("fulfilled", "sum"),
        active_drivers=("active_drivers", "sum"), gross_bookings=("gross_bookings", "sum"))
    daily["fulfillment_rate"] = daily["fulfilled"] / daily["requests"]
    daily.to_csv(OUT / "daily_zone_metrics.csv", index=False)
    experiment.to_csv(OUT / "experiment_analysis.csv", index=False)
    print(f"ETL wrote {len(hourly):,} zone-hour and {len(daily):,} zone-day rows")
    print("So what? Compact marts keep the dashboard cloud-safe while preserving the operational decision grain.")
    return {"hourly": hourly, "daily": daily, "experiment": experiment}


if __name__ == "__main__":
    run()
