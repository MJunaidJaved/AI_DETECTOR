import sqlite3

conn = sqlite3.connect("dummy.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM events ORDER BY id DESC LIMIT 5")
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()
