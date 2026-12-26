-- Monthly revenue split into new and returning customers, with month-on-month growth.
-- December 2011 is left out because the data stops on the 9th.
WITH first_order AS (
    SELECT customer_id, DATE_TRUNC('month', MIN(ordered_at)) AS first_month
    FROM transactions GROUP BY ALL
),
monthly AS (
    SELECT DATE_TRUNC('month', t.ordered_at)                                   AS month,
           SUM(quantity * unit_price)                                          AS revenue,
           SUM(quantity * unit_price) FILTER (
               WHERE f.first_month < DATE_TRUNC('month', t.ordered_at))        AS returning_revenue,
           COUNT(DISTINCT t.customer_id)                                       AS customers,
           COUNT(DISTINCT t.invoice_id)                                        AS orders
    FROM transactions t JOIN first_order f USING (customer_id)
    WHERE t.ordered_at < DATE '2011-12-01'
    GROUP BY ALL
)
SELECT STRFTIME(month, '%Y-%m')                                                AS month,
       ROUND(revenue)                                                          AS revenue,
       customers,
       orders,
       ROUND(revenue / orders, 1)                                              AS avg_order_value,
       ROUND(100 * COALESCE(returning_revenue, 0) / revenue, 1)                AS returning_revenue_pct,
       ROUND(100 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 1)      AS growth_pct
FROM monthly
ORDER BY month;
