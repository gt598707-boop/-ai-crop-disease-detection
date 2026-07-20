import sqlite3


# Database Connection
conn = sqlite3.connect("farmers.db")

cursor = conn.cursor()


# Farmers Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS farmers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    mobile TEXT,
    email TEXT,
    password TEXT
)
""")


# History Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    crop TEXT,
    disease TEXT,
    accuracy TEXT,
    date TEXT
)
""")


# Save changes
conn.commit()


# Close Database
conn.close()


print("Database tables ready.")