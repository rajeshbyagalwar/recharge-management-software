import sqlite3
import os
from datetime import datetime

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'recharge.db')

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'IT'
    )
    ''')

    # Connections table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS connections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        checkpoint_name TEXT NOT NULL,
        cluster TEXT NOT NULL,
        location TEXT NOT NULL,
        connection_name TEXT NOT NULL,
        recharge_amount REAL NOT NULL,
        tenure_value INTEGER NOT NULL,
        tenure_unit TEXT NOT NULL, -- 'days' or 'months'
        last_recharge_date TEXT NOT NULL,
        expire_date TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Active',
        created_by INTEGER,
        FOREIGN KEY (created_by) REFERENCES users (id)
    )
    ''')

    # Recharge History table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS recharge_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        connection_id INTEGER NOT NULL,
        recharge_amount REAL NOT NULL,
        recharge_date TEXT NOT NULL,
        tenure_value INTEGER NOT NULL,
        tenure_unit TEXT NOT NULL,
        expire_date TEXT NOT NULL,
        updated_by INTEGER NOT NULL,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (connection_id) REFERENCES connections (id),
        FOREIGN KEY (updated_by) REFERENCES users (id)
    )
    ''')

    # Audit Logs table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        action TEXT NOT NULL,
        details TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Create a default admin and requested users if not exists
    default_users = [
        ('admin', 'admin123', 'Admin'),
        ('krishna', 'krishna1907', 'IT'),
        ('nellore', 'nellore1907', 'IT'),
        ('prakasham', 'prakasham1907', 'IT'),
        ('guntur', 'guntur1907', 'IT')
    ]
    
    for username, password, role in default_users:
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        if not cursor.fetchone():
            # In production, these should be hashed. The login logic handles both plain and hashed for initial setup.
            cursor.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
                           (username, password, role))

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
