-- Star schema: one fact table at invoice-line grain, four dimensions.
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_track;
DROP TABLE IF EXISTS dim_employee;

CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,   -- yyyymmdd
    full_date    TEXT NOT NULL,
    year         INTEGER NOT NULL,
    quarter      INTEGER NOT NULL,
    month        INTEGER NOT NULL,
    month_name   TEXT NOT NULL,
    day_of_week  TEXT NOT NULL,
    is_weekend   INTEGER NOT NULL
);

CREATE TABLE dim_employee (
    employee_key INTEGER PRIMARY KEY,
    full_name    TEXT NOT NULL,
    title        TEXT,
    country      TEXT
);

CREATE TABLE dim_customer (
    customer_key   INTEGER PRIMARY KEY,
    full_name      TEXT NOT NULL,
    company        TEXT,
    city           TEXT,
    country        TEXT,
    is_business    INTEGER NOT NULL,
    support_rep_key INTEGER REFERENCES dim_employee(employee_key)
);

CREATE TABLE dim_track (
    track_key    INTEGER PRIMARY KEY,
    track_name   TEXT NOT NULL,
    album        TEXT,
    artist       TEXT,
    genre        TEXT,
    media_type   TEXT,
    duration_min REAL
);

CREATE TABLE fact_sales (
    sales_key     INTEGER PRIMARY KEY,
    invoice_id    INTEGER NOT NULL,
    date_key      INTEGER NOT NULL REFERENCES dim_date(date_key),
    customer_key  INTEGER NOT NULL REFERENCES dim_customer(customer_key),
    track_key     INTEGER NOT NULL REFERENCES dim_track(track_key),
    employee_key  INTEGER REFERENCES dim_employee(employee_key),
    quantity      INTEGER NOT NULL,
    unit_price    REAL NOT NULL,
    revenue       REAL NOT NULL
);

CREATE INDEX idx_fact_date ON fact_sales(date_key);
CREATE INDEX idx_fact_customer ON fact_sales(customer_key);
CREATE INDEX idx_fact_track ON fact_sales(track_key);
