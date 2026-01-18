import sqlite3

conn = sqlite3.connect("hospital.db")
cur = conn.cursor()

cur.execute("SELECT * FROM patients")
rows = cur.fetchall()

for row in rows:
    print(row)

conn.close()
