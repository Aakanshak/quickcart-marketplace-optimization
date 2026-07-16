-- Zone-hour decision mart: positive gap means demand exceeds active supply.
SELECT d.zone, d.hour, d.requests, s.active_drivers,
       d.requests - s.active_drivers AS supply_demand_gap,
       ROUND(1.0 * (d.requests - s.active_drivers) / NULLIF(d.requests, 0), 4) AS gap_rate
FROM demand_requests d
JOIN driver_supply s USING (zone, hour)
ORDER BY supply_demand_gap DESC;
-- So what? Positive high-gap rows identify the smallest operational units where intervention can recover demand.
