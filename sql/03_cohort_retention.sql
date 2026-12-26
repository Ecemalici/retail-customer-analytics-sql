-- Of the customers who first bought in month X, what share ordered again N months later?
WITH activity AS (
    SELECT DISTINCT customer_id, DATE_TRUNC('month', ordered_at) AS month
    FROM transactions WHERE ordered_at < DATE '2011-12-01'
),
cohorts AS (
    SELECT customer_id, month, MIN(month) OVER (PARTITION BY customer_id) AS cohort
    FROM activity
),
counts AS (
    SELECT cohort, DATE_DIFF('month', cohort, month) AS months_later,
           COUNT(*) AS active
    FROM cohorts GROUP BY ALL
)
SELECT STRFTIME(cohort, '%Y-%m')                                               AS cohort,
       FIRST_VALUE(active) OVER w                                              AS cohort_size,
       months_later,
       ROUND(100.0 * active / FIRST_VALUE(active) OVER w, 1)                   AS retained_pct
FROM counts
WINDOW w AS (PARTITION BY cohort ORDER BY months_later)
ORDER BY cohort, months_later;
