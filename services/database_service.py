import sqlite3
import json
import os
from datetime import datetime
from utils.logger import logger
from utils.helpers import time_function

# Resolve the project root directory relative to this file so that
# paths work regardless of the current working directory.
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PRESCRIPTIONS_DIR = os.path.join(_PROJECT_ROOT, "prescriptions")

class DatabaseService:
    def __init__(self, db_path="cdss.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the SQLite database and creates tables if they don't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS predictions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        symptoms TEXT NOT NULL,
                        predicted_disease TEXT NOT NULL,
                        confidence REAL NOT NULL,
                        medicine TEXT,
                        dosage TEXT,
                        prescription TEXT,
                        general_instructions TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                # Migration: Add patient info columns
                columns_to_add = [
                    ("user_id", "INTEGER"),
                    ("patient_name", "TEXT"),
                    ("patient_id", "TEXT"),
                    ("patient_dob", "TEXT"),
                    ("patient_weight", "TEXT"),
                    ("patient_bp", "TEXT"),
                    ("patient_temp", "TEXT"),
                    ("patient_allergies", "TEXT")
                ]
                for col_name, col_type in columns_to_add:
                    try:
                        conn.execute(f"ALTER TABLE predictions ADD COLUMN {col_name} {col_type}")
                    except sqlite3.OperationalError:
                        pass # Column already exists
                
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
            logger.info("Database initialized successfully.")
        except Exception as e:
            logger.exception(f"Database Init Error: {e}")

    @time_function
    def get_user_by_username(self, username):
        """Fetches a user record by username."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.exception(f"Error fetching user {username}: {e}")
            return None

    @time_function
    def get_user_by_id(self, user_id):
        """Fetches a user record by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            logger.exception(f"Error fetching user ID {user_id}: {e}")
            return None

    @time_function
    def create_user(self, username, password_hash):
        """Creates a new user record."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
                conn.commit()
            return True
        except Exception as e:
            logger.exception(f"Error creating user {username}: {e}")
            return False

    @time_function
    def save_prescription(self, data, user_id=None):
        """Inserts a new prediction record into the database and generates a PDF file."""
        try:
            symptoms_json = json.dumps(data.get("symptoms", {}))
            disease = data.get("predicted_disease", "Prescription")
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{disease.replace(' ', '_')}_{timestamp_str}.pdf"
            os.makedirs(_PRESCRIPTIONS_DIR, exist_ok=True)
            output_path = os.path.join(_PRESCRIPTIONS_DIR, filename)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO predictions (
                        user_id, symptoms, predicted_disease, confidence, medicine, dosage, 
                        prescription, general_instructions, patient_name, patient_id, 
                        patient_dob, patient_weight, patient_bp, patient_temp, patient_allergies
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_id,
                    symptoms_json,
                    data.get("predicted_disease"),
                    data.get("confidence"),
                    data.get("medicine", "N/A"),
                    data.get("dosage", "N/A"),
                    data.get("prescription", "N/A"),
                    data.get("general_instructions", "N/A"),
                    data.get("patient_name", "Anonymous"),
                    data.get("patient_id", "N/A"),
                    data.get("patient_dob", "N/A"),
                    data.get("patient_weight", "N/A"),
                    data.get("patient_bp", "N/A"),
                    data.get("patient_temp", "N/A"),
                    data.get("patient_allergies", "None")
                ))
                new_id = cursor.lastrowid
                conn.commit()

            # Generate and save PDF to prescriptions/ folder.
            # Import is deferred here to avoid a circular import at module load time.
            try:
                from services.prescription_service import PrescriptionService  # noqa: PLC0415
                data["id"] = new_id
                PrescriptionService.generate_pdf(data, output_path=output_path)
                logger.info(f"Prescription PDF saved to: {output_path}")
            except Exception as pdf_e:
                logger.error(f"PDF generation/save failed: {pdf_e}")

            return {"success": True, "id": new_id, "file": filename}
        except Exception as e:
            logger.exception(f"Database Save Error: {e}")
            return {"success": False, "error": str(e)}

    @time_function
    def get_history(self, user_id=None):
        """Fetches prediction records, optionally filtered by user_id, ordered by newest first."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                if user_id:
                    cursor.execute("SELECT * FROM predictions WHERE user_id = ? ORDER BY timestamp DESC", (user_id,))
                else:
                    cursor.execute("SELECT * FROM predictions ORDER BY timestamp DESC")
                rows = cursor.fetchall()
                
                history = []
                for row in rows:
                    item = dict(row)
                    try:
                        item["symptoms"] = json.loads(item["symptoms"])
                    except (json.JSONDecodeError, TypeError, ValueError):
                        item["symptoms"] = {}
                    item["date"] = item["timestamp"]
                    history.append(item)
                return history
        except Exception as e:
            logger.exception(f"Database Fetch Error: {e}")
            return []

    @time_function
    def delete_prescription(self, prediction_id, user_id=None):
        """Deletes a specific prediction record, filtered by user_id if provided."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                if user_id:
                    cur = conn.execute("DELETE FROM predictions WHERE id = ? AND user_id = ?", (prediction_id, user_id))
                else:
                    cur = conn.execute("DELETE FROM predictions WHERE id = ?", (prediction_id,))
                conn.commit()
                return cur.rowcount > 0
        except Exception as e:
            logger.exception(f"Database Delete Error (ID: {prediction_id}): {e}")
            return False

    @time_function
    def clear_history(self, user_id=None):
        """Removes records from the predictions table, optionally filtered by user_id."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                if user_id:
                    conn.execute("DELETE FROM predictions WHERE user_id = ?", (user_id,))
                else:
                    conn.execute("DELETE FROM predictions")
                conn.commit()
            return True
        except Exception as e:
            logger.exception(f"Database Clear Error: {e}")
            return False

# Global instance
db_service = DatabaseService()
