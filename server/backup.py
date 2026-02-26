from flask import Blueprint, jsonify, send_file
from flask_jwt_extended import jwt_required
import shutil
import os
from database import DATABASE_PATH


backup_bp = Blueprint('backup', __name__)

BACKUP_DIR = os.path.join(os.path.dirname(__file__), 'backups')

if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

@backup_bp.route('/create', methods=['GET'])
@jwt_required()
def create_backup():
    try:
        filename = f"backup_{os.path.basename(DATABASE_PATH)}"
        backup_path = os.path.join(BACKUP_DIR, filename)
        shutil.copy2(DATABASE_PATH, backup_path)
        return send_file(backup_path, as_attachment=True, download_name=filename), 200
    except Exception as e:
        return jsonify({"msg": str(e)}), 500

@backup_bp.route('/list', methods=['GET'])
@jwt_required()
def list_backups():
    files = os.listdir(BACKUP_DIR)
    return jsonify(files), 200
