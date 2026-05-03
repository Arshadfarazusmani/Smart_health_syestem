"""
Smart Health System — Prediction Routes
POST /api/predict         — run ML analysis on latest/submitted data
GET  /api/predict/history — list past predictions
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models.health_model import Prediction, HealthMetric, User
from models.db_instance import db
from services.prediction_services import predict_health_risks
from services.recommendation_services import generate_and_save_recommendations

predict_bp = Blueprint("predict", __name__, url_prefix="/api/predict")


@predict_bp.route("", methods=["POST"])
@jwt_required()
def run_prediction():
    user_id = int(get_jwt_identity())
    user    = User.query.get(user_id)
    data    = request.get_json(silent=True) or {}

    # Use posted data or fall back to latest stored metric
    metric_dict = data
    metric_id   = None

    if not metric_dict:
        latest = (HealthMetric.query
                  .filter_by(user_id=user_id)
                  .order_by(HealthMetric.recorded_at.desc())
                  .first())
        if latest:
            metric_dict = latest.to_dict()
            metric_id   = latest.id
        else:
            return jsonify({"error": "No health data available. Log metrics first."}), 400

    # If using a stored metric ID directly
    if data.get("metric_id"):
        m = HealthMetric.query.filter_by(id=data["metric_id"], user_id=user_id).first()
        if m:
            metric_dict = m.to_dict()
            metric_id   = m.id

    age = user.age if user else 35
    result = predict_health_risks(metric_dict, user_age=age)

    # Save prediction
    pred = Prediction(
        user_id           = user_id,
        diabetes_risk     = result["diabetes_risk"],
        diabetes_conf     = result["diabetes_conf"],
        hypertension_risk = result["hypertension_risk"],
        hypertension_conf = result["hypertension_conf"],
        cardio_risk       = result["cardio_risk"],
        cardio_conf       = result["cardio_conf"],
        overall_score     = result["overall_score"],
        metric_id         = metric_id,
    )
    db.session.add(pred)
    db.session.commit()

    # Generate recommendations
    generate_and_save_recommendations(user_id, metric_dict, result)

    return jsonify({"prediction": pred.to_dict(), "result": result}), 200


@predict_bp.route("/history", methods=["GET"])
@jwt_required()
def prediction_history():
    user_id = int(get_jwt_identity())
    limit   = int(request.args.get("limit", 10))

    preds = (Prediction.query
             .filter_by(user_id=user_id)
             .order_by(Prediction.predicted_at.desc())
             .limit(limit)
             .all())

    return jsonify({"predictions": [p.to_dict() for p in preds]}), 200
