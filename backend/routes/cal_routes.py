from flask import Blueprint, jsonify
from auth import login_required

bp = Blueprint('calibrations', __name__)


@bp.route('/calibrations', methods=['GET'])
@login_required
def list_calibrations():
    # TODO: Phase 4
    return jsonify({'items': [], 'total': 0})


@bp.route('/calibrations', methods=['POST'])
@login_required
def create_calibration():
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/calibrations/<int:cal_id>', methods=['GET'])
@login_required
def get_calibration(cal_id):
    return jsonify({})


@bp.route('/calibrations/<int:cal_id>', methods=['PATCH'])
@login_required
def update_calibration(cal_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/calibrations/<int:cal_id>/complete', methods=['POST'])
@login_required
def complete_calibration(cal_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/calibrations/<int:cal_id>/void', methods=['POST'])
@login_required
def void_calibration(cal_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501
