import uuid
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, g
from database import get_db
from config import SESSION_HOURS


def create_session(user_id, ip_address=None, user_agent=None):
    db = get_db()
    # Invalidate all previous active sessions for this user
    db.execute(
        "UPDATE sessions SET is_active = 0 WHERE user_id = ?",
        (user_id,)
    )
    token = str(uuid.uuid4())
    expires_at = (datetime.utcnow() + timedelta(hours=SESSION_HOURS)).isoformat()
    db.execute(
        """INSERT INTO sessions (user_id, token, ip_address, user_agent, expires_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, token, ip_address, user_agent, expires_at)
    )
    db.commit()
    return token


def get_session(token):
    db = get_db()
    row = db.execute(
        """SELECT s.*, u.id as uid FROM sessions s
           JOIN users u ON s.user_id = u.id
           WHERE s.token = ? AND s.is_active = 1 AND s.expires_at > datetime('now')
             AND u.is_active = 1""",
        (token,)
    ).fetchone()
    return dict(row) if row else None


def invalidate_session(token):
    db = get_db()
    db.execute(
        "UPDATE sessions SET is_active = 0 WHERE token = ?",
        (token,)
    )
    db.commit()


def get_current_user():
    return g.get('current_user', None)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('X-Session-Token')
        if not token:
            return jsonify({'error': 'Authentication required', 'code': 'NO_TOKEN'}), 401
        session = get_session(token)
        if not session:
            return jsonify({'error': 'Invalid or expired session', 'code': 'INVALID_TOKEN'}), 401
        from models.user import get_user_by_id
        user = get_user_by_id(session['user_id'])
        if not user or not user['is_active']:
            return jsonify({'error': 'Account disabled', 'code': 'ACCOUNT_DISABLED'}), 403
        g.current_user = user
        g.session_token = token
        g.session_id = str(session['id'])
        return f(*args, **kwargs)
    return decorated


def require_permission(perm):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user = get_current_user()
            if not user or not user.get(perm):
                return jsonify({'error': 'Permission denied', 'code': 'FORBIDDEN'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator
