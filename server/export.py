from flask import Blueprint, request, send_file, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import get_db_connection
import openpyxl
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

export_bp = Blueprint('export', __name__)

@export_bp.route('/excel', methods=['GET'])
@jwt_required()
def export_excel():
    user_id = str(get_jwt_identity())
    conn = get_db_connection()
    connections = conn.execute('SELECT * FROM connections WHERE created_by = ?', (user_id,)).fetchall()
    conn.close()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Connections"

    headers = ['ID', 'Checkpoint', 'Cluster', 'Location', 'Connection', 'Amount', 'Tenure', 'Last Recharge', 'Expiry', 'Status']
    ws.append(headers)

    for c in connections:
        ws.append([c['id'], c['checkpoint_name'], c['cluster'], c['location'], c['connection_name'], 
                   c['recharge_amount'], f"{c['tenure_value']} {c['tenure_unit']}", 
                   c['last_recharge_date'], c['expire_date'], c['status']])

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 
                     as_attachment=True, download_name='connections_report.xlsx')

@export_bp.route('/pdf', methods=['GET'])
@jwt_required()
def export_pdf():
    user_id = str(get_jwt_identity())
    conn = get_db_connection()
    connections = conn.execute('SELECT * FROM connections WHERE created_by = ?', (user_id,)).fetchall()
    conn.close()

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 750, "Recharge Connections Report")
    
    p.setFont("Helvetica", 10)
    y = 700
    headers = "ID | Checkpoint | Connection | Amount | Expiry | Status"
    p.drawString(50, y, headers)
    y -= 20

    for c in connections:
        line = f"{c['id']} | {c['checkpoint_name']} | {c['connection_name']} | ₹{c['recharge_amount']} | {c['expire_date']} | {c['status']}"
        p.drawString(50, y, line)
        y -= 15
        if y < 50:
            p.showPage()
            y = 750

    p.save()
    buffer.seek(0)
    return send_file(buffer, mimetype='application/pdf', as_attachment=True, download_name='connections_report.pdf')
