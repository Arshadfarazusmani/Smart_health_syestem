-- Smart Health System Database Schema
-- SQLite compatible

PRAGMA foreign_keys = ON;

-- ─────────────────────────────────────────────
-- Users
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT    NOT NULL,
    email       TEXT    NOT NULL UNIQUE,
    password_hash TEXT  NOT NULL,
    age         INTEGER,
    gender      TEXT    CHECK(gender IN ('male','female','other')),
    height_cm   REAL,
    weight_kg   REAL,
    blood_type  TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────
-- Health Metrics
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS health_metrics (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    recorded_at         DATETIME DEFAULT CURRENT_TIMESTAMP,
    heart_rate          INTEGER,            -- bpm
    bp_systolic         INTEGER,            -- mmHg
    bp_diastolic        INTEGER,            -- mmHg
    blood_glucose       REAL,               -- mg/dL
    bmi                 REAL,
    steps               INTEGER,
    sleep_hours         REAL,
    calories_burned     INTEGER,
    oxygen_saturation   REAL,               -- SpO2 %
    temperature         REAL,               -- °C
    notes               TEXT
);

-- ─────────────────────────────────────────────
-- AI Predictions
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS predictions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    predicted_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    diabetes_risk   TEXT    CHECK(diabetes_risk IN ('Low','Medium','High')),
    diabetes_conf   REAL,
    hypertension_risk TEXT  CHECK(hypertension_risk IN ('Low','Medium','High')),
    hypertension_conf REAL,
    cardio_risk     TEXT    CHECK(cardio_risk IN ('Low','Medium','High')),
    cardio_conf     REAL,
    overall_score   REAL,   -- 0–100 wellness score
    metric_id       INTEGER REFERENCES health_metrics(id)
);

-- ─────────────────────────────────────────────
-- Recommendations
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS recommendations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category    TEXT    CHECK(category IN ('Diet','Exercise','Sleep','Stress','Medication','General')),
    icon        TEXT,
    title       TEXT    NOT NULL,
    message     TEXT    NOT NULL,
    priority    TEXT    CHECK(priority IN ('low','medium','high')) DEFAULT 'medium',
    is_read     INTEGER DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────
-- Appointments
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS appointments (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    doctor_name     TEXT    NOT NULL,
    specialty       TEXT,
    appointment_date DATE   NOT NULL,
    appointment_time TIME   NOT NULL,
    location        TEXT,
    notes           TEXT,
    status          TEXT    CHECK(status IN ('scheduled','completed','cancelled')) DEFAULT 'scheduled',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────
-- Indexes
-- ─────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_metrics_user_date   ON health_metrics(user_id, recorded_at);
CREATE INDEX IF NOT EXISTS idx_predictions_user     ON predictions(user_id, predicted_at);
CREATE INDEX IF NOT EXISTS idx_recs_user_read       ON recommendations(user_id, is_read);
CREATE INDEX IF NOT EXISTS idx_appts_user_date      ON appointments(user_id, appointment_date);
