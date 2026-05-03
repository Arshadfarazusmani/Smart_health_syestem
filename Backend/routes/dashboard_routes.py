"""
Smart Health System — Dashboard & Appointments Routes
GET  /api/dashboard            — aggregated dashboard data
GET  /api/appointments         — list appointments
POST /api/appointments         — create appointment
PUT  /api/appointments/<id>    — update appointment
DELETE /api/appointments/<id>  — cancel appointment
GET  /api/recommendations      — list recommendations
PUT  /api/recommendations/<id>/read — mark as read
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import date, datetime

from models.health_model import (
    HealthMetric, Prediction, Recommendation, Appointment, User
)
from models.db_instance import db

dashboard_bp = Blueprint("dashboard", __name__)


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────────────────────────────────────
@dashboard_bp.route("/api/dashboard", methods=["GET"])
@jwt_required()
def get_dashboard():
    user_id = int(get_jwt_identity())

    # Recent metrics (last 14 readings for charts)
    metrics = (HealthMetric.query
               .filter_by(user_id=user_id)
               .order_by(HealthMetric.recorded_at.asc())
               .limit(14)
               .all())

    # Latest prediction
    prediction = (Prediction.query
                  .filter_by(user_id=user_id)
                  .order_by(Prediction.predicted_at.desc())
                  .first())

    # Unread recommendations (top 5)
    recs = (Recommendation.query
            .filter_by(user_id=user_id, is_read=False)
            .order_by(Recommendation.priority.desc(), Recommendation.created_at.desc())
            .limit(5)
            .all())

    # Upcoming appointments
    today = date.today()
    appts = (Appointment.query
             .filter(Appointment.user_id == user_id,
                     Appointment.appointment_date >= today,
                     Appointment.status == "scheduled")
             .order_by(Appointment.appointment_date.asc())
             .limit(3)
             .all())

    # Stats
    def _avg(field, items):
        vals = [getattr(m, field) for m in items if getattr(m, field) is not None]
        return round(sum(vals) / len(vals), 1) if vals else None

    latest_metric = metrics[-1].to_dict() if metrics else {}

    return jsonify({
        "metrics":     [m.to_dict() for m in metrics],
        "latest":      latest_metric,
        "prediction":  prediction.to_dict() if prediction else None,
        "recommendations": [r.to_dict() for r in recs],
        "appointments": [a.to_dict() for a in appts],
        "stats": {
            "total_readings": HealthMetric.query.filter_by(user_id=user_id).count(),
            "avg_heart_rate": _avg("heart_rate", metrics),
            "avg_steps":      _avg("steps", metrics),
            "avg_sleep":      _avg("sleep_hours", metrics),
        }
    }), 200


# ─────────────────────────────────────────────────────────────────────────────
# Appointments
# ─────────────────────────────────────────────────────────────────────────────
@dashboard_bp.route("/api/appointments", methods=["GET"])
@jwt_required()
def list_appointments():
    user_id = int(get_jwt_identity())
    status  = request.args.get("status")

    query = Appointment.query.filter_by(user_id=user_id)
    if status:
        query = query.filter_by(status=status)
    appts = query.order_by(Appointment.appointment_date.asc()).all()

    return jsonify({"appointments": [a.to_dict() for a in appts]}), 200


@dashboard_bp.route("/api/appointments", methods=["POST"])
@jwt_required()
def create_appointment():
    user_id = int(get_jwt_identity())
    data    = request.get_json(silent=True) or {}

    required = ["doctor_name", "appointment_date", "appointment_time"]
    for f in required:
        if not data.get(f):
            return jsonify({"error": f"'{f}' is required."}), 400

    try:
        appt_date = datetime.strptime(data["appointment_date"], "%Y-%m-%d").date()
    except ValueError:
        return jsonify({"error": "Date must be YYYY-MM-DD."}), 400

    appt = Appointment(
        user_id          = user_id,
        doctor_name      = data["doctor_name"],
        specialty        = data.get("specialty"),
        appointment_date = appt_date,
        appointment_time = data["appointment_time"],
        location         = data.get("location"),
        notes            = data.get("notes"),
        status           = "scheduled",
    )
    db.session.add(appt)
    db.session.commit()

    return jsonify({"message": "Appointment scheduled.", "appointment": appt.to_dict()}), 201


@dashboard_bp.route("/api/appointments/<int:appt_id>", methods=["PUT"])
@jwt_required()
def update_appointment(appt_id):
    user_id = int(get_jwt_identity())
    appt    = Appointment.query.filter_by(id=appt_id, user_id=user_id).first()
    if not appt:
        return jsonify({"error": "Appointment not found."}), 404

    data = request.get_json(silent=True) or {}
    for field in ["doctor_name", "specialty", "appointment_time", "location", "notes", "status"]:
        if field in data:
            setattr(appt, field, data[field])
    if "appointment_date" in data:
        try:
            appt.appointment_date = datetime.strptime(data["appointment_date"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "Date must be YYYY-MM-DD."}), 400

    db.session.commit()
    return jsonify({"message": "Appointment updated.", "appointment": appt.to_dict()}), 200


@dashboard_bp.route("/api/appointments/<int:appt_id>", methods=["DELETE"])
@jwt_required()
def delete_appointment(appt_id):
    user_id = int(get_jwt_identity())
    appt    = Appointment.query.filter_by(id=appt_id, user_id=user_id).first()
    if not appt:
        return jsonify({"error": "Appointment not found."}), 404
    appt.status = "cancelled"
    db.session.commit()
    return jsonify({"message": "Appointment cancelled."}), 200


# ─────────────────────────────────────────────────────────────────────────────
# Recommendations
# ─────────────────────────────────────────────────────────────────────────────
@dashboard_bp.route("/api/recommendations", methods=["GET"])
@jwt_required()
def list_recommendations():
    user_id  = int(get_jwt_identity())
    unread   = request.args.get("unread")
    limit    = int(request.args.get("limit", 20))

    query = Recommendation.query.filter_by(user_id=user_id)
    if unread == "true":
        query = query.filter_by(is_read=False)
    recs = query.order_by(Recommendation.created_at.desc()).limit(limit).all()

    return jsonify({"recommendations": [r.to_dict() for r in recs]}), 200


@dashboard_bp.route("/api/recommendations/<int:rec_id>/read", methods=["PUT"])
@jwt_required()
def mark_read(rec_id):
    user_id = int(get_jwt_identity())
    rec     = Recommendation.query.filter_by(id=rec_id, user_id=user_id).first()
    if not rec:
        return jsonify({"error": "Recommendation not found."}), 404
    rec.is_read = True
    db.session.commit()
    return jsonify({"message": "Marked as read."}), 200
