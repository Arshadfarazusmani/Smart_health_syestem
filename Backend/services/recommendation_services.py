"""
Smart Health System — Recommendation Engine
Rule-based personalized health recommendations generated from latest metrics.
"""
from models.health_model import Recommendation
from models.db_instance import db
from datetime import datetime


# ─────────────────────────────────────────────────────────────────────────────
# Rule definitions
# ─────────────────────────────────────────────────────────────────────────────
def _eval_rules(metric: dict, prediction: dict | None = None) -> list[dict]:
    recs = []

    hr   = metric.get("heart_rate")
    bps  = metric.get("bp_systolic")
    bpd  = metric.get("bp_diastolic")
    gluc = metric.get("blood_glucose")
    bmi  = metric.get("bmi")
    step = metric.get("steps")
    slp  = metric.get("sleep_hours")
    spo2 = metric.get("oxygen_saturation")
    cal  = metric.get("calories_burned")

    # ── Heart Rate ──────────────────────────────────────────────────────────
    if hr and hr > 100:
        recs.append({"category": "Exercise", "icon": "❤️", "priority": "high",
                     "title": "Elevated Resting Heart Rate",
                     "message": f"Your heart rate is {hr} bpm (above 100). Try deep-breathing exercises, reduce caffeine, and consult your doctor if it persists."})
    elif hr and hr < 55:
        recs.append({"category": "General", "icon": "❤️", "priority": "medium",
                     "title": "Low Resting Heart Rate",
                     "message": f"Your heart rate of {hr} bpm is below normal. While athletes can have low HR, get it checked if you feel dizzy."})

    # ── Blood Pressure ───────────────────────────────────────────────────────
    if bps and bpd:
        if bps >= 140 or bpd >= 90:
            recs.append({"category": "Diet", "icon": "🫀", "priority": "high",
                         "title": "High Blood Pressure Alert",
                         "message": f"BP {bps}/{bpd} mmHg is in the hypertension range. Reduce sodium, increase potassium-rich foods, and contact your doctor."})
        elif bps >= 130 or bpd >= 80:
            recs.append({"category": "Diet", "icon": "🫀", "priority": "medium",
                         "title": "Pre-hypertension Detected",
                         "message": f"BP {bps}/{bpd} mmHg is slightly elevated. Reduce processed foods, limit alcohol, and increase physical activity."})
        elif bps < 90 or bpd < 60:
            recs.append({"category": "General", "icon": "🫀", "priority": "medium",
                         "title": "Low Blood Pressure",
                         "message": f"BP {bps}/{bpd} mmHg is below normal. Stay hydrated, avoid prolonged standing, and increase salt intake slightly if approved by your doctor."})

    # ── Blood Glucose ────────────────────────────────────────────────────────
    if gluc:
        if gluc >= 200:
            recs.append({"category": "Diet", "icon": "🩸", "priority": "high",
                         "title": "Very High Blood Sugar",
                         "message": f"Glucose of {gluc} mg/dL is very high. Avoid sugary foods, stay hydrated, and seek medical attention."})
        elif gluc >= 126:
            recs.append({"category": "Diet", "icon": "🩸", "priority": "high",
                         "title": "Elevated Fasting Glucose",
                         "message": f"Glucose of {gluc} mg/dL suggests possible diabetes. Cut refined carbs, choose whole grains, and see a doctor."})
        elif gluc >= 100:
            recs.append({"category": "Diet", "icon": "🩸", "priority": "medium",
                         "title": "Pre-diabetic Glucose Range",
                         "message": f"Glucose {gluc} mg/dL is in the pre-diabetic range. Reduce sugar, increase fiber, and exercise regularly."})

    # ── BMI ─────────────────────────────────────────────────────────────────
    if bmi:
        if bmi >= 30:
            recs.append({"category": "Exercise", "icon": "⚖️", "priority": "high",
                         "title": "Obesity Risk (BMI ≥ 30)",
                         "message": f"BMI of {bmi:.1f} puts you in the obese range. Aim for 150 min/week of moderate exercise and consult a nutritionist."})
        elif bmi >= 25:
            recs.append({"category": "Exercise", "icon": "⚖️", "priority": "medium",
                         "title": "Overweight Range",
                         "message": f"BMI {bmi:.1f} is slightly above healthy (18.5–24.9). Incorporate 30-min daily walks and reduce caloric intake."})
        elif bmi < 18.5:
            recs.append({"category": "Diet", "icon": "⚖️", "priority": "medium",
                         "title": "Underweight",
                         "message": f"BMI {bmi:.1f} is below normal. Add nutrient-dense foods (nuts, legumes, dairy) and consider a dietitian consultation."})

    # ── Steps ────────────────────────────────────────────────────────────────
    if step is not None:
        if step < 5000:
            recs.append({"category": "Exercise", "icon": "🚶", "priority": "medium",
                         "title": "Low Daily Activity",
                         "message": f"You took only {step:,} steps today. Aim for 8,000–10,000 steps. Try a 20-min walk after each meal."})
        elif step >= 10000:
            recs.append({"category": "Exercise", "icon": "🏃", "priority": "low",
                         "title": "Great Step Count! 🎉",
                         "message": f"Excellent! {step:,} steps today. Keep it up — consistent activity reduces cardiovascular risk significantly."})

    # ── Sleep ────────────────────────────────────────────────────────────────
    if slp is not None:
        if slp < 6:
            recs.append({"category": "Sleep", "icon": "😴", "priority": "high",
                         "title": "Insufficient Sleep",
                         "message": f"Only {slp}h sleep. Adults need 7–9 hours. Poor sleep raises blood pressure and glucose. Set a consistent bedtime."})
        elif slp > 9:
            recs.append({"category": "Sleep", "icon": "😴", "priority": "low",
                         "title": "Oversleeping",
                         "message": f"{slp}h sleep may signal depression or thyroid issues. Aim for 7–9 hours and maintain a regular schedule."})
        else:
            recs.append({"category": "Sleep", "icon": "✨", "priority": "low",
                         "title": "Good Sleep Quality",
                         "message": f"Great! {slp}h of sleep supports immune function and mood. Maintain this routine."})

    # ── SpO2 ─────────────────────────────────────────────────────────────────
    if spo2 and spo2 < 95:
        recs.append({"category": "General", "icon": "🫁", "priority": "high",
                     "title": "Low Oxygen Saturation",
                     "message": f"SpO2 of {spo2}% is below 95%. This may indicate breathing issues. Seek medical evaluation promptly."})

    # ── ML-based additions ───────────────────────────────────────────────────
    if prediction:
        if prediction.get("diabetes_risk") == "High":
            recs.append({"category": "Diet", "icon": "🍎", "priority": "high",
                         "title": "High Diabetes Risk — Dietary Action Needed",
                         "message": "AI detected high diabetes risk. Replace white rice/bread with whole grains, limit sweet beverages, and schedule an HbA1c test."})
        if prediction.get("hypertension_risk") == "High":
            recs.append({"category": "Stress", "icon": "🧘", "priority": "high",
                         "title": "High Hypertension Risk — Stress Reduction",
                         "message": "High hypertension risk detected. Try 10-min daily meditation, reduce sodium to <2,300 mg/day, and monitor BP daily."})
        if prediction.get("cardio_risk") == "High":
            recs.append({"category": "Exercise", "icon": "🏥", "priority": "high",
                         "title": "High Cardiovascular Risk",
                         "message": "High cardiovascular risk detected. Schedule a cardiologist visit. Avoid trans-fats, quit smoking, and do moderate aerobic exercise."})

    # Default general wellness tip
    if not recs:
        recs.append({"category": "General", "icon": "💚", "priority": "low",
                     "title": "Your Health Looks Good!",
                     "message": "Your vitals are within normal range. Keep up your healthy lifestyle — stay hydrated, sleep well, and stay active."})

    return recs


# ─────────────────────────────────────────────────────────────────────────────
# Public function
# ─────────────────────────────────────────────────────────────────────────────
def generate_and_save_recommendations(user_id: int, metric: dict, prediction: dict | None = None):
    """Generate rules-based recommendations and persist to DB."""
    recs_data = _eval_rules(metric, prediction)

    for r in recs_data:
        rec = Recommendation(
            user_id  = user_id,
            category = r["category"],
            icon     = r["icon"],
            title    = r["title"],
            message  = r["message"],
            priority = r["priority"],
            is_read  = False,
        )
        db.session.add(rec)

    db.session.commit()
    return recs_data
