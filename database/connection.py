import sqlite3
import os
from datetime import datetime
from typing import Optional


class DatabaseConnection:
    _instance: Optional['DatabaseConnection'] = None
    _connection: Optional[sqlite3.Connection] = None
    
    def __new__(cls, db_path: str = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, db_path: str = None):
        if self._connection is None:
            if db_path is None:
                db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'knowledge.db')
            self.db_path = db_path
            self._ensure_data_directory()
            self._connect()
            self._initialize_database()
    
    def _ensure_data_directory(self):
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    def _connect(self):
        self._connection = sqlite3.connect(self.db_path, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
        self._connection.row_factory = sqlite3.Row
    
    def _initialize_database(self):
        cursor = self._connection.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_favorite BOOLEAN DEFAULT 0,
                is_deleted BOOLEAN DEFAULT 0,
                deleted_at TIMESTAMP
            )
        ''')
        
        self._migrate_database()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS note_tags (
                note_id INTEGER,
                tag_id INTEGER,
                PRIMARY KEY (note_id, tag_id),
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS note_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_note_id INTEGER NOT NULL,
                to_note_title TEXT NOT NULL,
                to_note_id INTEGER,
                link_type TEXT DEFAULT 'internal',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (from_note_id) REFERENCES notes(id) ON DELETE CASCADE,
                FOREIGN KEY (to_note_id) REFERENCES notes(id) ON DELETE SET NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recent_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                accessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_notes_title ON notes(title)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_notes_updated_at ON notes(updated_at)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_tags_name ON tags(name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_note_links_from ON note_links(from_note_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_note_links_to ON note_links(to_note_title)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_recent_notes_accessed_at ON recent_notes(accessed_at)')
        
        self._connection.commit()
    
    def _migrate_database(self):
        cursor = self._connection.cursor()
        
        try:
            cursor.execute('ALTER TABLE notes ADD COLUMN is_deleted BOOLEAN DEFAULT 0')
        except sqlite3.OperationalError:
            pass
        
        try:
            cursor.execute('ALTER TABLE notes ADD COLUMN deleted_at TIMESTAMP')
        except sqlite3.OperationalError:
            pass
        
        self._connection.commit()
    
    def get_connection(self) -> sqlite3.Connection:
        if self._connection is None:
            self._connect()
        return self._connection
    
    def close(self):
        if self._connection:
            self._connection.close()
            self._connection = None
            DatabaseConnection._instance = None
    
    def commit(self):
        if self._connection:
            self._connection.commit()
    
    def rollback(self):
        if self._connection:
            self._connection.rollback()
