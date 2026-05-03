# routes package
from .auth_routes      import auth_bp
from .health_routes    import health_bp
from .prediction_routes import predict_bp
from .dashboard_routes import dashboard_bp

__all__ = ["auth_bp", "health_bp", "predict_bp", "dashboard_bp"]
