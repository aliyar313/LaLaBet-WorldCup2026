import sqlite3

conn = sqlite3.connect("worldcup.db")

cur = conn.cursor()

cur.execute("DELETE FROM users")

conn.commit()
conn.close()