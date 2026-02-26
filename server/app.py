from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import timedelta
import os

from auth import auth_bp
from connections import connections_bp
from audit import audit_bp
from export import export_bp
from backup import backup_bp
from database import init_db

app = Flask(__name__)
# Secure Configuration
app.config['JWT_SECRET_KEY'] = 'recharge-super-secret-key' # Change in production
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)
app.config['JWT_TOKEN_LOCATION'] = ['headers', 'query_string']
app.config['JWT_QUERY_STRING_NAME'] = 'token'

CORS(app)
jwt = JWTManager(app)

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(connections_bp, url_prefix='/api/connections')
app.register_blueprint(audit_bp, url_prefix='/api/audit')
app.register_blueprint(export_bp, url_prefix='/api/export')
app.register_blueprint(backup_bp, url_prefix='/api/backup')





# Serve static files from the client directory
@app.route('/')
def index():
    return send_from_directory('../client', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('../client', path)

# Error handler for 404 to support SPA routing if needed
@app.errorhandler(404)
def not_found(e):
    return send_from_directory('../client', 'index.html')

if __name__ == '__main__':
    # Initialize DB on start
    init_db()
    app.run(debug=True, port=5000)
