from flask import Blueprint, jsonify
from auth import login_required

bp = Blueprint('schedule', __name__)


@bp.route('/summary', methods=['GET'])
@login_required
def summary():
    # TODO: Phase 5
    return jsonify({
        'total_instruments': 0,
        'total_loops': 0,
        'overdue_loops': 0,
        'overdue_instruments': 0,
        'due_7_days': 0,
        'due_30_days': 0,
        'oot_open': 0,
        'pending_approval': 0,
        'compliance_rate_pct': 100.0,
        'last_updated': None
    })


@bp.route('/overdue', methods=['GET'])
@login_required
def overdue():
    return jsonify([])


@bp.route('/upcoming', methods=['GET'])
@login_required
def upcoming():
    return jsonify([])


@bp.route('/pending-approval', methods=['GET'])
@login_required
def pending_approval():
    return jsonify({'loops': [], 'instruments': []})
