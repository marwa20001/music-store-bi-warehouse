import sqlite3

import pytest

OLTP = """
CREATE TABLE Artist (ArtistId INTEGER PRIMARY KEY, Name TEXT);
CREATE TABLE Album (AlbumId INTEGER PRIMARY KEY, Title TEXT, ArtistId INTEGER);
CREATE TABLE Genre (GenreId INTEGER PRIMARY KEY, Name TEXT);
CREATE TABLE MediaType (MediaTypeId INTEGER PRIMARY KEY, Name TEXT);
CREATE TABLE Track (TrackId INTEGER PRIMARY KEY, Name TEXT, AlbumId INTEGER, MediaTypeId INTEGER,
                    GenreId INTEGER, Milliseconds INTEGER, UnitPrice REAL);
CREATE TABLE Employee (EmployeeId INTEGER PRIMARY KEY, FirstName TEXT, LastName TEXT, Title TEXT, Country TEXT);
CREATE TABLE Customer (CustomerId INTEGER PRIMARY KEY, FirstName TEXT, LastName TEXT, Company TEXT,
                       City TEXT, Country TEXT, SupportRepId INTEGER);
CREATE TABLE Invoice (InvoiceId INTEGER PRIMARY KEY, CustomerId INTEGER, InvoiceDate TEXT, Total REAL);
CREATE TABLE InvoiceLine (InvoiceLineId INTEGER PRIMARY KEY, InvoiceId INTEGER, TrackId INTEGER,
                          UnitPrice REAL, Quantity INTEGER);
INSERT INTO Artist VALUES (1, 'Band A'), (2, 'Band B');
INSERT INTO Album VALUES (1, 'First', 1), (2, 'Second', 2);
INSERT INTO Genre VALUES (1, 'Rock'), (2, 'Jazz');
INSERT INTO MediaType VALUES (1, 'MPEG audio file');
INSERT INTO Track VALUES (1, 'Song 1', 1, 1, 1, 180000, 0.99), (2, 'Song 2', 2, 1, 2, 240000, 1.99),
                         (3, 'Song 3', 1, 1, NULL, 200000, 0.99);
INSERT INTO Employee VALUES (3, 'Jane', 'Rep', 'Sales Support Agent', 'Canada');
INSERT INTO Customer VALUES (1, 'Ali', 'One', NULL, 'Amman', 'Jordan', 3),
                            (2, 'Sara', 'Two', 'Acme', 'Paris', 'France', 3),
                            (3, 'Omar', 'Three', NULL, 'Irbid', 'Jordan', 3),
                            (4, 'Lina', 'Four', NULL, 'Lyon', 'France', 3);
INSERT INTO Invoice VALUES (1, 1, '2023-01-05 00:00:00', 2.98), (2, 2, '2023-03-10 00:00:00', 1.99),
                           (3, 1, '2024-02-01 00:00:00', 0.99), (4, 3, '2024-06-01 00:00:00', 3.98),
                           (5, 4, '2023-07-07 00:00:00', 0.99);
INSERT INTO InvoiceLine VALUES (1, 1, 1, 0.99, 1), (2, 1, 2, 1.99, 1), (3, 2, 2, 1.99, 1),
                               (4, 3, 3, 0.99, 1), (5, 4, 2, 1.99, 2), (6, 5, 1, 0.99, 1);
"""


@pytest.fixture
def source(tmp_path):
    p = tmp_path / "oltp.sqlite"
    c = sqlite3.connect(p)
    c.executescript(OLTP)
    c.commit()
    c.close()
    return p
