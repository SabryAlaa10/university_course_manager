import sqlite3
import os
from contextlib import contextmanager

DB_PATH = "university_cms.db"

@contextmanager
def get_db_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        yield conn
    finally:
        conn.close()

def get_connection():
    # Legacy support, but better use get_db_connection() context manager
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Subjects table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                icon TEXT DEFAULT '📖',
                description TEXT
            )
        ''')
        
        # Files table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                path TEXT NOT NULL,
                size INTEGER,
                download_count INTEGER DEFAULT 0,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects (id)
            )
        ''')
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )
        ''')

        # Tasks table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_id INTEGER,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'Pending',
                due_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (file_id) REFERENCES files (id)
            )
        ''')
        
        conn.commit()

def add_subject(name, icon, description=""):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO subjects (name, icon, description) VALUES (?, ?, ?)", (name, icon, description))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

def get_subjects():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM subjects")
        rows = cursor.fetchall()
        return rows

def add_file_record(subject_id, name, category, path, size):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO files (subject_id, name, category, path, size) 
            VALUES (?, ?, ?, ?, ?)
        """, (subject_id, name, category, path, size))
        conn.commit()

def get_files_by_subject(subject_id, category=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if category:
            cursor.execute("SELECT * FROM files WHERE subject_id = ? AND category = ?", (subject_id, category))
        else:
            cursor.execute("SELECT * FROM files WHERE subject_id = ?", (subject_id,))
        rows = cursor.fetchall()
        return rows

def increment_download(file_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE files SET download_count = download_count + 1 WHERE id = ?", (file_id,))
        conn.commit()

def search_files(query):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT f.*, s.name as subject_name 
            FROM files f 
            JOIN subjects s ON f.subject_id = s.id 
            WHERE f.name LIKE ? OR s.name LIKE ? OR f.category LIKE ?
        """, (f'%{query}%', f'%{query}%', f'%{query}%'))
        rows = cursor.fetchall()
        return rows

# TASK MANAGEMENT FUNCTIONS
def add_task(user_id, title, description="", file_id=None, status="Pending", due_date=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tasks (user_id, file_id, title, description, status, due_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, file_id, title, description, status, due_date))
        conn.commit()

def get_user_tasks(user_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT t.*, f.name as file_name 
            FROM tasks t 
            LEFT JOIN files f ON t.file_id = f.id 
            WHERE t.user_id = ? 
            ORDER BY t.created_at DESC
        """, (user_id,))
        rows = cursor.fetchall()
        return rows

def update_task_status(task_id, status):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
        conn.commit()

def delete_task(task_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()

def get_user_id(username):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        res = cursor.fetchone()
        return res[0] if res else None
