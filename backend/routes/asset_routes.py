from flask import Blueprint, jsonify
from auth import login_required

bp = Blueprint('assets', __name__)


@bp.route('/hierarchy', methods=['GET'])
@login_required
def get_hierarchy():
    # TODO: Phase 3 — full implementation
    return jsonify([])


@bp.route('/equipment', methods=['GET'])
@login_required
def list_equipment():
    return jsonify({'items': [], 'total': 0})


@bp.route('/equipment/<int:eq_id>', methods=['GET'])
@login_required
def get_equipment(eq_id):
    return jsonify({})


@bp.route('/equipment', methods=['POST'])
@login_required
def create_equipment():
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/equipment/<int:eq_id>', methods=['PATCH'])
@login_required
def update_equipment(eq_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/loops', methods=['GET'])
@login_required
def list_loops():
    return jsonify({'items': [], 'total': 0})


@bp.route('/loops/<int:loop_id>', methods=['GET'])
@login_required
def get_loop(loop_id):
    return jsonify({})


@bp.route('/loops', methods=['POST'])
@login_required
def create_loop():
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/loops/<int:loop_id>', methods=['PATCH'])
@login_required
def update_loop(loop_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/loops/<int:loop_id>/approve', methods=['POST'])
@login_required
def approve_loop(loop_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/loops/<int:loop_id>/reject', methods=['POST'])
@login_required
def reject_loop(loop_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/instruments', methods=['GET'])
@login_required
def list_instruments():
    return jsonify({'items': [], 'total': 0})


@bp.route('/instruments/<int:inst_id>', methods=['GET'])
@login_required
def get_instrument(inst_id):
    return jsonify({})


@bp.route('/instruments', methods=['POST'])
@login_required
def create_instrument():
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/instruments/<int:inst_id>', methods=['PATCH'])
@login_required
def update_instrument(inst_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/instruments/<int:inst_id>/approve', methods=['POST'])
@login_required
def approve_instrument(inst_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/instruments/<int:inst_id>/reject', methods=['POST'])
@login_required
def reject_instrument(inst_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/test-instruments', methods=['GET'])
@login_required
def list_test_instruments():
    return jsonify({'items': [], 'total': 0})


@bp.route('/test-instruments/<int:ti_id>', methods=['GET'])
@login_required
def get_test_instrument(ti_id):
    return jsonify({})


@bp.route('/test-instruments', methods=['POST'])
@login_required
def create_test_instrument():
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/test-instruments/<int:ti_id>', methods=['PATCH'])
@login_required
def update_test_instrument(ti_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501
