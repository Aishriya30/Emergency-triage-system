import sqlite3

conn = sqlite3.connect("hospital.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    age INTEGER,
    heart_rate INTEGER,
    bp INTEGER,
    oxygen REAL,
    temperature REAL,
    pain_score INTEGER,
    predicted_triage INTEGER,
    visit_time DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

cur.execute("""
INSERT OR IGNORE INTO users (username, password)
VALUES ('admin', 'admin123')
""")

conn.commit()
conn.close()

print("Database ready")
