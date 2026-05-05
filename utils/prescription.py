import sqlite3

def get_prescription(disease_name, db_path="cdss.db"):
    """
    Fetches the medicine, dosage, and notes for a given disease from the database.
    
    Args:
        disease_name (str): The name of the predicted disease.
        db_path (str): Path to the SQLite database.
        
    Returns:
        tuple: (medicine, dosage, notes)
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT medicine_name, dosage, notes 
            FROM medicines 
            JOIN diseases ON diseases.id = medicines.disease_id
            WHERE diseases.name = ?
        """, (disease_name,))

        result = cursor.fetchone()
        conn.close()

        if result:
            return result
        else:
            return "N/A", "N/A", "N/A"
            
    except Exception as e:
        print(f"Error fetching prescription: {e}")
        return "N/A", "N/A", "N/A"

def generate_prescription(disease, medicine, dosage, notes):
    return f"""
=== Clinical Prescription ===

Disease: {disease}

Medication:
- {medicine}
- Dosage: {dosage}

Advice:
- {notes}

General Instructions:
- Take proper rest
- Stay hydrated
- Follow dosage strictly
"""
