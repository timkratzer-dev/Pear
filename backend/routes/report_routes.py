from flask import Blueprint, jsonify
from auth import login_required

bp = Blueprint('reports', __name__)


@bp.route('', methods=['GET'])
@login_required
def list_reports():
    # TODO: Phase 5
    return jsonify([])


@bp.route('/generate', methods=['POST'])
@login_required
def generate_report():
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501


@bp.route('/<int:report_id>/download', methods=['GET'])
@login_required
def download_report(report_id):
    return jsonify({'error': 'Not implemented', 'code': 'NOT_IMPLEMENTED'}), 501
