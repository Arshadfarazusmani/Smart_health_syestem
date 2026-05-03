"""
Smart Health System — DB helper utilities
"""
from models.db_instance import db


def commit_or_rollback():
    """Commit the session; rollback on error."""
    try:
        db.session.commit()
        return True
    except Exception as exc:
        db.session.rollback()
        raise exc
