-- Recency / frequency / monetary scoring on the state of the data at its last day.
-- NTILE breaks ties by customer_id so the result is the same on every run.
WITH base AS (
    SELECT customer_id,
           DATE_DIFF('day', MAX(ordered_at), (SELECT MAX(ordered_at) FROM transactions)) AS recency,
           COUNT(DISTINCT invoice_id)                                          AS frequency,
           SUM(quantity * unit_price)                                          AS monetary
    FROM transactions GROUP BY ALL
),
scored AS (
    SELECT *,
           NTILE(5) OVER (ORDER BY recency DESC, customer_id)                  AS r,
           NTILE(5) OVER (ORDER BY monetary, customer_id)                      AS m
    FROM base
),
segmented AS (
    SELECT *,
           CASE WHEN frequency = 1 AND r >= 4             THEN 'New'
                WHEN frequency = 1                        THEN 'One order, lapsed'
                WHEN r >= 4 AND m = 5                     THEN 'Champions'
                WHEN r >= 3                               THEN 'Active repeat'
                WHEN m >= 4                               THEN 'High value, at risk'
                ELSE 'Lapsed repeat' END                                       AS segment
    FROM scored
)
SELECT segment,
       COUNT(*)                                                                AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)                      AS customers_pct,
       ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1)            AS revenue_pct,
       CAST(MEDIAN(recency) AS INTEGER)                                        AS median_days_since_order,
       ROUND(MEDIAN(monetary))                                                 AS median_spend
FROM segmented
GROUP BY segment
ORDER BY revenue_pct DESC;
