from flask import Blueprint, jsonify, request
from auth import login_required, require_permission
from models.user import list_users, create_user, get_user_by_id, build_permissions
from database import get_db

bp = Blueprint('admin', __name__)


@bp.route('/users', methods=['GET'])
@login_required
@require_permission('can_manage_users')
def get_users():
    return jsonify(list_users())


@bp.route('/users', methods=['POST'])
@login_required
@require_permission('can_manage_users')
def add_user():
    data = request.get_json()
    from auth import get_current_user
    current = get_current_user()
    try:
        uid = create_user(
            username=data['username'],
            email=data['email'],
            full_name=data['full_name'],
            role_id=data['role_id'],
            password=data.get('password', 'CalTrack2025!'),
            department=data.get('department'),
            employee_id=data.get('employee_id'),
            created_by=current['id']
        )
        return jsonify({'id': uid, 'message': 'User created'}), 201
    except Exception as e:
        return jsonify({'error': str(e), 'code': 'CREATE_FAILED'}), 400


@bp.route('/users/<int:user_id>', methods=['PATCH'])
@login_required
@require_permission('can_manage_users')
def update_user(user_id):
    # TODO: Phase 6
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/users/<int:user_id>/deactivate', methods=['PATCH'])
@login_required
@require_permission('can_manage_users')
def deactivate_user(user_id):
    db = get_db()
    db.execute("UPDATE users SET is_active = 0 WHERE id = ?", (user_id,))
    db.commit()
    return jsonify({'message': 'User deactivated'})


@bp.route('/users/<int:user_id>/reset-password', methods=['PATCH'])
@login_required
@require_permission('can_manage_users')
def reset_password(user_id):
    from werkzeug.security import generate_password_hash
    data = request.get_json() or {}
    new_pw = data.get('password', 'CalTrack2025!')
    pw_hash = generate_password_hash(new_pw)
    db = get_db()
    db.execute(
        "UPDATE users SET password_hash = ?, must_change_pw = 1 WHERE id = ?",
        (pw_hash, user_id)
    )
    db.commit()
    return jsonify({'message': 'Password reset'})


@bp.route('/audit-log', methods=['GET'])
@login_required
@require_permission('can_view_audit')
def audit_log():
    # TODO: Phase 6 — full filtering
    db = get_db()
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 50))
    offset = (page - 1) * per_page
    total = db.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
    rows = db.execute(
        """SELECT a.*, u.full_name as changed_by_name
           FROM audit_log a LEFT JOIN users u ON a.changed_by = u.id
           ORDER BY a.changed_at DESC LIMIT ? OFFSET ?""",
        (per_page, offset)
    ).fetchall()
    return jsonify({
        'total': total,
        'page': page,
        'items': [dict(r) for r in rows]
    })


@bp.route('/config/instrument-types', methods=['GET'])
@login_required
def config_instrument_types():
    db = get_db()
    rows = db.execute("SELECT * FROM instrument_types ORDER BY sort_order, name").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route('/config/classifications', methods=['GET'])
@login_required
def config_classifications():
    db = get_db()
    rows = db.execute("SELECT * FROM classification_types ORDER BY priority").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route('/config/cal-strategies', methods=['GET'])
@login_required
def config_cal_strategies():
    db = get_db()
    rows = db.execute("SELECT * FROM cal_strategies ORDER BY code").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route('/config/manufacturers', methods=['GET'])
@login_required
def config_manufacturers():
    db = get_db()
    rows = db.execute("SELECT * FROM manufacturers ORDER BY name").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route('/config/manufacturers', methods=['POST'])
@login_required
@require_permission('can_edit_config')
def add_manufacturer():
    data = request.get_json()
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO manufacturers (name, website, support_contact) VALUES (?, ?, ?)",
            (data['name'], data.get('website'), data.get('support_contact'))
        )
        db.commit()
        return jsonify({'id': cursor.lastrowid}), 201
    except Exception as e:
        return jsonify({'error': str(e), 'code': 'CREATE_FAILED'}), 400


@bp.route('/config/locations', methods=['GET'])
@login_required
def config_locations():
    db = get_db()
    rows = db.execute("SELECT * FROM locations ORDER BY description").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route('/config/locations', methods=['POST'])
@login_required
@require_permission('can_edit_config')
def add_location():
    data = request.get_json()
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO locations (room_number, description, area, building) VALUES (?, ?, ?, ?)",
            (data.get('room_number'), data['description'], data.get('area'), data.get('building', 'Main'))
        )
        db.commit()
        return jsonify({'id': cursor.lastrowid}), 201
    except Exception as e:
        return jsonify({'error': str(e), 'code': 'CREATE_FAILED'}), 400


@bp.route('/config/roles', methods=['GET'])
@login_required
def config_roles():
    db = get_db()
    rows = db.execute("SELECT * FROM roles ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])
