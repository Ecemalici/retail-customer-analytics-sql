"""Run the real SQL on a tiny hand-made table where the answers are known."""
import duckdb
import pytest

from data import sql

ROWS = [
    # customer, invoice, date, quantity, price
    (1, "A", "2011-01-05", 1, 10.0), (1, "B", "2011-02-05", 1, 30.0),
    (2, "C", "2011-01-10", 2, 10.0),
    (3, "D", "2011-02-20", 1, 50.0), (3, "E", "2011-11-30", 1, 50.0),
]


@pytest.fixture
def con():
    con = duckdb.connect()
    con.execute("""CREATE TABLE transactions (customer_id INT, invoice_id VARCHAR,
                   ordered_at TIMESTAMP, quantity INT, unit_price DOUBLE)""")
    con.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?, ?)", ROWS)
    return con


def test_monthly_kpis(con):
    df = con.execute(sql("02_monthly_kpis.sql")).df().set_index("month")
    assert df.loc["2011-01", "revenue"] == 30
    assert df.loc["2011-02", "revenue"] == 80
    assert df.loc["2011-02", "returning_revenue_pct"] == 37.5  # 30 of 80


def test_cohort_retention(con):
    df = con.execute(sql("03_cohort_retention.sql")).df()
    january = df[df.cohort == "2011-01"].set_index("months_later")
    assert january.loc[0, "retained_pct"] == 100
    assert january.loc[1, "retained_pct"] == 50  # customer 1 of customers 1 and 2


def test_rfm_covers_every_customer_once(con):
    df = con.execute(sql("04_rfm_segments.sql")).df()
    assert df.customers.sum() == 3
    assert df.revenue_pct.sum() == pytest.approx(100, abs=0.5)


def test_second_order(con):
    df = con.execute(sql("05_second_order.sql")).df().set_index("within_days")
    assert df.loc[30, "returned_pct"] == 0
    assert df.loc[60, "returned_pct"] == pytest.approx(33.3)  # customer 1, after 31 days
