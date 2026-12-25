# KPI report: Chinook music store

## Load reconciliation

Source revenue 2328.6 = warehouse revenue 2328.6; 412 invoices and 2240 invoice lines loaded; 0 orphan fact rows.

## Headline

| Revenue | Orders | Customers | Units | Avg order value | Revenue per customer |
|---|---|---|---|---|---|
| 2328.6 | 412 | 59 | 2240 | 5.65 | 39.47 |

## Revenue by year

|   year |   revenue |   orders |   growth_pct |
|-------:|----------:|---------:|-------------:|
|   2021 |    449.46 |       83 |        nan   |
|   2022 |    481.45 |       83 |          7.1 |
|   2023 |    469.58 |       83 |         -2.5 |
|   2024 |    477.53 |       83 |          1.7 |
|   2025 |    450.58 |       80 |         -5.6 |

## Top genres

| genre              |   revenue |   share_pct |
|:-------------------|----------:|------------:|
| Rock               |    826.65 |        35.5 |
| Latin              |    382.14 |        16.4 |
| Metal              |    261.36 |        11.2 |
| Alternative & Punk |    241.56 |        10.4 |
| TV Shows           |     93.53 |         4   |
| Jazz               |     79.2  |         3.4 |
| Blues              |     60.39 |         2.6 |
| Drama              |     57.71 |         2.5 |

![genres](genres.png)

## Top countries

| country        |   customers |   revenue |   revenue_per_customer |
|:---------------|------------:|----------:|-----------------------:|
| USA            |          13 |    523.06 |                  40.24 |
| Canada         |           8 |    303.96 |                  37.99 |
| France         |           5 |    195.1  |                  39.02 |
| Brazil         |           5 |    190.1  |                  38.02 |
| Germany        |           4 |    156.48 |                  39.12 |
| United Kingdom |           3 |    112.86 |                  37.62 |
| Czech Republic |           2 |     90.24 |                  45.12 |
| Portugal       |           2 |     77.24 |                  38.62 |
| India          |           2 |     75.26 |                  37.63 |
| Chile          |           1 |     46.62 |                  46.62 |

![countries](countries.png)

## Sales representatives

| sales_rep     |   customers |   revenue |   avg_order_value |
|:--------------|------------:|----------:|------------------:|
| Jane Peacock  |          21 |    833.04 |              5.71 |
| Margaret Park |          20 |    775.4  |              5.54 |
| Steve Johnson |          18 |    720.16 |              5.72 |

## Media types

| media_type                  |   units |   revenue |
|:----------------------------|--------:|----------:|
| MPEG audio file             |    1976 |   1956.24 |
| Protected MPEG-4 video file |     111 |    220.89 |
| Protected AAC audio file    |     146 |    144.54 |
| Purchased AAC audio file    |       4 |      3.96 |
| AAC audio file              |       3 |      2.97 |

## Cohort retention (% of each first-purchase year still buying N years later)

|   cohort |   0 |    1 |    2 |     3 |     4 |
|---------:|----:|-----:|-----:|------:|------:|
|     2021 | 100 | 71.7 | 80.4 |  78.3 |  71.7 |
|     2022 | 100 | 76.9 | 84.6 | 100   | nan   |

## RFM segments

| segment         |   customers |   revenue |   avg_recency_days |
|:----------------|------------:|----------:|-------------------:|
| Needs attention |          16 |     645.9 |              169.6 |
| At risk         |          15 |     586.3 |              355.9 |
| Loyal           |          14 |     539.7 |               65.5 |
| Champions       |           8 |     328   |               64.9 |
| Lapsed          |           6 |     228.7 |              477.7 |

