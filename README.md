# Customer retention analysis in SQL

Who keeps an online shop alive, and when do new customers come back? Four DuckDB queries on a year of real orders from a UK online retailer (18,402 orders, 4,334 customers).

## Findings

**1. A small group carries the business.** Champions are 14% of customers and 61% of revenue.

![Customers and revenue by segment](reports/segments.png)

**2. "High value, at risk" is the list to call first.** These 289 customers typically spent about £1,550 each and last ordered almost four months ago.

**3. The second order is slow.** 23% of new customers reorder within 30 days, 48% within 90 and 67% within 180. A win-back message at 30 days would reach many people who were coming back anyway.

**4. Retention holds steady after the first month.** Most cohorts stay near 20-30% active each month instead of fading to zero.

![Cohort retention](reports/cohorts.png)

## Queries

| Query | Question | SQL used |
|---|---|---|
| [02_monthly_kpis](sql/02_monthly_kpis.sql) | How much revenue comes from returning customers? | `LAG`, `FILTER` |
| [03_cohort_retention](sql/03_cohort_retention.sql) | What share of each cohort orders again? | window `MIN`, `FIRST_VALUE` |
| [04_rfm_segments](sql/04_rfm_segments.sql) | Which customers matter most? | `NTILE`, window over aggregate |
| [05_second_order](sql/05_second_order.sql) | When does the second order happen? | `LEAD`, `ROW_NUMBER` |

Results are saved as CSV in [`reports/`](reports). [Tests](tests/test_queries.py) run the same SQL on a tiny table where the answers are known.

## Run it

```bash
pip install -r requirements.txt
python src/run.py     # a few seconds
pytest
```

## Limits

- The data starts in December 2010, so that "cohort" mixes new and existing customers. That is why it looks more loyal, and why early "new customer" figures are too high.
- A quarter of order lines have no customer ID and are left out. Cancellations are removed, not netted off revenue.
- Many customers are wholesalers, so the numbers will not transfer to a consumer marketplace.

## Data

[Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), Daqing Chen, UCI Machine Learning Repository, CC BY 4.0.
