from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db_connection
from datetime import datetime, timedelta

connections_bp = Blueprint('connections', __name__)

@connections_bp.route('/', methods=['POST'])
@jwt_required()
def create_connection():
    data = request.get_json()
    user_id = str(get_jwt_identity()) # JWT identity is user ID

    required_fields = ['checkpoint_name', 'cluster', 'location', 'connection_name', 
                       'recharge_amount', 'tenure_value', 'tenure_unit', 
                       'last_recharge_date', 'expire_date']
    
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing field: {field}"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check status based on expire_date
        expire_date = datetime.strptime(data['expire_date'], '%Y-%m-%d')
        today = datetime.now()
        status = 'Active'
        if expire_date < today:
            status = 'Expired'
        elif (expire_date - today).days <= 10:
            status = 'Expiring Soon'

        # Insert Connection with created_by
        cursor.execute('''
            INSERT INTO connections (checkpoint_name, cluster, location, connection_name, 
                                     recharge_amount, tenure_value, tenure_unit, 
                                     last_recharge_date, expire_date, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data['checkpoint_name'], data['cluster'], data['location'], data['connection_name'],
              float(data['recharge_amount']), int(data['tenure_value']), data['tenure_unit'],
              data['last_recharge_date'], data['expire_date'], status, user_id))
        
        connection_id = cursor.lastrowid

        # Add to Recharge History
        cursor.execute('''
            INSERT INTO recharge_history (connection_id, recharge_amount, recharge_date, 
                                          tenure_value, tenure_unit, expire_date, updated_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (connection_id, float(data['recharge_amount']), data['last_recharge_date'],
              int(data['tenure_value']), data['tenure_unit'], data['expire_date'], user_id))

        # Audit Log
        cursor.execute('''
            INSERT INTO audit_logs (user_id, action, details)
            VALUES (?, ?, ?)
        ''', (user_id, 'CREATE_CONNECTION', f"Created connection: {data['connection_name']} at {data['checkpoint_name']}"))

        conn.commit()
        return jsonify({"msg": "Connection created successfully", "id": connection_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"msg": str(e)}), 500
    finally:
        conn.close()

@connections_bp.route('/', methods=['GET'])
@jwt_required()
def get_connections():
    user_id = str(get_jwt_identity())
    conn = get_db_connection()
    
    # Auto-update status before fetching
    cursor = conn.cursor()
    today = datetime.now().strftime('%Y-%m-%d')
    soon = (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d')
    
    cursor.execute("UPDATE connections SET status = 'Expired' WHERE expire_date < ?", (today,))
    cursor.execute("UPDATE connections SET status = 'Expiring Soon' WHERE expire_date >= ? AND expire_date <= ? AND status != 'Expired'", (today, soon))
    cursor.execute("UPDATE connections SET status = 'Active' WHERE expire_date > ? AND status NOT IN ('Expired', 'Expiring Soon')", (soon,))
    conn.commit()

    # Filter connections by created_by
    # Admin (user ID 1) can potentially see all, but user asked to only show same logins data. 
    # I'll stick to strict isolation for all users for now.
    connections = conn.execute('SELECT * FROM connections WHERE created_by = ?', (user_id,)).fetchall()
    conn.close()
    return jsonify([dict(row) for row in connections]), 200

@connections_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_connection(id):
    user_id = str(get_jwt_identity())
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if record exists and belongs to user
        conn_data = cursor.execute('SELECT connection_name FROM connections WHERE id = ? AND created_by = ?', (id, user_id)).fetchone()
        if not conn_data:
             return jsonify({"msg": "Unauthorized or record not found"}), 403

        cursor.execute('''
            INSERT INTO audit_logs (user_id, action, details)
            VALUES (?, ?, ?)
        ''', (user_id, 'DELETE_CONNECTION', f"Deleted connection: {conn_data['connection_name']} (ID: {id})"))
        
        cursor.execute('DELETE FROM connections WHERE id = ?', (id,))
        cursor.execute('DELETE FROM recharge_history WHERE connection_id = ?', (id,))
        conn.commit()
        return jsonify({"msg": "Connection deleted"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"msg": str(e)}), 500
    finally:
        conn.close()

@connections_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    user_id = str(get_jwt_identity())
    conn = get_db_connection()
    cursor = conn.cursor()
    
    active = cursor.execute("SELECT COUNT(*) FROM connections WHERE status = 'Active' AND created_by = ?", (user_id,)).fetchone()[0]
    expiring = cursor.execute("SELECT COUNT(*) FROM connections WHERE status = 'Expiring Soon' AND created_by = ?", (user_id,)).fetchone()[0]
    expired = cursor.execute("SELECT COUNT(*) FROM connections WHERE status = 'Expired' AND created_by = ?", (user_id,)).fetchone()[0]
    
    # Simple monthly total calculation (sum of all recharges in the last 30 days for this user)
    last_30_days = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    monthly_amount = cursor.execute('''
        SELECT SUM(r.recharge_amount) 
        FROM recharge_history r 
        JOIN connections c ON r.connection_id = c.id 
        WHERE r.recharge_date >= ? AND c.created_by = ?
    ''', (last_30_days, user_id)).fetchone()[0] or 0
    
    conn.close()
    return jsonify({
        "active": active,
        "expiring": expiring,
        "expired": expired,
        "monthlyAmount": round(monthly_amount, 2)
    }), 200
