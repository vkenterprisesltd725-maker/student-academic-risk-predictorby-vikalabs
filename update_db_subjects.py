import sqlite3
from config.config import DB_PATH

def update_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS subjects (
        subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')
    
    # Seed if empty
    cursor.execute("SELECT COUNT(*) FROM subjects")
    if cursor.fetchone()[0] == 0:
        defaults = ["Mathematics", "Physics", "Computer Science", "Database Systems", "Operating Systems"]
        for d in defaults:
            cursor.execute("INSERT OR IGNORE INTO subjects (name) VALUES (?)", (d,))
            
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
