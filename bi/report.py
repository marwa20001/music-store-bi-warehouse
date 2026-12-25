"""Build the warehouse and write a Markdown KPI report with charts.

    python -m bi.report
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from . import analytics as a
from .etl import download, run


def bar(df, x, y, title, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.barh(df[x][::-1], df[y][::-1], color="#2b6cb0")
    ax.set_title(title)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=120)
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="data/raw/Chinook_Sqlite.sqlite")
    ap.add_argument("--warehouse", default="warehouse.sqlite")
    ap.add_argument("--out", default="results")
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(exist_ok=True)
    if not Path(args.source).exists():
        download(Path(args.source))
    checks = run(args.source, args.warehouse)
    conn = sqlite3.connect(args.warehouse)

    h = a.headline(conn)
    years, genres, countries = a.revenue_by_year(conn), a.top_genres(conn), a.revenue_by_country(conn)
    reps, media, cohorts = a.rep_performance(conn), a.media_mix(conn), a.cohort_retention(conn)
    rfm = a.rfm(conn)
    seg = rfm.groupby("segment").agg(customers=("customer_key", "count"), revenue=("monetary", "sum"),
                                     avg_recency_days=("recency_days", "mean")).round(1)
    seg = seg.sort_values("revenue", ascending=False)
    bar(genres, "genre", "revenue", "Revenue by genre", out / "genres.png")
    bar(countries, "country", "revenue", "Revenue by country (top 10)", out / "countries.png")

    md = [
        "# KPI report: Chinook music store", "",
        "## Load reconciliation", "",
        f"Source revenue {checks['revenue_source']} = warehouse revenue {checks['revenue_warehouse']}; "
        f"{checks['invoices_warehouse']} invoices and {checks['lines_warehouse']} invoice lines loaded; "
        f"{checks['orphan_fact_rows']} orphan fact rows.", "",
        "## Headline", "",
        f"| Revenue | Orders | Customers | Units | Avg order value | Revenue per customer |",
        "|---|---|---|---|---|---|",
        f"| {h['revenue']} | {h['orders']} | {h['customers']} | {h['units']} | {h['avg_order_value']} | {h['revenue_per_customer']} |",
        "", "## Revenue by year", "", years.to_markdown(index=False), "",
        "## Top genres", "", genres.to_markdown(index=False), "", "![genres](genres.png)", "",
        "## Top countries", "", countries.to_markdown(index=False), "", "![countries](countries.png)", "",
        "## Sales representatives", "", reps.to_markdown(index=False), "",
        "## Media types", "", media.to_markdown(index=False), "",
        "## Cohort retention (% of each first-purchase year still buying N years later)", "",
        cohorts.to_markdown(), "",
        "## RFM segments", "", seg.to_markdown(), "",
    ]
    (out / "kpi_report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
