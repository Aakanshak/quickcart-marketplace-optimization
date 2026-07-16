"""Load generated CSVs into a local SQLite database."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "02-data" / "generated"
DB = ROOT / "02-data" / "quickcart.db"


def load() -> Path:
    with sqlite3.connect(DB) as conn:
        conn.executescript((ROOT / "02-data" / "schema.sql").read_text())
        for table in ["orders", "driver_supply", "demand_requests", "incentive_experiment"]:
            frame = pd.read_csv(DATA / f"{table}.csv")
            conn.execute(f"DELETE FROM {table}")
            frame.to_sql(table, conn, if_exists="append", index=False, chunksize=10_000)
        conn.execute("ANALYZE")
    print(f"Loaded SQLite database: {DB}")
    print("So what? A portable local database makes every SQL finding reproducible without cloud infrastructure.")
    return DB


if __name__ == "__main__":
    load()
