"""Denemek için küçük bir satış veritabanı (example.db) oluşturur. Tüm veriler uydurmadır."""

import sqlite3
import sys
from pathlib import Path

SQL = """
CREATE TABLE customers (
    id INTEGER PRIMARY KEY, name TEXT, city TEXT, email TEXT, password_hash TEXT
);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price REAL);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    order_date TEXT
);

INSERT INTO customers VALUES
    (1, 'Ayşe', 'Kayseri', 'ayse@example.com', 'ornek-hash-1'),
    (2, 'Mehmet', 'Ankara', 'mehmet@example.com', 'ornek-hash-2'),
    (3, 'Zeynep', 'Kayseri', 'zeynep@example.com', 'ornek-hash-3'),
    (4, 'Can', 'İzmir', 'can@example.com', 'ornek-hash-4'),
    (5, 'Elif', 'Ankara', 'elif@example.com', 'ornek-hash-5');

INSERT INTO products VALUES
    (1, 'Klavye', 'Elektronik', 750),
    (2, 'Kulaklık', 'Elektronik', 1200),
    (3, 'Defter', 'Kırtasiye', 80),
    (4, 'Kahve Kupası', 'Ev', 150);

INSERT INTO orders VALUES
    (1, 1, 1, 1, '2026-01-12'),
    (2, 1, 3, 5, '2026-01-20'),
    (3, 2, 2, 1, '2026-02-03'),
    (4, 3, 3, 10, '2026-02-14'),
    (5, 4, 4, 2, '2026-03-01'),
    (6, 5, 1, 2, '2026-03-08'),
    (7, 5, 4, 1, '2026-03-08');
"""


def create(path="example.db"):
    if Path(path).exists():
        raise FileExistsError(f"{path} zaten var, üzerine yazılmadı.")
    conn = sqlite3.connect(path)
    conn.executescript(SQL)
    conn.close()


if __name__ == "__main__":
    try:
        create()
    except FileExistsError as e:
        sys.exit(str(e))
    print("example.db oluşturuldu.")
