import sqlite3

# Connect (creates file if not exists)
db = sqlite3.connect("goatfolio.db")

cursor = db.cursor()

# Create Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    email TEXT,
    password TEXT
)
""")

# Optional: You can add more tables later (example Goat table)
cursor.execute("""
CREATE TABLE IF NOT EXISTS Goats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    breed TEXT,
    owner_username TEXT
)
""")

# Save changes
db.commit()

# Close connection
db.close()

print("Database Created Successfully")
