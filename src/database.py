import sqlite3
import time
from pathlib import Path

from src.config import load_config


class Database:
    def __init__(self, config=None):
        self.config = config or load_config()

        if self.config["type"] != "sqlite":
            raise ValueError("Bu örnek için sadece SQLite desteklenmektedir.")

        path = Path(self.config["database"])
        if not path.exists():
            raise FileNotFoundError(
                f"{path} bulunamadı. Örnek veritabanı için: python create_example_db.py"
            )

        # mode=ro: sorgu nasıl yazılırsa yazılsın veritabanı yazmaya izin vermez
        self.conn = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
        self.hidden_columns = {c.lower() for c in self.config["hidden_columns"]}
        self.schema = self._read_schema()
        # Şema okunduktan sonra, LLM'in yazdığı sorgular için izinleri kısıtla
        self.conn.set_authorizer(self._authorize)

    def _read_schema(self):
        """
        Tablo isimlerini VE sütun tiplerini çeker, gizli sütunları atlar.
        Örnek Çıktı: {'Users': ['id (INTEGER)', 'name (TEXT)']}
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        schema = {}
        for (table,) in cursor.fetchall():
            quoted = table.replace('"', '""')
            # PRAGMA table_info sütunları: (cid, name, type, notnull, dflt_value, pk)
            columns = cursor.execute(f'PRAGMA table_info("{quoted}")').fetchall()
            schema[table] = [
                f"{col[1]} ({col[2]})"
                for col in columns
                if col[1].lower() not in self.hidden_columns
            ]
        return schema

    def _authorize(self, action, arg1, arg2, db_name, source):
        """SQLite her sorguyu hazırlarken buraya sorar. Yalnızca okumaya izin verir."""
        if action == sqlite3.SQLITE_READ:
            # arg1: tablo, arg2: sütun
            if arg1.lower().startswith("sqlite_") or (arg2 or "").lower() in self.hidden_columns:
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE):
            return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY

    def get_schema(self):
        return self.schema

    def execute_query(self, query):
        """Sadece okuma sorgularını, süre ve satır sınırıyla çalıştırır."""
        if not query.strip().upper().startswith(("SELECT", "WITH")):
            return "SQL Hatası: Güvenlik nedeniyle sadece SELECT sorguları desteklenmektedir."

        timeout = self.config["query_timeout_seconds"]
        max_rows = self.config["max_rows"]
        deadline = time.monotonic() + timeout
        # SQLite belirli aralıklarla bu fonksiyonu çağırır, True dönerse sorguyu durdurur
        self.conn.set_progress_handler(lambda: time.monotonic() > deadline, 10_000)

        try:
            cursor = self.conn.execute(query)
            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchmany(max_rows + 1)
            return {
                "columns": columns,
                "data": rows[:max_rows],
                "truncated": len(rows) > max_rows,
            }
        except Exception as e:
            if "interrupted" in str(e):
                return f"SQL Hatası: Sorgu {timeout} saniyelik süre sınırını aştı."
            return f"SQL Hatası: {e}"
        finally:
            self.conn.set_progress_handler(None, 0)

    def close(self):
        self.conn.close()
