from flask import Blueprint, jsonify
from utils.time_utils import utcnow

meta_bp = Blueprint('meta', __name__)


@meta_bp.route('/health')
def health():
    return jsonify({'status': 'ok', 'timestamp': str(utcnow())})


@meta_bp.route('/')
def index():
    return jsonify({'message': 'Task Manager API', 'version': '1.0'})
