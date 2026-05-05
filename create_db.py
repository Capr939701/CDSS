import sqlite3

conn = sqlite3.connect("cdss.db")
cursor = conn.cursor()

# Create Diseases table
cursor.execute("""
CREATE TABLE IF NOT EXISTS diseases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)
""")

# Create Medicines table
cursor.execute("""
CREATE TABLE IF NOT EXISTS medicines (
    disease_id INTEGER,
    medicine_name TEXT,
    dosage TEXT,
    notes TEXT
)
""")

conn.commit()
conn.close()

print("Database created successfully!")