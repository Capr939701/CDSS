# AI-Powered Clinical Decision Support System (CDSS)

**Version:** v2.6.0-PRO | **Build:** May 2026 | **Status:** Active development (Hardened)

---

## Project overview

The **Clinical Decision Support System (CDSS)** is a professional-grade Flask web application designed for clinical decision support. It collects patient-reported symptoms and vital signs, runs a **Random Forest** classifier, and generates structured medical prescriptions. The system features a robust patient intake workflow, secure history management, and high-fidelity PDF generation.

This build is for **education and demonstration only**. It is not a medical device and must not be used for real medical diagnosis.

---

## Objectives

- **Patient Intake:** Capture comprehensive patient demographics and vitals (BP, Temp, Weight).
- **Disease Prediction:** Identify conditions using binary symptom inputs and ML inference.
- **Clinical Documentation:** Generate professional, single-page medical prescriptions.
- **Data Persistence:** Securely store patient clinical records in a relational database.
- **Workflow Management:** Provide a seamless experience from intake to history tracking.

---

## Features

### Patient intake system
- **Patient Information Panel:** Collects Legal Name, Patient ID, DOB, and clinical vitals.
- **Automated Demo Profiles:** Dynamic JS engine generates random, anonymous patient data for demonstration.
- **Allergy Tracking:** Integrated high-visibility "Known Allergies" field for clinical safety.
- **Demonstration Disclaimer:** Persistent non-production notice on all intake forms.

### Diagnostic flow
- **Symptom Checker:** 15 validated symptom fields with real-time feedback.
- **Model Inference:** 11-feature RandomForest classifier with probability-based confidence scoring.
- **Clinical Mapping:** Automatically maps predictions to suggested medications and advice.
- **Auto-Persistence:** All intake data + diagnostic results are bundled and saved to history.

### History & records
- **Clinical History:** Secure access to past records via `GET /api/history`.
- **View Modal:** Enhanced popup showing full patient vitals and demographics alongside the diagnosis.
- **PDF Generation:** 
  *   **Frontend:** Optimized `jsPDF` + `html2canvas` engine with high-contrast mode for perfect single-page A4 printing.
  *   **Backend:** `FPDF2` based official downloads for archival purposes.
- **Management:** Individual record deletion and bulk history clearing with confirmation.

### UI / UX
- **Theme Engine:** Light/Dark modes with dynamic accent color selectors.
- **Layout Control:** Sidebar and Topbar navigation modes.
- **Clinical Aesthetics:** Modern, high-contrast typography and icon-driven interface (Font Awesome 6+).

---

## System architecture

```
Browser (templates + static JS/CSS)
        │
        │  Same-origin requests; Session-gated
        │  JSON APIs via static/js/cdss_api.js
        ▼
Flask Application Factory
  ├── Auth Blueprint    → Login/Logout, Init-Admin
  ├── Main Blueprint    → UI Page rendering
  ├── Predict Blueprint → Prediction engine + Intake save
  └── API Blueprint     → History, Profile, and PDF handlers
        ▼
Services Layer
  ├── Model Service     → ML Inference & Disease Metadata
  ├── Database Service  → SQLite CRUD with Patient Schema
  └── Prescription Serv → PDF generation (FPDF)
        ▼
Data Layer (cdss.db, model.pkl, prescriptions/)
```

---

## Technologies

| Area | Stack |
|------|--------|
| **Backend** | Python 3.x, Flask, Flask-Login, Flask-Caching |
| **Machine Learning** | scikit-learn, pandas, NumPy |
| **Database** | SQLite3 with automated schema migrations |
| **PDF Generation** | FPDF2 (Server), jsPDF & html2canvas (Client) |
| **Frontend** | HTML5, CSS3 (Vanilla), Vanilla JavaScript (ES6+) |
| **Security** | Werkzeug Hashing, Session Cookies, User Isolation |

---

## Recent fixes & updates (May 2026)

- **Security Hardening:** Implemented strict user data isolation in API handlers (`/api/history`, `/api/download_prescription`). Users can no longer access records belonging to other accounts.
- **Demonstration Mode:** Prefilled the Login and Registration portals with demonstration credentials (**JohnDoe** / **john123**) for easier presentation flow.
- **Portal Optimization:** Simplified the registration workflow for demonstration by redirecting "Register Now" directly to the prefilled Login portal.
- **Database Refactoring:** Cleaned up redundant accounts and standardized the demonstration environment.

---

## How to run

### Install dependencies
```bash
pip install flask flask-login flask-caching scikit-learn pandas numpy fpdf2
```

### Start the application
```bash
python app.py
```
Default URL: **http://127.0.0.1:5000**

### Demo Credentials
| Username | Password |
| :--- | :--- |
| `JohnDoe` | `john123` |

---

## Disclaimer

This software is for **education and demonstration only**. It does not replace professional medical judgment.

---

## Author

**Ravigovinda Bhat M**  
AI/ML Internship Project

---

## Acknowledgements

- scikit-learn & Flask Community
- Font Awesome, jsPDF, html2canvas
- FPDF2 Library
