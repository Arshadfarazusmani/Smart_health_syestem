"""
Smart Health System — Auth Service
"""
from models.health_model import User
from models.db_instance import db
from utils.security import hash_password, verify_password
from utils.validators import validate_email, validate_password


def register_user(full_name: str, email: str, password: str,
                  age=None, gender=None, height_cm=None,
                  weight_kg=None, blood_type=None) -> tuple[dict | None, str]:
    """Register a new user. Returns (user_dict, error_message)."""
    # Validate inputs
    if not full_name or len(full_name.strip()) < 2:
        return None, "Full name must be at least 2 characters."
    if not validate_email(email):
        return None, "Invalid email address."
    ok, msg = validate_password(password)
    if not ok:
        return None, msg

    # Check duplicate
    if User.query.filter_by(email=email.lower()).first():
        return None, "An account with this email already exists."

    user = User(
        full_name     = full_name.strip(),
        email         = email.lower(),
        password_hash = hash_password(password),
        age           = age,
        gender        = gender,
        height_cm     = height_cm,
        weight_kg     = weight_kg,
        blood_type    = blood_type,
    )
    db.session.add(user)
    db.session.commit()
    return user.to_dict(), ""


def authenticate_user(email: str, password: str) -> tuple[dict | None, str]:
    """Authenticate user. Returns (user_dict, error_message)."""
    user = User.query.filter_by(email=email.lower()).first()
    if not user:
        return None, "No account found with this email."
    if not verify_password(password, user.password_hash):
        return None, "Incorrect password."
    return user.to_dict(), ""


def get_user_by_id(user_id: int) -> User | None:
    return User.query.get(user_id)
