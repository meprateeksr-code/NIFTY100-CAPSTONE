# src/etl/check_schema.py

import sqlite3

conn = sqlite3.connect("db/nifty100.db")

cur = conn.cursor()

tables = cur.execute("""
SELECT name
FROM sqlite_master
WHERE type='table'
""").fetchall()

for t in tables:
    table = t[0]

    print("\n", table)
    print("-" * 50)

    cols = cur.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    for c in cols:
        print(c[1])

conn.close()