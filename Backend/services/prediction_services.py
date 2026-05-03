"""
Smart Health System — ML Prediction Service
Uses a Random Forest trained on synthetic health data at startup.
Predicts: Diabetes Risk | Hypertension Risk | Cardiovascular Risk
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler


# ─────────────────────────────────────────────────────────────────────────────
# Synthetic training data generator
# ─────────────────────────────────────────────────────────────────────────────
def _generate_synthetic_data(n=3000, seed=42):
    """Generate realistic synthetic health records for training."""
    rng = np.random.default_rng(seed)

    age          = rng.integers(18, 80, n).astype(float)
    bmi          = rng.normal(27, 6, n).clip(14, 55)
    glucose      = rng.normal(105, 30, n).clip(60, 400)
    bp_sys       = rng.normal(125, 20, n).clip(80, 220)
    bp_dia       = rng.normal(82, 12, n).clip(50, 130)
    heart_rate   = rng.normal(75, 15, n).clip(45, 130)
    sleep        = rng.normal(6.8, 1.4, n).clip(2, 12)
    steps        = rng.normal(7000, 3000, n).clip(0, 25000)
    spo2         = rng.normal(97, 2, n).clip(85, 100)

    X = np.column_stack([age, bmi, glucose, bp_sys, bp_dia, heart_rate, sleep, steps, spo2])

    # ── Label logic ────────────────────────────────────────────────────────
    def _risk(prob):
        return np.where(prob > 0.66, 2,            # High
               np.where(prob > 0.33, 1, 0))        # Medium / Low

    # Diabetes: driven by glucose, bmi, age
    d_score = (glucose / 400) * 0.5 + (bmi / 55) * 0.3 + (age / 80) * 0.2
    y_diab = _risk(d_score + rng.normal(0, 0.05, n))

    # Hypertension: driven by bp_sys, bp_dia, age, bmi
    h_score = (bp_sys / 220) * 0.45 + (bp_dia / 130) * 0.3 + (age / 80) * 0.15 + (bmi / 55) * 0.1
    y_hyp = _risk(h_score + rng.normal(0, 0.05, n))

    # Cardiovascular: driven by bp_sys, glucose, bmi, age, heart_rate
    c_score = (bp_sys / 220) * 0.3 + (glucose / 400) * 0.25 + (bmi / 55) * 0.2 + \
              (age / 80) * 0.15 + (heart_rate / 130) * 0.1
    y_card = _risk(c_score + rng.normal(0, 0.05, n))

    return X, y_diab, y_hyp, y_card


# ─────────────────────────────────────────────────────────────────────────────
# Train models at import time
# ─────────────────────────────────────────────────────────────────────────────
_X, _y_d, _y_h, _y_c = _generate_synthetic_data()
_scaler = StandardScaler().fit(_X)
_Xs = _scaler.transform(_X)

_clf_diabetes      = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1).fit(_Xs, _y_d)
_clf_hypertension  = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1).fit(_Xs, _y_h)
_clf_cardio        = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1).fit(_Xs, _y_c)

_RISK_LABELS = {0: "Low", 1: "Medium", 2: "High"}


# ─────────────────────────────────────────────────────────────────────────────
# Public prediction function
# ─────────────────────────────────────────────────────────────────────────────
def predict_health_risks(metric: dict, user_age: int = 35) -> dict:
    """
    Run all three classifiers on the given metric dict.
    Returns a dict with risk levels and confidence scores.

    Expected keys (all optional, defaults applied if missing):
        blood_glucose, bmi, bp_systolic, bp_diastolic,
        heart_rate, sleep_hours, steps, oxygen_saturation
    """
    age         = float(user_age or 35)
    bmi         = float(metric.get("bmi") or 25.0)
    glucose     = float(metric.get("blood_glucose") or 100.0)
    bp_sys      = float(metric.get("bp_systolic") or 120.0)
    bp_dia      = float(metric.get("bp_diastolic") or 80.0)
    heart_rate  = float(metric.get("heart_rate") or 72.0)
    sleep       = float(metric.get("sleep_hours") or 7.0)
    steps       = float(metric.get("steps") or 5000)
    spo2        = float(metric.get("oxygen_saturation") or 98.0)

    x = _scaler.transform([[age, bmi, glucose, bp_sys, bp_dia, heart_rate, sleep, steps, spo2]])

    def _classify(clf):
        label_idx = int(clf.predict(x)[0])
        proba     = clf.predict_proba(x)[0]
        conf      = round(float(proba[label_idx]) * 100, 1)
        return _RISK_LABELS[label_idx], conf

    d_risk, d_conf = _classify(_clf_diabetes)
    h_risk, h_conf = _classify(_clf_hypertension)
    c_risk, c_conf = _classify(_clf_cardio)

    # Wellness score: 100 – weighted risk penalty
    risk_val = {"Low": 0, "Medium": 1, "High": 2}
    penalty  = (risk_val[d_risk] + risk_val[h_risk] + risk_val[c_risk]) * 10 + \
               (1 - spo2 / 100) * 30 + \
               max(0, (120 - steps) / 1200) * 10
    overall_score = round(max(0, 100 - penalty), 1)

    return {
        "diabetes_risk":      d_risk,
        "diabetes_conf":      d_conf,
        "hypertension_risk":  h_risk,
        "hypertension_conf":  h_conf,
        "cardio_risk":        c_risk,
        "cardio_conf":        c_conf,
        "overall_score":      overall_score,
    }
