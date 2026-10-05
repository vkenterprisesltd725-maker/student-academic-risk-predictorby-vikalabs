import sqlite3
from config.config import DB_PATH

def update_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sections (
        section_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')
    
    # Seed if empty
    cursor.execute("SELECT COUNT(*) FROM sections")
    if cursor.fetchone()[0] == 0:
        defaults = ["A", "B", "C", "D"]
        for d in defaults:
            cursor.execute("INSERT OR IGNORE INTO sections (name) VALUES (?)", (d,))
            
    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_db()
