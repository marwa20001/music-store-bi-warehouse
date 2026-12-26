# Music Store BI Warehouse

An end-to-end business intelligence project: **extract** sales data from an operational (OLTP) database, **transform** it into a **star schema**, **load** it into a warehouse, **reconcile** the load against the source, and answer business questions with SQL: revenue trends, genre and country mix, sales-rep performance, cohort retention and RFM customer segmentation.

## Data

The [Chinook sample database](https://github.com/lerocha/chinook-database) (SQLite), a widely used teaching database for a digital music store: 59 customers in 24 countries, 3,503 tracks, 412 invoices and 2,240 invoice lines from 2021 to 2025. Chinook's transactions are generated sample data, not a real company's sales, so the figures below show the method, not market facts. The ETL downloads the file on first run; it is not committed here. Chinook is copyright Luis Rocha and released under the MIT License.

## Star schema

```
                    dim_date (date_key yyyymmdd, year, quarter, month, weekday, weekend flag)
                         │
dim_customer ─── fact_sales (one row per invoice line: quantity, unit_price, revenue) ─── dim_track
(city, country,          │                                                       (track, album, artist,
 business flag, rep)     │                                                        genre, media type, minutes)
                    dim_employee (sales support rep)
```

Design choices:

* **Grain**: one invoice line, the most detailed level, so any total can be rolled up without double counting.
* **Date dimension** generated for every calendar day in range, with quarter, weekday and weekend flags for time analysis.
* **Missing genre** mapped to `Unknown` instead of dropping rows; tracks without a genre still count in revenue.
* **Reconciliation gate**: the load fails unless warehouse revenue, invoice count and line count equal the source exactly and no fact row points to a missing dimension.

## Results

Load check: source revenue 2,328.60 = warehouse revenue 2,328.60; 412 invoices and 2,240 lines; 0 orphan rows.

| Revenue | Orders | Customers | Avg order value | Revenue per customer |
|---|---|---|---|---|
| 2,328.60 | 412 | 59 | 5.65 | 39.47 |

* **Trend**: revenue is flat at 450 to 481 per year (growth between -5.6% and +7.1%) with almost exactly 83 orders a year, a sign of the generated data.
* **Genre mix**: Rock is 35.5% of revenue; Rock, Latin, Metal and Alternative & Punk together are 73.5%.
* **Countries**: the USA (13 customers) and Canada (8) bring 35.5% of revenue, while revenue per customer is similar everywhere (about 38 to 46).
* **Sales reps**: three reps with 18 to 21 customers each; revenue differences follow customer count, average order value is nearly equal (5.54 to 5.72).
* **Media**: MPEG audio is 84% of revenue; video is only 111 units but 9.5% of revenue because of its higher price.
* **Cohort retention**: 72 to 80% of 2021's first-time buyers bought again in each later year (unobserved future years are left blank, not zero).
* **RFM**: 8 Champions (recent, frequent, high spend) and 15 At-risk customers (frequent buyers who have not bought for about a year on average); the at-risk group holds 586 of revenue and is the obvious target for a win-back campaign.

Full tables: [`results/kpi_report.md`](results/kpi_report.md).

![genres](results/genres.png)

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m bi.report        # downloads Chinook, builds warehouse.sqlite, writes results/
pytest -q                  # 5 tests on a small hand-built OLTP database
```

The warehouse is a plain SQLite file, so it opens directly in Power BI, Tableau (via ODBC) or DBeaver:

```sql
SELECT d.year, t.genre, ROUND(SUM(f.revenue), 2) AS revenue
FROM fact_sales f JOIN dim_date d USING (date_key) JOIN dim_track t USING (track_key)
GROUP BY d.year, t.genre ORDER BY d.year, revenue DESC;
```

## Layout

```
sql/schema.sql   star schema DDL with keys and indexes
bi/etl.py        extract, transform, load, reconcile
bi/analytics.py  KPI queries (window functions, CTEs), cohort table, RFM scoring
bi/report.py     Markdown report and charts
tests/           ETL, reconciliation failure, every KPI on known numbers
```

## Limitations

* Full reload on each run; an incremental load (new invoices only, slowly changing customer dimension) is the next step for a real system.
* RFM quartiles on 59 customers are coarse; segment boundaries would need business review.

## License

MIT
