import sqlite3

import pytest

from src.database import Database


@pytest.fixture
def db(config):
    database = Database(config)
    yield database
    database.close()


def test_select_and_with_queries_work(db):
    query = "SELECT city, COUNT(*) FROM customers GROUP BY city ORDER BY city"
    expected = [("Ankara", 2), ("Kayseri", 2), ("İzmir", 1)]
    assert db.execute_query(query)["data"] == expected
    assert db.execute_query(f"WITH x AS ({query}) SELECT * FROM x")["data"] == expected


@pytest.mark.parametrize("query", [
    "DELETE FROM customers",
    "DROP TABLE customers",
    "WITH x AS (SELECT id FROM customers) DELETE FROM customers WHERE id IN (SELECT id FROM x)",
    "SELECT 1; DELETE FROM customers",
])
def test_writes_are_blocked(db, config, query):
    assert "SQL Hatası" in db.execute_query(query)
    conn = sqlite3.connect(config["database"])
    assert conn.execute("SELECT COUNT(*) FROM customers").fetchone() == (5,)
    conn.close()


def test_connection_itself_is_read_only(db):
    """İzin kontrolü olmasa bile bağlantı yazmaya kapalı olmalı."""
    db.conn.set_authorizer(lambda *args: sqlite3.SQLITE_OK)
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        db.conn.execute("DELETE FROM customers")


@pytest.mark.parametrize("query", [
    "SELECT password_hash FROM customers",
    "SELECT PASSWORD_HASH AS x FROM customers",
    "SELECT * FROM customers",
    "SELECT name FROM customers WHERE password_hash LIKE 'o%'",
    "WITH x AS (SELECT password_hash AS y FROM customers) SELECT y FROM x",
    "SELECT sql FROM sqlite_master",
])
def test_hidden_columns_cannot_be_read(db, query):
    assert "SQL Hatası" in db.execute_query(query)


def test_hidden_columns_are_not_in_schema(db):
    assert "password_hash" not in str(db.get_schema())
    assert "email (TEXT)" in db.get_schema()["customers"]


def test_long_query_is_stopped(config):
    db = Database({**config, "query_timeout_seconds": 0.2})
    endless = "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT COUNT(*) FROM n"
    assert "süre sınırını" in db.execute_query(endless)
    assert db.execute_query("SELECT 1")["data"] == [(1,)]
    db.close()


def test_row_limit(config):
    db = Database({**config, "max_rows": 3})
    result = db.execute_query("SELECT id FROM orders")
    assert len(result["data"]) == 3 and result["truncated"]
    db.close()
