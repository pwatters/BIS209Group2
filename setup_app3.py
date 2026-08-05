"""
Database Setup for Note-Taking Application
BIS312 - Software Security and Quality Assurance
"""

import sqlite3
from datetime import datetime, timedelta

def setup_database():
    conn = sqlite3.connect('app3_notes.db')
    cursor = conn.cursor()
    
    # Drop existing table if it exists
    cursor.execute('DROP TABLE IF EXISTS notes')
    
    # Create notes table
    cursor.execute('''
        CREATE TABLE notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            created_at TEXT
        )
    ''')
    
    # Insert sample notes
    base_date = datetime.now()
    
    sample_notes = [
        (
            'Welcome to Notes App',
            'This is your personal note-taking application. You can create, edit, and organize notes by category.',
            'General',
            (base_date - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S')
        ),
        (
            'Meeting Notes - Q1 Planning',
            'Discussed Q1 goals:\n- Launch new feature\n- Improve security\n- Expand team\nAction items: Schedule follow-up meeting',
            'Work',
            (base_date - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S')
        ),
        (
            'Shopping List',
            'Groceries needed:\n- Milk\n- Eggs\n- Bread\n- Coffee\n- Vegetables',
            'Personal',
            (base_date - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S')
        ),
        (
            'Book Recommendations',
            'Books to read:\n1. Clean Code\n2. The Pragmatic Programmer\n3. Security Engineering',
            'Personal',
            (base_date - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
        ),
        (
            'Project Ideas',
            'Ideas for new projects:\n- Mobile app for expense tracking\n- Secure file sharing service\n- Task automation tool',
            'Work',
            base_date.strftime('%Y-%m-%d %H:%M:%S')
        ),
    ]
    
    cursor.executemany(
        'INSERT INTO notes (title, content, category, created_at) VALUES (?, ?, ?, ?)',
        sample_notes
    )
    
    conn.commit()
    
    # Verify
    cursor.execute('SELECT COUNT(*) FROM notes')
    count = cursor.fetchone()[0]
    
    print('=' * 60)
    print('Database Setup Complete!')
    print('=' * 60)
    print(f'Created {count} sample notes')
    print('Categories: General, Work, Personal')
    print('=' * 60)
    
    conn.close()

if __name__ == '__main__':
    setup_database()
