"""
Smart Health System — Auth Routes
POST /api/auth/register
POST /api/auth/login
GET  /api/auth/me
PUT  /api/auth/me
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from services.auth_services import register_user, authenticate_user, get_user_by_id
from models.db_instance import db

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    required = ["full_name", "email", "password"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"'{field}' is required."}), 400

    user_dict, err = register_user(
        full_name  = data["full_name"],
        email      = data["email"],
        password   = data["password"],
        age        = data.get("age"),
        gender     = data.get("gender"),
        height_cm  = data.get("height_cm"),
        weight_kg  = data.get("weight_kg"),
        blood_type = data.get("blood_type"),
    )
    if err:
        return jsonify({"error": err}), 409

    token = create_access_token(identity=str(user_dict["id"]))
    return jsonify({"message": "Account created successfully.", "token": token, "user": user_dict}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email    = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user_dict, err = authenticate_user(email, password)
    if err:
        return jsonify({"error": err}), 401

    token = create_access_token(identity=str(user_dict["id"]))
    return jsonify({"message": "Login successful.", "token": token, "user": user_dict}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    user_id = int(get_jwt_identity())
    user    = get_user_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404
    return jsonify({"user": user.to_dict()}), 200


@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_me():
    user_id = int(get_jwt_identity())
    user    = get_user_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True) or {}
    editable = ["full_name", "age", "gender", "height_cm", "weight_kg", "blood_type"]
    for field in editable:
        if field in data:
            setattr(user, field, data[field])

    db.session.commit()
    return jsonify({"message": "Profile updated.", "user": user.to_dict()}), 200
