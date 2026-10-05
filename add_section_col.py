import sqlite3
from config.config import DB_PATH

def update_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE students ADD COLUMN section TEXT DEFAULT 'A'")
        print("Column 'section' added.")
    except sqlite3.OperationalError as e:
        print("Column might already exist or error:", e)
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    update_db()
