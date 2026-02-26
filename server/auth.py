import hmac
import hashlib
import os
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from database import get_db_connection


auth_bp = Blueprint('auth', __name__)

# In a real app, use a strong environment variable for the salt/secret
SECRET_SALT = b'recharge_secure_salt'

def hash_password(password):
    """Simple PBKDF2 hashing for secure password storage."""
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), SECRET_SALT, 100000).hex()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"msg": "Missing username or password"}), 400

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()

    if user:
        # For the initial 'admin123' check before hashing is fully integrated in a registry flow
        # In a real flow, you'd always check hash_password(password) == user['password']
        # For simplicity in this demo/init phase, we'll check both
        if password == user['password'] or hash_password(password) == user['password']:
            # Identity must be a string in some versions/configs of flask-jwt-extended
            access_token = create_access_token(identity=str(user['id']))
            return jsonify(access_token=access_token, role=user['role'], username=user['username']), 200
    
    return jsonify({"msg": "Bad username or password"}), 401

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    identity = get_jwt_identity()
    return jsonify(identity), 200
