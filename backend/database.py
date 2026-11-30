# ==============================================================================
# IIT Patna CSE Department Portal - Team 27 Capstone Project
# Database Helper Module (SQLite3)
# ==============================================================================

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'database.db')

def get_db_connection():
    """Create and return a database connection with Row factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize all SQLite tables for the department portal."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Announcements Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            link TEXT,
            date_posted TEXT NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    ''')

    # 2. Faculty Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            designation TEXT NOT NULL,
            specialization TEXT NOT NULL,
            email TEXT NOT NULL,
            office TEXT NOT NULL,
            image_url TEXT NOT NULL
        )
    ''')

    # 3. Events Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            event_date TEXT NOT NULL,
            venue TEXT NOT NULL,
            description TEXT NOT NULL,
            event_type TEXT NOT NULL, -- 'upcoming' or 'past'
            image_url TEXT NOT NULL
        )
    ''')

    # 4. Event Registrations Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS event_registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            roll_number TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL,
            event_name TEXT NOT NULL,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 5. Student Queries & Grievances Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            email TEXT NOT NULL,
            category TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Pending'
        )
    ''')

    # 6. Courses Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code TEXT NOT NULL,
            course_name TEXT NOT NULL,
            credits TEXT NOT NULL,
            program TEXT NOT NULL, -- 'B.Tech', 'M.Tech', 'Ph.D.'
            semester TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()
    print("Database tables initialized successfully at:", DB_PATH)

if __name__ == '__main__':
    init_db()
