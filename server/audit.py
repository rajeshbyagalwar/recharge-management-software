from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db_connection


audit_bp = Blueprint('audit', __name__)

@audit_bp.route('/')
@jwt_required()
def get_audit_logs():
    user_id = str(get_jwt_identity())
    conn = get_db_connection()
    
    # Filter logs by user_id
    # Admin might want to see all, but for strict isolation as requested:
    logs = conn.execute('''
        SELECT a.*, u.username 
        FROM audit_logs a 
        JOIN users u ON a.user_id = u.id 
        WHERE a.user_id = ?
        ORDER BY a.timestamp DESC 
        LIMIT 100
    ''', (user_id,)).fetchall()
    
    conn.close()
    return jsonify([dict(row) for row in logs]), 200
