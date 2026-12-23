# AI-Powered Clinical Decision Support System (CDSS)

**Version:** v2.6.0-PRO | **Status:** Demonstration Build (Education & Portfolio)

---

## Project Overview

The **Clinical Decision Support System (CDSS)** is a full-stack web application built with a **Python (Flask + scikit-learn)** backend and a **Vanilla JavaScript** frontend for clinical decision support. It collects patient-reported symptoms and vital signs, runs a **Random Forest** classifier (`scikit-learn`), and generates structured medical prescriptions with secure history management and single-page PDF export.

> **Disclaimer:** This build is for **education and demonstration only**. It is not a medical device and must not be used for real medical diagnosis or treatment.

---

## Features

### Patient Intake System
- **Patient Information Panel:** Collects Patient Name, Patient ID, DOB, clinical vitals (BP, Temperature, Weight), and a high-visibility Known Allergies field.
- **Demo Profiles:** Dynamic JavaScript helper generates anonymous sample patient data for testing.

### Diagnostic Flow
- **Symptom Checker:** Validated symptom inputs with real-time feedback (`utils/validators.py`).
- **ML Inference:** 11-feature Random Forest classifier (`model.pkl`) with probability-based confidence scoring (`services/model_service.py`).
- **Clinical Mapping:** Maps predicted conditions to suggested medications, dosage, and follow-up instructions.

### History & PDF Prescriptions
- **User-Isolated Clinical History:** Authenticated history endpoints (`GET /api/history`) scoped to the logged-in user, with record deletion and history clearing.
- **PDF Generation:** Server-side archival PDFs via `FPDF2` (`GET /api/download_prescription`) and client-side printable A4 views via `jsPDF` + `html2canvas`.

### UI / UX
- Light/Dark theme engine with accent color options, Sidebar/Topbar layout switching, and Font Awesome 6+ iconography.

---

## System Architecture

```text
Browser (Jinja2 templates + static JS/CSS)
        │
        │  Same-origin session-gated requests
        ▼
Flask Application Factory (app.py)
  ├── Auth Blueprint    → /login, /register, /logout, /init-admin
  ├── Main Blueprint    → UI views (/, /history, /profile, /settings, /help)
  ├── Predict Blueprint → /predict, /save_prescription
  └── API Blueprint     → /api/history, /api/profile, /api/download_prescription
        ▼
Services Layer
  ├── Model Service        → Random Forest inference & disease metadata
  ├── Database Service     → SQLite3 CRUD & schema initialization
  └── Prescription Service → FPDF2 prescription PDF generation
        ▼
Data Layer (cdss.db, model.pkl, dataset/symptoms.csv, prescriptions/)
```

---

## Tech Stack

| Area | Stack |
|---|---|
| **Backend** | Python 3.x, Flask 3, Flask-Login, Flask-Caching |
| **Machine Learning** | scikit-learn (RandomForestClassifier), pandas, NumPy |
| **Database** | SQLite3 |
| **PDF Generation** | FPDF2 (server), jsPDF & html2canvas (client) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript (ES6+) |
| **Auth & Security** | Werkzeug password hashing, Flask session cookies, per-user record isolation |

---

## Getting Started

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Retrain the model
```bash
python model/train_model.py
```

### 3. Start the application
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser. Visit `/init-admin` once if needed to seed the demo account (`JohnDoe` / `john123`).

---

## Author

**Ravigovinda Bhat M** — AI/ML Internship Project