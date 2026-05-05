# AI-Powered Clinical Decision Support System (CDSS)

**Version:** v2.4.0-STABLE | **Build:** 2026 | **Status:** Active development

---

## Project overview

The **Clinical Decision Support System (CDSS)** is a Flask web application that collects patient-reported symptoms, runs a **Random Forest** classifier, and returns a predicted condition with structured prescription text. Users can save history, open records in a modal, download server-generated PDFs, and use a dashboard with optional client-side PDF export.

This build is for **education and demonstration only**. It is not a medical device and must not be used for real diagnosis or treatment.

---

## Objectives

- Predict a disease label from binary symptom inputs using machine learning
- Show confidence and templated medicine, dosage, and advice
- Persist predictions in SQLite and expose JSON APIs for the UI
- Authenticate users with Flask-Login and session cookies
- Offer PDF output (server: FPDF; client: jsPDF + html2canvas on the dashboard)

---

## Features

### Diagnostic flow

- Symptom checkboxes on the dashboard (15 fields validated by the API)
- Model inference on the **11 features** present in `model.pkl` / `dataset/symptoms.csv` (extra UI fields are ignored by the classifier but stored with saves when present)
- Confidence from `predict_proba` when available
- Auto-save to history after a successful prediction (via `/save_prescription`)

### History

- List loaded from `GET /api/history`
- View modal with details and `GET /api/download_prescription?id=…` for official PDF
- Per-row delete with confirmation; `DELETE` only succeeds when a row exists (`rowcount` check)
- Clear all with `POST /api/clear_history` and cache bust

### Profile

- Server-rendered account block (username, member since) from SQLite
- `GET /api/profile` fills stats, badges, timeline, and professional fields; display name and demo email derive from the logged-in user

### UI / UX

- Sidebar + topbar layout, dark mode, accent and layout toggles (`theme.js`)
- Disease info panel from `disease_data.js`
- Client PDF from the prescription card on the dashboard (`script.js`)
- Toasts and modals on the history page

### Pages

| Page | Route | Description |
|------|--------|-------------|
| Dashboard | `/` | Symptom checker, predict, save, disease panel |
| History | `/history` | List, view modal, delete, clear all |
| Profile | `/profile` | Account + API-driven stats |
| Settings | `/settings` | Demo controls (local preferences) |
| Help | `/help` | FAQ and tutorial entry points |
| Tutorial | `/tutorial/<topic>` | Topic pages (some routes are not login-gated) |
| Login | `/login` | Form login; session required for app pages and APIs |

---

## System architecture

```
Browser (templates + static JS/CSS)
        │
        │  Same-origin requests; session cookie
        │  JSON via cdssFetchJson() in static/js/cdss_api.js
        ▼
Flask (app factory, blueprints)
  ├── auth_routes    → /login, /logout, /init-admin (demo users)
  ├── main_routes    → HTML pages; /profile loads user row from DB
  ├── predict_routes → POST /predict, POST /save_prescription
  └── api_routes     → /api/* (history, profile, PDF download, delete, clear)
        ▼
Services
  ├── model_service        → pickle model, disease_info map, predict()
  ├── database_service   → SQLite users + predictions
  └── prescription_service → FPDF bytes for downloads / disk copies
        ▼
SQLite (cdss.db), model.pkl, logs/, prescriptions/, downloads/
```

---

## Technologies

| Area | Stack |
|------|--------|
| Runtime | Python 3.x |
| Web | Flask, Flask-Login, Flask-Caching (SimpleCache) |
| ML | scikit-learn (RandomForestClassifier), pandas, NumPy |
| DB | sqlite3 (stdlib) |
| Server PDF | FPDF (`fpdf` / PyPI `fpdf2`) |
| Client PDF | jsPDF, html2canvas (dashboard) |
| Frontend | HTML, CSS, vanilla JS |
| Passwords | Werkzeug `generate_password_hash` / `check_password_hash` |

---

## Project structure

```
cdss_project/
├── app.py
├── extensions.py
├── cdss.db
├── model.pkl
├── cdss.md
├── routes/
│   ├── auth_routes.py
│   ├── main_routes.py
│   ├── predict_routes.py
│   └── api_routes.py
├── services/
│   ├── database_service.py
│   ├── model_service.py
│   └── prescription_service.py
├── models/
│   └── user.py
├── utils/
│   ├── helpers.py
│   ├── logger.py
│   ├── validators.py
│   └── prescription.py
├── templates/
│   ├── index.html
│   ├── history.html
│   ├── profile.html
│   ├── settings.html
│   ├── help.html
│   ├── tutorial.html
│   └── login.html
├── static/
│   ├── css/
│   ├── js/
│   │   ├── cdss_api.js      # cdssFetchJson: credentials + JSON / login redirect
│   │   ├── script.js        # Dashboard predict + save
│   │   ├── history.js       # History list, modals, delete/clear
│   │   ├── profile.js       # Profile API population
│   │   ├── theme.js
│   │   └── disease_data.js
│   └── …
├── dataset/
│   └── symptoms.csv
├── downloads/
├── prescriptions/
├── logs/
└── model/
    └── train_model.py
```

---

## Dataset and model

- **File:** `dataset/symptoms.csv`
- **Label column:** `disease` (15 classes)
- **Model features (11):** fever, cough, fatigue, headache, nausea, chills, sore_throat, chest_pain, vomiting, body_ache, shortness_of_breath
- **UI / API validation (15):** above plus loss_of_appetite, stomach_pain, skin_rash, joint_pain (collected for consistency; classifier uses the intersection with `feature_names_in_`)

**Disease labels:** Viral Fever, Dengue, Common Cold, Flu, Food Poisoning, Malaria, Bronchitis, Typhoid, Pneumonia, Migraine, Anemia, Gastritis, Sinusitis, Tuberculosis, Heat Stroke

Retrain with `python model/train_model.py` (writes `model.pkl` in project root when run from that layout).

---

## How to run

### Install dependencies

```bash
pip install flask flask-login flask-caching scikit-learn pandas numpy fpdf2
```

### Start the app

```bash
python app.py
```

Debug server default: **http://127.0.0.1:5000**

### Demo users

If no accounts exist, visit **`/init-admin`** once (development only) to create demo users such as `admin` / `admin123` and `JohnDoe` / `john123`. Remove or protect this route before any real deployment.

---

## API conventions (JSON)

Successful responses: `{"status": "success", "data": …}`  
Errors: `{"status": "error", "message": "…"}` with appropriate HTTP status.

Protected routes use `@login_required`. The frontend uses **`cdss_api.js`** so fetches send **same-origin credentials** and treat non-JSON responses (e.g. after auth redirect) as a signal to return to login.

---

## Recent fixes & updates (May 2026)

- **Security:** Added `user_id` to `predictions` table; enforced data isolation so users only see their own history.
- **Privacy:** Fixed global caching bug in `/api/profile` that could leak data between sessions.
- **Persistence:** Server-side PDF generation now saves a copy to the `prescriptions/` folder automatically.
- **Stability:** Standardized error handlers to return HTML for browsers and JSON for API clients.
- **ML Alignment:** Verified model uses 11 features while the UI collects 15; fixed out-of-sync test scripts.
- **Standardization:** Added `requirements.txt` for easier environment setup.

---

## Future improvements

- **Production Readiness:** Use a WSGI server (Gunicorn), enable HTTPS, and store secrets in `.env`.
- **Admin Dashboard:** Add a view for administrators to monitor system performance and user activity.
- **Advanced ML:** Implement model versioning and A/B testing for diagnostic accuracy improvements.
- **Localization:** Support multiple languages for symptoms and clinical advice.
- **Mobile App:** Develop a Flutter or React Native companion app using the existing JSON APIs.

---

## Disclaimer

This software is for **education and demonstration only**. It does not replace professional medical judgment.

---

## Author

**Ravigovinda Bhat M**  
AI/ML internship project — City Health AI Lab (demo branding in UI)

---

## Acknowledgements

- scikit-learn, Flask, Flask-Login, Flask-Caching  
- Font Awesome, jsPDF, html2canvas  
- FPDF2 library for server-side PDFs  
