"""
Smart Health System — Flask Configuration
"""
import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, '..', 'Database', 'smart_health.db')


class Config:
    # ── Database ──────────────────────────────────────────────────────────────
    SQLALCHEMY_DATABASE_URI     = f"sqlite:///{os.path.abspath(DB_PATH)}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO             = False

    # ── JWT ───────────────────────────────────────────────────────────────────
    JWT_SECRET_KEY              = os.getenv("JWT_SECRET_KEY", "smart-health-super-secret-key-2024")
    JWT_ACCESS_TOKEN_EXPIRES    = timedelta(hours=24)

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS                = ["*"]

    # ── General ───────────────────────────────────────────────────────────────
    DEBUG                       = os.getenv("FLASK_DEBUG", "True") == "True"
    SECRET_KEY                  = os.getenv("SECRET_KEY", "dev-secret-key")


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = False


class ProductionConfig(Config):
    DEBUG = False
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-in-production")


config = {
    "development": DevelopmentConfig,
    "production":  ProductionConfig,
    "default":     DevelopmentConfig,
}
