import json
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db


def get_user_by_username(username):
    db = get_db()
    row = db.execute(
        """SELECT u.*, r.name as role_name, r.display_name as role_display,
                  r.can_add_assets, r.can_approve_assets, r.can_perform_cal,
                  r.can_approve_cal, r.can_manage_users, r.can_view_audit, r.can_edit_config
           FROM users u JOIN roles r ON u.role_id = r.id
           WHERE u.username = ? AND u.is_active = 1""",
        (username,)
    ).fetchone()
    return dict(row) if row else None


def get_user_by_id(user_id):
    db = get_db()
    row = db.execute(
        """SELECT u.*, r.name as role_name, r.display_name as role_display,
                  r.can_add_assets, r.can_approve_assets, r.can_perform_cal,
                  r.can_approve_cal, r.can_manage_users, r.can_view_audit, r.can_edit_config
           FROM users u JOIN roles r ON u.role_id = r.id
           WHERE u.id = ?""",
        (user_id,)
    ).fetchone()
    return dict(row) if row else None


def verify_password(user, password):
    return check_password_hash(user['password_hash'], password)


def hash_password(password):
    return generate_password_hash(password)


def validate_password_strength(password):
    if len(password) < 8:
        return False, 'Password must be at least 8 characters'
    if not any(c.isupper() for c in password):
        return False, 'Password must contain at least one uppercase letter'
    if not any(c.islower() for c in password):
        return False, 'Password must contain at least one lowercase letter'
    if not any(c.isdigit() for c in password):
        return False, 'Password must contain at least one number'
    return True, None


def update_password(user_id, new_hash):
    db = get_db()
    db.execute(
        "UPDATE users SET password_hash = ?, must_change_pw = 0 WHERE id = ?",
        (new_hash, user_id)
    )
    db.commit()


def update_last_login(user_id):
    db = get_db()
    db.execute(
        "UPDATE users SET last_login = datetime('now') WHERE id = ?",
        (user_id,)
    )
    db.commit()


def create_user(username, email, full_name, role_id, password,
                department=None, employee_id=None, created_by=None):
    db = get_db()
    pw_hash = generate_password_hash(password)
    cursor = db.execute(
        """INSERT INTO users (username, email, full_name, role_id, password_hash,
                              department, employee_id, must_change_pw, created_by)
           VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)""",
        (username, email, full_name, role_id, pw_hash, department, employee_id, created_by)
    )
    db.commit()
    return cursor.lastrowid


def list_users():
    db = get_db()
    rows = db.execute(
        """SELECT u.id, u.username, u.email, u.full_name, u.department,
                  u.employee_id, u.is_active, u.must_change_pw, u.last_login,
                  u.created_at, r.name as role_name, r.display_name as role_display
           FROM users u JOIN roles r ON u.role_id = r.id
           ORDER BY u.full_name"""
    ).fetchall()
    return [dict(r) for r in rows]


def build_permissions(user):
    return {
        'can_add_assets':     bool(user.get('can_add_assets')),
        'can_approve_assets': bool(user.get('can_approve_assets')),
        'can_perform_cal':    bool(user.get('can_perform_cal')),
        'can_approve_cal':    bool(user.get('can_approve_cal')),
        'can_manage_users':   bool(user.get('can_manage_users')),
        'can_view_audit':     bool(user.get('can_view_audit')),
        'can_edit_config':    bool(user.get('can_edit_config')),
    }
