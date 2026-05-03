"""
Smart Health System — SQLAlchemy ORM Models
"""
from datetime import datetime
from .db_instance import db


# ─────────────────────────────────────────────────────────────────────────────
# User
# ─────────────────────────────────────────────────────────────────────────────
class User(db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    full_name     = db.Column(db.String(120), nullable=False)
    email         = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    age           = db.Column(db.Integer)
    gender        = db.Column(db.String(10))
    height_cm     = db.Column(db.Float)
    weight_kg     = db.Column(db.Float)
    blood_type    = db.Column(db.String(5))
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    metrics         = db.relationship("HealthMetric",   backref="user", lazy=True, cascade="all, delete-orphan")
    predictions     = db.relationship("Prediction",     backref="user", lazy=True, cascade="all, delete-orphan")
    recommendations = db.relationship("Recommendation", backref="user", lazy=True, cascade="all, delete-orphan")
    appointments    = db.relationship("Appointment",    backref="user", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id":         self.id,
            "full_name":  self.full_name,
            "email":      self.email,
            "age":        self.age,
            "gender":     self.gender,
            "height_cm":  self.height_cm,
            "weight_kg":  self.weight_kg,
            "blood_type": self.blood_type,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Health Metric
# ─────────────────────────────────────────────────────────────────────────────
class HealthMetric(db.Model):
    __tablename__ = "health_metrics"

    id                 = db.Column(db.Integer, primary_key=True)
    user_id            = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recorded_at        = db.Column(db.DateTime, default=datetime.utcnow)
    heart_rate         = db.Column(db.Integer)
    bp_systolic        = db.Column(db.Integer)
    bp_diastolic       = db.Column(db.Integer)
    blood_glucose      = db.Column(db.Float)
    bmi                = db.Column(db.Float)
    steps              = db.Column(db.Integer)
    sleep_hours        = db.Column(db.Float)
    calories_burned    = db.Column(db.Integer)
    oxygen_saturation  = db.Column(db.Float)
    temperature        = db.Column(db.Float)
    notes              = db.Column(db.Text)

    def to_dict(self):
        return {
            "id":                self.id,
            "user_id":           self.user_id,
            "recorded_at":       self.recorded_at.isoformat() if self.recorded_at else None,
            "heart_rate":        self.heart_rate,
            "bp_systolic":       self.bp_systolic,
            "bp_diastolic":      self.bp_diastolic,
            "blood_glucose":     self.blood_glucose,
            "bmi":               self.bmi,
            "steps":             self.steps,
            "sleep_hours":       self.sleep_hours,
            "calories_burned":   self.calories_burned,
            "oxygen_saturation": self.oxygen_saturation,
            "temperature":       self.temperature,
            "notes":             self.notes,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Prediction
# ─────────────────────────────────────────────────────────────────────────────
class Prediction(db.Model):
    __tablename__ = "predictions"

    id                 = db.Column(db.Integer, primary_key=True)
    user_id            = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    predicted_at       = db.Column(db.DateTime, default=datetime.utcnow)
    diabetes_risk      = db.Column(db.String(10))
    diabetes_conf      = db.Column(db.Float)
    hypertension_risk  = db.Column(db.String(10))
    hypertension_conf  = db.Column(db.Float)
    cardio_risk        = db.Column(db.String(10))
    cardio_conf        = db.Column(db.Float)
    overall_score      = db.Column(db.Float)
    metric_id          = db.Column(db.Integer, db.ForeignKey("health_metrics.id"))

    def to_dict(self):
        return {
            "id":                self.id,
            "predicted_at":      self.predicted_at.isoformat() if self.predicted_at else None,
            "diabetes_risk":     self.diabetes_risk,
            "diabetes_conf":     self.diabetes_conf,
            "hypertension_risk": self.hypertension_risk,
            "hypertension_conf": self.hypertension_conf,
            "cardio_risk":       self.cardio_risk,
            "cardio_conf":       self.cardio_conf,
            "overall_score":     self.overall_score,
            "metric_id":         self.metric_id,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Recommendation
# ─────────────────────────────────────────────────────────────────────────────
class Recommendation(db.Model):
    __tablename__ = "recommendations"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category   = db.Column(db.String(20))
    icon       = db.Column(db.String(10))
    title      = db.Column(db.String(200), nullable=False)
    message    = db.Column(db.Text, nullable=False)
    priority   = db.Column(db.String(10), default="medium")
    is_read    = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":         self.id,
            "category":   self.category,
            "icon":       self.icon,
            "title":      self.title,
            "message":    self.message,
            "priority":   self.priority,
            "is_read":    self.is_read,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# ─────────────────────────────────────────────────────────────────────────────
# Appointment
# ─────────────────────────────────────────────────────────────────────────────
class Appointment(db.Model):
    __tablename__ = "appointments"

    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    doctor_name      = db.Column(db.String(120), nullable=False)
    specialty        = db.Column(db.String(100))
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.String(10), nullable=False)
    location         = db.Column(db.String(200))
    notes            = db.Column(db.Text)
    status           = db.Column(db.String(20), default="scheduled")
    created_at       = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id":               self.id,
            "doctor_name":      self.doctor_name,
            "specialty":        self.specialty,
            "appointment_date": self.appointment_date.isoformat() if self.appointment_date else None,
            "appointment_time": self.appointment_time,
            "location":         self.location,
            "notes":            self.notes,
            "status":           self.status,
            "created_at":       self.created_at.isoformat() if self.created_at else None,
        }
