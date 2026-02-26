from database import get_db_connection

def migrate():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        print("Adding created_by column to connections table...")
        cursor.execute('ALTER TABLE connections ADD COLUMN created_by INTEGER')
        conn.commit()
        print("Migration successful.")
    except Exception as e:
        print(f"Migration error (maybe column exists?): {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    migrate()
