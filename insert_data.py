import sqlite3

conn = sqlite3.connect("cdss.db")
cursor = conn.cursor()

# Insert diseases
diseases = [
    ("Viral Fever",),
    ("Dengue",),
    ("Common Cold",),
    ("Flu",),
    ("Food Poisoning",),
    ("Malaria",),
    ("Bronchitis",)
]

cursor.executemany("INSERT INTO diseases (name) VALUES (?)", diseases)

# Insert medicines
medicines = [
    (1, "Paracetamol", "Twice daily", "Stay hydrated"),
    (2, "ORS + Paracetamol", "Twice daily", "Consult doctor"),
    (3, "Cough Syrup", "Once daily", "Rest well"),
    (4, "Antiviral meds", "As prescribed", "Take rest"),
    (5, "ORS", "After meals", "Avoid outside food"),
    (6, "Antimalarial drugs", "As prescribed", "Complete course"),
    (7, "Bronchodilators", "Twice daily", "Avoid cold exposure")
]

cursor.executemany("""
INSERT INTO medicines (disease_id, medicine_name, dosage, notes)
VALUES (?, ?, ?, ?)
""", medicines)

conn.commit()
conn.close()

print("Data inserted successfully!")
