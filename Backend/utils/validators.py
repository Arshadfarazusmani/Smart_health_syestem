"""
Smart Health System — Input validators
"""
import re


def validate_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    return True, ""


def validate_metric(data: dict) -> tuple[bool, str]:
    """Validate health metric fields are within physiological bounds."""
    checks = {
        "heart_rate":        (30,  250,  "Heart rate must be 30–250 bpm."),
        "bp_systolic":       (60,  250,  "Systolic BP must be 60–250 mmHg."),
        "bp_diastolic":      (30,  150,  "Diastolic BP must be 30–150 mmHg."),
        "blood_glucose":     (20,  600,  "Blood glucose must be 20–600 mg/dL."),
        "bmi":               (10,  70,   "BMI must be 10–70."),
        "steps":             (0,   100000,"Steps must be 0–100,000."),
        "sleep_hours":       (0,   24,   "Sleep must be 0–24 hours."),
        "calories_burned":   (0,   10000,"Calories must be 0–10,000."),
        "oxygen_saturation": (70,  100,  "SpO2 must be 70–100%."),
        "temperature":       (30,  43,   "Temperature must be 30–43 °C."),
    }
    for field, (lo, hi, msg) in checks.items():
        val = data.get(field)
        if val is not None:
            try:
                v = float(val)
                if not (lo <= v <= hi):
                    return False, msg
            except (ValueError, TypeError):
                return False, f"{field} must be a number."
    return True, ""
