"""
Smart Health System — Health Metrics Routes
POST /api/health/metrics        — log a new reading
GET  /api/health/metrics        — get all readings (paginated)
GET  /api/health/metrics/latest — most-recent reading
GET  /api/health/summary        — aggregate statistics
DELETE /api/health/metrics/<id> — delete a reading
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

from models.health_model import HealthMetric, User
from models.db_instance import db
from utils.validators import validate_metric

health_bp = Blueprint("health", __name__, url_prefix="/api/health")


@health_bp.route("/metrics", methods=["POST"])
@jwt_required()
def log_metric():
    user_id = int(get_jwt_identity())
    data    = request.get_json(silent=True) or {}

    ok, err = validate_metric(data)
    if not ok:
        return jsonify({"error": err}), 400

    # Auto-compute BMI if height/weight available and BMI not provided
    bmi = data.get("bmi")
    if not bmi:
        user = User.query.get(user_id)
        if user and user.height_cm and user.weight_kg:
            h = user.height_cm / 100
            bmi = round(user.weight_kg / (h * h), 1)

    metric = HealthMetric(
        user_id           = user_id,
        heart_rate        = data.get("heart_rate"),
        bp_systolic       = data.get("bp_systolic"),
        bp_diastolic      = data.get("bp_diastolic"),
        blood_glucose     = data.get("blood_glucose"),
        bmi               = bmi or data.get("bmi"),
        steps             = data.get("steps"),
        sleep_hours       = data.get("sleep_hours"),
        calories_burned   = data.get("calories_burned"),
        oxygen_saturation = data.get("oxygen_saturation"),
        temperature       = data.get("temperature"),
        notes             = data.get("notes"),
    )
    db.session.add(metric)
    db.session.commit()

    return jsonify({"message": "Health metric logged.", "metric": metric.to_dict()}), 201


@health_bp.route("/metrics", methods=["GET"])
@jwt_required()
def get_metrics():
    user_id = int(get_jwt_identity())
    page    = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 30))
    limit   = request.args.get("limit")

    query = (HealthMetric.query
             .filter_by(user_id=user_id)
             .order_by(HealthMetric.recorded_at.desc()))

    if limit:
        items = query.limit(int(limit)).all()
        return jsonify({"metrics": [m.to_dict() for m in items]}), 200

    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "metrics":  [m.to_dict() for m in paginated.items],
        "total":    paginated.total,
        "pages":    paginated.pages,
        "page":     page,
    }), 200


@health_bp.route("/metrics/latest", methods=["GET"])
@jwt_required()
def get_latest_metric():
    user_id = int(get_jwt_identity())
    metric  = (HealthMetric.query
               .filter_by(user_id=user_id)
               .order_by(HealthMetric.recorded_at.desc())
               .first())

    if not metric:
        return jsonify({"metric": None}), 200
    return jsonify({"metric": metric.to_dict()}), 200


@health_bp.route("/summary", methods=["GET"])
@jwt_required()
def get_summary():
    user_id = int(get_jwt_identity())
    metrics = (HealthMetric.query
               .filter_by(user_id=user_id)
               .order_by(HealthMetric.recorded_at.desc())
               .limit(30)
               .all())

    if not metrics:
        return jsonify({"summary": {}, "count": 0}), 200

    def _avg(field):
        vals = [getattr(m, field) for m in metrics if getattr(m, field) is not None]
        return round(sum(vals) / len(vals), 1) if vals else None

    def _last(field):
        for m in metrics:
            v = getattr(m, field)
            if v is not None:
                return v
        return None

    summary = {
        "total_readings":    len(metrics),
        "avg_heart_rate":    _avg("heart_rate"),
        "avg_bp_systolic":   _avg("bp_systolic"),
        "avg_bp_diastolic":  _avg("bp_diastolic"),
        "avg_blood_glucose": _avg("blood_glucose"),
        "avg_bmi":           _avg("bmi"),
        "avg_steps":         _avg("steps"),
        "avg_sleep_hours":   _avg("sleep_hours"),
        "avg_spo2":          _avg("oxygen_saturation"),
        "last_heart_rate":   _last("heart_rate"),
        "last_bp_systolic":  _last("bp_systolic"),
        "last_bp_diastolic": _last("bp_diastolic"),
        "last_glucose":      _last("blood_glucose"),
        "last_bmi":          _last("bmi"),
        "last_steps":        _last("steps"),
        "last_sleep":        _last("sleep_hours"),
        "last_spo2":         _last("oxygen_saturation"),
    }
    return jsonify({"summary": summary, "count": len(metrics)}), 200


@health_bp.route("/metrics/<int:metric_id>", methods=["DELETE"])
@jwt_required()
def delete_metric(metric_id):
    user_id = int(get_jwt_identity())
    metric  = HealthMetric.query.filter_by(id=metric_id, user_id=user_id).first()
    if not metric:
        return jsonify({"error": "Metric not found."}), 404
    db.session.delete(metric)
    db.session.commit()
    return jsonify({"message": "Metric deleted."}), 200
