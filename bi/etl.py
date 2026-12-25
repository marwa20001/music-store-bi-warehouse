"""Extract from the Chinook OLTP database, transform, load the star schema.

    python -m bi.etl --source data/raw/Chinook_Sqlite.sqlite --target warehouse.sqlite
"""

from __future__ import annotations

import argparse
import sqlite3
import urllib.request
from datetime import date, timedelta
from pathlib import Path

SOURCE_URL = ("https://raw.githubusercontent.com/lerocha/chinook-database/master/"
              "ChinookDatabase/DataSources/Chinook_Sqlite.sqlite")
SCHEMA = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"


class ReconciliationError(RuntimeError):
    pass


def download(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        urllib.request.urlretrieve(SOURCE_URL, path)
    return path


def date_rows(start: date, end: date):
    d = start
    while d <= end:
        yield (int(d.strftime("%Y%m%d")), d.isoformat(), d.year, (d.month - 1) // 3 + 1, d.month,
               d.strftime("%B"), d.strftime("%A"), int(d.weekday() >= 5))
        d += timedelta(days=1)


def run(source: str, target: str) -> dict:
    src = sqlite3.connect(source)
    dw = sqlite3.connect(target)
    dw.executescript(SCHEMA.read_text())

    lo, hi = src.execute("SELECT MIN(date(InvoiceDate)), MAX(date(InvoiceDate)) FROM Invoice").fetchone()
    dw.executemany("INSERT INTO dim_date VALUES (?,?,?,?,?,?,?,?)",
                   date_rows(date.fromisoformat(lo), date.fromisoformat(hi)))

    dw.executemany("INSERT INTO dim_employee VALUES (?,?,?,?)", src.execute(
        "SELECT EmployeeId, FirstName || ' ' || LastName, Title, Country FROM Employee"))

    dw.executemany("INSERT INTO dim_customer VALUES (?,?,?,?,?,?,?)", src.execute(
        """SELECT CustomerId, FirstName || ' ' || LastName, Company, City, Country,
                  CASE WHEN Company IS NULL OR TRIM(Company) = '' THEN 0 ELSE 1 END, SupportRepId
           FROM Customer"""))

    dw.executemany("INSERT INTO dim_track VALUES (?,?,?,?,?,?,?)", src.execute(
        """SELECT t.TrackId, t.Name, al.Title, ar.Name, COALESCE(g.Name, 'Unknown'), m.Name,
                  ROUND(t.Milliseconds / 60000.0, 2)
           FROM Track t
           LEFT JOIN Album al ON al.AlbumId = t.AlbumId
           LEFT JOIN Artist ar ON ar.ArtistId = al.ArtistId
           LEFT JOIN Genre g ON g.GenreId = t.GenreId
           LEFT JOIN MediaType m ON m.MediaTypeId = t.MediaTypeId"""))

    dw.executemany(
        "INSERT INTO fact_sales VALUES (?,?,?,?,?,?,?,?,?)",
        src.execute(
            """SELECT il.InvoiceLineId, i.InvoiceId, CAST(strftime('%Y%m%d', i.InvoiceDate) AS INTEGER),
                      i.CustomerId, il.TrackId, c.SupportRepId, il.Quantity, il.UnitPrice,
                      ROUND(il.Quantity * il.UnitPrice, 2)
               FROM InvoiceLine il
               JOIN Invoice i ON i.InvoiceId = il.InvoiceId
               JOIN Customer c ON c.CustomerId = i.CustomerId"""))
    dw.commit()
    return reconcile(src, dw)


def reconcile(src, dw) -> dict:
    """The warehouse must agree with the source system, or the load fails."""
    src_total, src_invoices, src_lines = src.execute(
        "SELECT ROUND(SUM(Total), 2), COUNT(*), (SELECT COUNT(*) FROM InvoiceLine) FROM Invoice").fetchone()
    dw_total, dw_invoices, dw_lines = dw.execute(
        "SELECT ROUND(SUM(revenue), 2), COUNT(DISTINCT invoice_id), COUNT(*) FROM fact_sales").fetchone()
    orphans = dw.execute(
        """SELECT COUNT(*) FROM fact_sales f
           LEFT JOIN dim_date d ON d.date_key = f.date_key
           LEFT JOIN dim_customer c ON c.customer_key = f.customer_key
           LEFT JOIN dim_track t ON t.track_key = f.track_key
           WHERE d.date_key IS NULL OR c.customer_key IS NULL OR t.track_key IS NULL""").fetchone()[0]
    checks = {
        "revenue_source": src_total, "revenue_warehouse": dw_total,
        "invoices_source": src_invoices, "invoices_warehouse": dw_invoices,
        "lines_source": src_lines, "lines_warehouse": dw_lines, "orphan_fact_rows": orphans,
    }
    if abs(src_total - dw_total) > 0.01 or src_lines != dw_lines or src_invoices != dw_invoices or orphans:
        raise ReconciliationError(f"warehouse does not reconcile with source: {checks}")
    return checks


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="data/raw/Chinook_Sqlite.sqlite")
    ap.add_argument("--target", default="warehouse.sqlite")
    args = ap.parse_args(argv)
    if not Path(args.source).exists():
        download(Path(args.source))
    print(run(args.source, args.target))


if __name__ == "__main__":
    main()
