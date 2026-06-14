import sqlite3

db = sqlite3.connect("goatfolio.db")

db.execute("""
CREATE TABLE IF NOT EXISTS Goats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    goat_id TEXT UNIQUE,
    breed TEXT,
    gender TEXT,
    dob TEXT,
    father_id TEXT,
    mother_id TEXT,
    source TEXT
)
""")

db.commit()
db.close()

print("Goats Table Created Successfully")
