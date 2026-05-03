# Smart Health System — Architecture

## Stack
| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3 (glassmorphism), Vanilla JS, Chart.js |
| Backend | Python Flask + Flask-JWT-Extended + Flask-SQLAlchemy |
| Database | SQLite |
| ML | scikit-learn Random Forest (trained at startup) |
| Auth | JWT (Bearer token) |

## Project Structure
```
Smart Health system/
├── Backend/
│   ├── app.py                  # Flask app factory (entry point)
│   ├── config.py               # Configuration classes
│   ├── requirement.txt         # Python dependencies
│   ├── models/
│   │   ├── health_model.py     # SQLAlchemy ORM models
│   │   └── db_instance.py      # Shared db object
│   ├── routes/
│   │   ├── auth_routes.py      # /api/auth/*
│   │   ├── health_routes.py    # /api/health/*
│   │   ├── prediction_routes.py# /api/predict/*
│   │   └── dashboard_routes.py # /api/dashboard, /api/appointments, /api/recommendations
│   ├── services/
│   │   ├── auth_services.py    # Register/login logic
│   │   ├── prediction_services.py  # ML Random Forest models
│   │   └── recommendation_services.py # Rule engine
│   └── utils/
│       ├── security.py         # bcrypt hashing
│       └── validators.py       # Input validation
├── Database/
│   ├── schema.sql              # Reference SQL schema
│   └── smart_health.db         # SQLite DB (auto-created)
└── Frontend/
    ├── index.html              # Landing page
    ├── login.html              # Auth page (login + register)
    ├── dashboard.html          # Main app dashboard
    ├── CSS/style.css           # Design system
    └── javascript/
        ├── api.js              # Fetch wrapper + JWT headers
        ├── auth.js             # Auth helpers
        ├── charts.js           # Chart.js wrappers
        └── dashboard.js        # Dashboard controller
```

## How to Run
```powershell
cd "Smart Health system/Backend"
pip install -r requirement.txt
python app.py
```
Then open `Frontend/index.html` in your browser.

## API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/register | Create account |
| POST | /api/auth/login | Login, receive JWT |
| GET | /api/auth/me | Get profile |
| PUT | /api/auth/me | Update profile |
| POST | /api/health/metrics | Log health reading |
| GET | /api/health/metrics | List readings |
| GET | /api/health/metrics/latest | Latest reading |
| GET | /api/health/summary | Aggregate stats |
| POST | /api/predict | Run ML analysis |
| GET | /api/predict/history | Past predictions |
| GET | /api/dashboard | Aggregated dashboard data |
| GET | /api/appointments | List appointments |
| POST | /api/appointments | Schedule appointment |
| GET | /api/recommendations | List recommendations |
| PUT | /api/recommendations/:id/read | Mark as read |

## ML Models
Three Random Forest classifiers trained on 3000 synthetic health records:
- **Diabetes Risk**: driven by glucose, BMI, age
- **Hypertension Risk**: driven by BP systolic/diastolic, age, BMI  
- **Cardiovascular Risk**: driven by BP, glucose, BMI, age, heart rate

Output: `Low` / `Medium` / `High` + confidence % + overall wellness score (0-100)
