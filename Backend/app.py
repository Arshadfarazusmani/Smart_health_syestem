"""
Smart Health System — Flask Application Factory
Run with: python app.py
"""
import os
import sys

# Allow imports from Backend directory
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import config
from models.db_instance import db


def create_app(env: str = "development") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config[env])

    # Extensions
    db.init_app(app)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}},
         supports_credentials=True)

    # Register blueprints
    from routes.auth_routes      import auth_bp
    from routes.health_routes    import health_bp
    from routes.prediction_routes import predict_bp
    from routes.dashboard_routes import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(dashboard_bp)

    # Create tables on first run
    with app.app_context():
        db.create_all()

    # Health check
    @app.route('/')
    def home():
        return "Smart Health System Backend Running ✅"
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed."}), 405

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error."}), 500

    return app


if __name__ == "__main__":
    print("=" * 60)
    print("  Smart Health System API")
    print("  http://localhost:5000")
    print("  Press CTRL+C to stop")
    print("=" * 60)
    app = create_app("development")
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
