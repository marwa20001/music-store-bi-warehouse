import sqlite3

import pytest

from bi import analytics as a
from bi.etl import ReconciliationError, reconcile, run


@pytest.fixture
def dw(source, tmp_path):
    target = tmp_path / "dw.sqlite"
    checks = run(str(source), str(target))
    return sqlite3.connect(target), checks, source


def test_load_reconciles(dw):
    conn, checks, _ = dw
    assert checks["revenue_source"] == checks["revenue_warehouse"] == 10.93
    assert checks["lines_warehouse"] == 6 and checks["orphan_fact_rows"] == 0


def test_dimensions(dw):
    conn, _, _ = dw
    assert conn.execute("SELECT COUNT(*) FROM dim_date").fetchone()[0] == 514  # 2023-01-05 .. 2024-06-01
    assert conn.execute("SELECT genre FROM dim_track WHERE track_key = 3").fetchone()[0] == "Unknown"
    assert conn.execute("SELECT is_business FROM dim_customer WHERE customer_key = 2").fetchone()[0] == 1
    row = conn.execute("SELECT quarter, day_of_week FROM dim_date WHERE date_key = 20230505").fetchone()
    assert row == (2, "Friday")


def test_reconciliation_detects_tampering(dw):
    conn, _, source = dw
    conn.execute("DELETE FROM fact_sales WHERE sales_key = 1")
    with pytest.raises(ReconciliationError):
        reconcile(sqlite3.connect(source), conn)


def test_kpis(dw):
    conn, _, _ = dw
    h = a.headline(conn)
    assert h["orders"] == 5 and h["customers"] == 4 and h["revenue"] == 10.93
    years = a.revenue_by_year(conn)
    assert years["year"].tolist() == [2023, 2024]
    assert years["growth_pct"].iloc[1] == pytest.approx(round(100 * (4.97 - 5.96) / 5.96, 1))
    assert a.top_genres(conn)["genre"].iloc[0] == "Jazz"
    assert set(a.revenue_by_country(conn)["country"]) == {"Jordan", "France"}
    assert a.rep_performance(conn)["revenue"].iloc[0] == 10.93


def test_cohorts_and_rfm(dw):
    conn, _, _ = dw
    coh = a.cohort_retention(conn)
    assert coh.loc[2023, 0] == 100.0
    assert coh.loc[2023, 1] == pytest.approx(33.3)  # 1 of 3 customers from 2023 bought in 2024
    assert coh.loc[2024, 0] == 100.0 and coh.loc[2024].isna().sum() == 1  # 2025 not observed
    r = a.rfm(conn)
    assert len(r) == 4 and r[["R", "F", "M"]].isin([1, 2, 3, 4]).all().all()
    assert set(r["segment"]) <= {"Champions", "Loyal", "At risk", "Lapsed", "Needs attention"}
