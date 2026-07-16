-- Day-of-week and hour-of-day marketplace reliability.
SELECT CAST(strftime('%w', timestamp) AS INTEGER) AS day_of_week,
       CAST(strftime('%H', timestamp) AS INTEGER) AS hour_of_day,
       COUNT(*) AS requests,
       SUM(status = 'fulfilled') AS fulfilled,
       ROUND(1.0 * SUM(status = 'fulfilled') / COUNT(*), 4) AS fulfillment_rate
FROM orders GROUP BY 1, 2 ORDER BY 1, 2;
-- So what? Time controls reveal recurring peaks that can be staffed proactively rather than handled with emergency surge.
