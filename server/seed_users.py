from database import get_db_connection
from auth import hash_password

def seed_requested_users():
    users = [
        ('krishna', 'krishna1907'),
        ('nellore', 'nellore1907'),
        ('prakasham', 'prakasham1907'),
        ('guntur', 'guntur1907')
    ]
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("Seeding requested users...")
    for username, password in users:
        try:
            hashed = hash_password(password)
            cursor.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', 
                           (username, hashed, 'IT'))
            print(f"Added user: {username}")
        except Exception as e:
            print(f"Error adding {username}: {str(e)}")
            
    conn.commit()
    conn.close()
    print("Done.")

if __name__ == '__main__':
    seed_requested_users()
