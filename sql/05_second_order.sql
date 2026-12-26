-- How quickly do first-time customers come back?
-- Only customers whose first order was at least 180 days before the data ends are
-- counted, so everyone had the same time to return.
WITH orders AS (
    SELECT customer_id, invoice_id, MIN(ordered_at) AS ordered_at
    FROM transactions GROUP BY ALL
),
numbered AS (
    SELECT customer_id, ordered_at,
           LEAD(ordered_at) OVER w                                             AS next_order,
           ROW_NUMBER() OVER w                                                 AS order_number
    FROM orders
    WINDOW w AS (PARTITION BY customer_id ORDER BY ordered_at, invoice_id)
),
eligible AS (
    SELECT DATE_DIFF('day', ordered_at, next_order) AS days_to_second
    FROM numbered
    WHERE order_number = 1
      AND ordered_at <= (SELECT MAX(ordered_at) FROM orders) - INTERVAL 180 DAY
)
SELECT days                                                                    AS within_days,
       COUNT(*)                                                                AS customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE days_to_second <= days) / COUNT(*), 1)
                                                                               AS returned_pct
FROM eligible CROSS JOIN (VALUES (30), (60), (90), (120), (180)) AS t(days)
GROUP BY days ORDER BY days;
