-- Rank zones by unfulfilled request rate and lost booking proxy.
WITH order_hour AS (
  SELECT zone, substr(timestamp, 1, 13) || ':00:00' AS hour,
         COUNT(*) AS requests,
         SUM(status = 'fulfilled') AS fulfilled,
         SUM(status IN ('cancelled','no_driver')) AS unfulfilled
  FROM orders GROUP BY 1, 2
)
SELECT zone, SUM(requests) AS requests, SUM(unfulfilled) AS unfulfilled,
       ROUND(1.0 * SUM(unfulfilled) / SUM(requests), 4) AS unfulfilled_rate,
       RANK() OVER (ORDER BY 1.0 * SUM(unfulfilled) / SUM(requests) DESC) AS constraint_rank
FROM order_hour GROUP BY zone ORDER BY constraint_rank;
-- So what? Ranking by rate, not raw volume, avoids confusing large zones with disproportionately constrained zones.
