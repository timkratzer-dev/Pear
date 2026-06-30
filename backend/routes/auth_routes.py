from flask import Blueprint, request, jsonify, g
from database import get_db
from auth import (create_session, invalidate_session, login_required,
                  get_current_user)
from models.user import (get_user_by_username, verify_password, update_last_login,
                         update_password, hash_password, validate_password_strength,
                         build_permissions, get_user_by_id)

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password required', 'code': 'MISSING_FIELDS'}), 400

    user = get_user_by_username(data['username'])
    if not user:
        return jsonify({'error': 'Invalid credentials', 'code': 'INVALID_CREDENTIALS'}), 401
    if not user['is_active']:
        return jsonify({'error': 'Account disabled', 'code': 'ACCOUNT_DISABLED'}), 403
    if not verify_password(user, data['password']):
        return jsonify({'error': 'Invalid credentials', 'code': 'INVALID_CREDENTIALS'}), 401

    ip = request.remote_addr
    ua = request.headers.get('User-Agent', '')
    token = create_session(user['id'], ip, ua)
    update_last_login(user['id'])

    return jsonify({
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'full_name': user['full_name'],
            'role': user['role_name'],
            'role_display': user['role_display'],
            'must_change_pw': bool(user['must_change_pw']),
            'permissions': build_permissions(user)
        }
    })


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    token = request.headers.get('X-Session-Token')
    invalidate_session(token)
    return jsonify({'message': 'Logged out'})


@bp.route('/me', methods=['GET'])
@login_required
def me():
    user = get_current_user()
    return jsonify({
        'id': user['id'],
        'username': user['username'],
        'full_name': user['full_name'],
        'email': user['email'],
        'role': user['role_name'],
        'role_display': user['role_display'],
        'department': user['department'],
        'must_change_pw': bool(user['must_change_pw']),
        'role_permissions': build_permissions(user)
    })


@bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body required', 'code': 'MISSING_FIELDS'}), 400

    current_pw = data.get('current_password', '')
    new_pw = data.get('new_password', '')

    if not current_pw or not new_pw:
        return jsonify({'error': 'Both current and new password required', 'code': 'MISSING_FIELDS'}), 400

    user = get_current_user()
    # Reload to get fresh hash
    user = get_user_by_id(user['id'])

    if not verify_password(user, current_pw):
        return jsonify({'error': 'Current password is incorrect', 'code': 'INVALID_CURRENT'}), 400

    if verify_password(user, new_pw):
        return jsonify({'error': 'New password must differ from current password', 'code': 'SAME_PASSWORD'}), 400

    valid, msg = validate_password_strength(new_pw)
    if not valid:
        return jsonify({'error': msg, 'code': 'WEAK_PASSWORD'}), 400

    new_hash = hash_password(new_pw)
    update_password(user['id'], new_hash)
    return jsonify({'message': 'Password updated'})
