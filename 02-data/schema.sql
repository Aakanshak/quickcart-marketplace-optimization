PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS orders (
  order_id INTEGER PRIMARY KEY, zone TEXT NOT NULL, timestamp TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('fulfilled','cancelled','no_driver')),
  price REAL NOT NULL CHECK(price >= 0), surge_multiplier REAL NOT NULL CHECK(surge_multiplier BETWEEN 1 AND 2)
);
CREATE TABLE IF NOT EXISTS driver_supply (
  zone TEXT NOT NULL, hour TEXT NOT NULL, active_drivers INTEGER NOT NULL CHECK(active_drivers >= 0), PRIMARY KEY(zone, hour)
);
CREATE TABLE IF NOT EXISTS demand_requests (
  zone TEXT NOT NULL, hour TEXT NOT NULL, requests INTEGER NOT NULL CHECK(requests >= 0), PRIMARY KEY(zone, hour)
);
CREATE TABLE IF NOT EXISTS incentive_experiment (
  zone TEXT NOT NULL, hour TEXT NOT NULL, assignment TEXT NOT NULL CHECK(assignment IN ('treatment','control')),
  incentive_payout REAL NOT NULL, requests INTEGER NOT NULL, fulfilled_orders INTEGER NOT NULL,
  fulfillment_rate REAL NOT NULL, PRIMARY KEY(zone, hour)
);
CREATE INDEX IF NOT EXISTS idx_orders_zone_time ON orders(zone, timestamp);
