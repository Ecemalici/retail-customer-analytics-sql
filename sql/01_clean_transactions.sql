-- One row per product line a known customer actually bought.
-- Drops: guest checkouts (no customer id), cancellations (invoice starts with C),
-- non-positive quantities/prices, service codes such as POST or BANK CHARGES,
-- and exact duplicate lines.
CREATE OR REPLACE TABLE transactions AS
SELECT DISTINCT
    CAST(InvoiceNo AS VARCHAR)                         AS invoice_id,
    CAST(CAST(CustomerID AS DOUBLE) AS INTEGER)        AS customer_id,
    UPPER(CAST(StockCode AS VARCHAR))                  AS item_id,
    TRIM(Description)                                  AS description,
    CAST(Quantity AS INTEGER)                          AS quantity,
    CAST(UnitPrice AS DOUBLE)                          AS unit_price,
    STRPTIME(InvoiceDate, '%m/%d/%Y %H:%M')            AS ordered_at,
    Country                                            AS country
FROM raw_transactions
WHERE CustomerID IS NOT NULL
  AND NOT STARTS_WITH(CAST(InvoiceNo AS VARCHAR), 'C')
  AND CAST(Quantity AS INTEGER) > 0
  AND CAST(UnitPrice AS DOUBLE) > 0
  AND REGEXP_MATCHES(CAST(StockCode AS VARCHAR), '^[0-9]{5}');
