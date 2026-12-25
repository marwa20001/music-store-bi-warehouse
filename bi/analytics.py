"""KPI queries on the star schema. Each function returns a pandas DataFrame."""

from __future__ import annotations

import sqlite3

import pandas as pd


def q(conn: sqlite3.Connection, sql: str, params=()) -> pd.DataFrame:
    return pd.read_sql_query(sql, conn, params=params)


def headline(conn) -> dict:
    row = q(conn, """
        SELECT ROUND(SUM(revenue), 2) AS revenue, COUNT(DISTINCT invoice_id) AS orders,
               COUNT(DISTINCT customer_key) AS customers, SUM(quantity) AS units
        FROM fact_sales""").iloc[0]
    out = {k: (int(v) if k != "revenue" else float(v)) for k, v in row.to_dict().items()}
    out["avg_order_value"] = round(out["revenue"] / out["orders"], 2)
    out["revenue_per_customer"] = round(out["revenue"] / out["customers"], 2)
    return out


def revenue_by_year(conn):
    return q(conn, """
        WITH y AS (
            SELECT d.year, ROUND(SUM(f.revenue), 2) AS revenue, COUNT(DISTINCT f.invoice_id) AS orders
            FROM fact_sales f JOIN dim_date d USING (date_key) GROUP BY d.year)
        SELECT year, revenue, orders,
               ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY year)) / LAG(revenue) OVER (ORDER BY year), 1)
                   AS growth_pct
        FROM y ORDER BY year""")


def top_genres(conn, n=8):
    return q(conn, """
        SELECT t.genre, ROUND(SUM(f.revenue), 2) AS revenue,
               ROUND(100.0 * SUM(f.revenue) / (SELECT SUM(revenue) FROM fact_sales), 1) AS share_pct
        FROM fact_sales f JOIN dim_track t USING (track_key)
        GROUP BY t.genre ORDER BY revenue DESC LIMIT ?""", (n,))


def revenue_by_country(conn, n=10):
    return q(conn, """
        SELECT c.country, COUNT(DISTINCT c.customer_key) AS customers, ROUND(SUM(f.revenue), 2) AS revenue,
               ROUND(SUM(f.revenue) / COUNT(DISTINCT c.customer_key), 2) AS revenue_per_customer
        FROM fact_sales f JOIN dim_customer c USING (customer_key)
        GROUP BY c.country ORDER BY revenue DESC LIMIT ?""", (n,))


def rep_performance(conn):
    return q(conn, """
        SELECT e.full_name AS sales_rep, COUNT(DISTINCT f.customer_key) AS customers,
               ROUND(SUM(f.revenue), 2) AS revenue,
               ROUND(SUM(f.revenue) / COUNT(DISTINCT f.invoice_id), 2) AS avg_order_value
        FROM fact_sales f JOIN dim_employee e USING (employee_key)
        GROUP BY e.full_name ORDER BY revenue DESC""")


def media_mix(conn):
    return q(conn, """
        SELECT t.media_type, SUM(f.quantity) AS units, ROUND(SUM(f.revenue), 2) AS revenue
        FROM fact_sales f JOIN dim_track t USING (track_key)
        GROUP BY t.media_type ORDER BY revenue DESC""")


def cohort_retention(conn) -> pd.DataFrame:
    """Share of each first-purchase-year cohort that bought again in later years."""
    df = q(conn, """
        WITH orders AS (
            SELECT DISTINCT f.customer_key, d.year FROM fact_sales f JOIN dim_date d USING (date_key)),
        first AS (SELECT customer_key, MIN(year) AS cohort FROM orders GROUP BY customer_key)
        SELECT first.cohort, orders.year - first.cohort AS years_since, COUNT(*) AS customers
        FROM orders JOIN first USING (customer_key)
        GROUP BY first.cohort, years_since""")
    table = df.pivot(index="cohort", columns="years_since", values="customers").fillna(0)
    pct = (table.div(table[0], axis=0) * 100).round(1)
    last_year = int((df["cohort"] + df["years_since"]).max())
    for cohort in pct.index:  # years after the data ends are unknown, not zero
        for k in pct.columns:
            if cohort + k > last_year:
                pct.loc[cohort, k] = float("nan")
    return pct


def rfm(conn, as_of: str | None = None) -> pd.DataFrame:
    """Recency, frequency, monetary scores (1 to 4 quartiles) and a named segment."""
    df = q(conn, """
        SELECT f.customer_key, c.full_name, c.country, MAX(d.full_date) AS last_order,
               COUNT(DISTINCT f.invoice_id) AS frequency, ROUND(SUM(f.revenue), 2) AS monetary
        FROM fact_sales f JOIN dim_date d USING (date_key) JOIN dim_customer c USING (customer_key)
        GROUP BY f.customer_key""")
    ref = pd.Timestamp(as_of) if as_of else pd.to_datetime(df["last_order"]).max() + pd.Timedelta(days=1)
    df["recency_days"] = (ref - pd.to_datetime(df["last_order"])).dt.days

    def score(s, ascending):
        ranks = s.rank(method="first", ascending=ascending)
        return pd.qcut(ranks, 4, labels=[1, 2, 3, 4]).astype(int)

    df["R"] = score(df["recency_days"], ascending=False)
    df["F"] = score(df["frequency"], ascending=True)
    df["M"] = score(df["monetary"], ascending=True)

    def segment(r):
        if r.R >= 3 and r.F >= 3 and r.M >= 3:
            return "Champions"
        if r.R >= 3 and r.F >= 2:
            return "Loyal"
        if r.R <= 2 and r.F >= 3:
            return "At risk"
        if r.R <= 1:
            return "Lapsed"
        return "Needs attention"

    df["segment"] = df.apply(segment, axis=1)
    return df
