import sqlite3

conn = sqlite3.connect("worldcup.db")
cur = conn.cursor()

tables = ["matches", "users", "predictions"]

for table in tables:

    print("\n" + "="*50)
    print(table.upper())
    print("="*50)

    cur.execute(f"PRAGMA table_info({table})")

    for row in cur.fetchall():
        print(row)

conn.close()