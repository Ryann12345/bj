from typing import List, Optional
from datetime import datetime
from .connection import DatabaseConnection
from .models import Note, Tag, NoteLink, RecentNote


class DatabaseOperations:
    def __init__(self, db_connection: DatabaseConnection = None):
        if db_connection is None:
            db_connection = DatabaseConnection()
        self.db = db_connection
        self.conn = db_connection.get_connection()
    
    def create_note(self, title: str, content: str = '') -> Note:
        cursor = self.conn.cursor()
        now = datetime.now()
        cursor.execute(
            'INSERT INTO notes (title, content, created_at, updated_at, is_favorite) VALUES (?, ?, ?, ?, ?)',
            (title, content, now, now, 0)
        )
        note_id = cursor.lastrowid
        self.db.commit()
        return self.get_note_by_id(note_id)
    
    def get_note_by_id(self, note_id: int, include_deleted: bool = False) -> Optional[Note]:
        cursor = self.conn.cursor()
        if include_deleted:
            cursor.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
        else:
            cursor.execute('SELECT * FROM notes WHERE id = ? AND is_deleted = 0', (note_id,))
        row = cursor.fetchone()
        note = Note.from_row(row)
        if note:
            note.tags = self.get_note_tags(note_id)
        return note
    
    def get_note_by_title(self, title: str, include_deleted: bool = False) -> Optional[Note]:
        cursor = self.conn.cursor()
        if include_deleted:
            cursor.execute('SELECT * FROM notes WHERE title = ?', (title,))
        else:
            cursor.execute('SELECT * FROM notes WHERE title = ? AND is_deleted = 0', (title,))
        row = cursor.fetchone()
        note = Note.from_row(row)
        if note:
            note.tags = self.get_note_tags(note.id)
        return note
    
    def update_note(self, note: Note) -> Note:
        cursor = self.conn.cursor()
        now = datetime.now()
        cursor.execute(
            'UPDATE notes SET title = ?, content = ?, updated_at = ?, is_favorite = ?, is_deleted = ?, deleted_at = ? WHERE id = ?',
            (note.title, note.content, now, 1 if note.is_favorite else 0, 
             1 if note.is_deleted else 0, note.deleted_at, note.id)
        )
        self.db.commit()
        return self.get_note_by_id(note.id, include_deleted=True)
    
    def soft_delete_note(self, note_id: int) -> bool:
        cursor = self.conn.cursor()
        now = datetime.now()
        cursor.execute(
            'UPDATE notes SET is_deleted = 1, deleted_at = ? WHERE id = ? AND is_deleted = 0',
            (now, note_id)
        )
        deleted = cursor.rowcount > 0
        self.db.commit()
        return deleted
    
    def restore_note(self, note_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute(
            'UPDATE notes SET is_deleted = 0, deleted_at = NULL WHERE id = ? AND is_deleted = 1',
            (note_id,)
        )
        restored = cursor.rowcount > 0
        self.db.commit()
        return restored
    
    def permanent_delete_note(self, note_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM notes WHERE id = ?', (note_id,))
        deleted = cursor.rowcount > 0
        self.db.commit()
        return deleted
    
    def delete_note(self, note_id: int) -> bool:
        return self.soft_delete_note(note_id)
    
    def get_all_notes(self, sort_by: str = 'updated_at', ascending: bool = False, include_deleted: bool = False) -> List[Note]:
        cursor = self.conn.cursor()
        order_direction = 'ASC' if ascending else 'DESC'
        valid_sort_columns = ['updated_at', 'created_at', 'title']
        if sort_by not in valid_sort_columns:
            sort_by = 'updated_at'
        
        if include_deleted:
            cursor.execute(f'SELECT * FROM notes ORDER BY {sort_by} {order_direction}')
        else:
            cursor.execute(f'SELECT * FROM notes WHERE is_deleted = 0 ORDER BY {sort_by} {order_direction}')
        
        notes = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            note.tags = self.get_note_tags(note.id)
            notes.append(note)
        return notes
    
    def get_deleted_notes(self) -> List[Note]:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM notes WHERE is_deleted = 1 ORDER BY deleted_at DESC')
        notes = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            note.tags = self.get_note_tags(note.id)
            notes.append(note)
        return notes
    
    def get_favorite_notes(self) -> List[Note]:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM notes WHERE is_favorite = 1 AND is_deleted = 0 ORDER BY updated_at DESC')
        notes = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            note.tags = self.get_note_tags(note.id)
            notes.append(note)
        return notes
    
    def search_notes(self, query: str, include_deleted: bool = False) -> List[Note]:
        cursor = self.conn.cursor()
        search_pattern = f'%{query}%'
        
        if include_deleted:
            cursor.execute(
                'SELECT * FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC',
                (search_pattern, search_pattern)
            )
        else:
            cursor.execute(
                'SELECT * FROM notes WHERE (title LIKE ? OR content LIKE ?) AND is_deleted = 0 ORDER BY updated_at DESC',
                (search_pattern, search_pattern)
            )
        
        notes = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            note.tags = self.get_note_tags(note.id)
            notes.append(note)
        return notes
    
    def get_or_create_tag(self, tag_name: str) -> Tag:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM tags WHERE name = ?', (tag_name,))
        row = cursor.fetchone()
        if row:
            return Tag.from_row(row)
        now = datetime.now()
        cursor.execute('INSERT INTO tags (name, created_at) VALUES (?, ?)', (tag_name, now))
        self.db.commit()
        return self.get_or_create_tag(tag_name)
    
    def get_all_tags(self) -> List[Tag]:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM tags ORDER BY name')
        return [Tag.from_row(row) for row in cursor.fetchall()]
    
    def add_tag_to_note(self, note_id: int, tag_name: str):
        tag = self.get_or_create_tag(tag_name)
        cursor = self.conn.cursor()
        try:
            cursor.execute('INSERT INTO note_tags (note_id, tag_id) VALUES (?, ?)', (note_id, tag.id))
            self.db.commit()
        except:
            pass
    
    def remove_tag_from_note(self, note_id: int, tag_name: str):
        cursor = self.conn.cursor()
        cursor.execute('SELECT id FROM tags WHERE name = ?', (tag_name,))
        row = cursor.fetchone()
        if row:
            tag_id = row[0]
            cursor.execute('DELETE FROM note_tags WHERE note_id = ? AND tag_id = ?', (note_id, tag_id))
            self.db.commit()
    
    def get_note_tags(self, note_id: int) -> List[Tag]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT t.* FROM tags t
            JOIN note_tags nt ON t.id = nt.tag_id
            WHERE nt.note_id = ?
            ORDER BY t.name
        ''', (note_id,))
        return [Tag.from_row(row) for row in cursor.fetchall()]
    
    def get_notes_by_tag(self, tag_name: str) -> List[Note]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT n.* FROM notes n
            JOIN note_tags nt ON n.id = nt.note_id
            JOIN tags t ON nt.tag_id = t.id
            WHERE t.name = ?
            ORDER BY n.updated_at DESC
        ''', (tag_name,))
        notes = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            note.tags = self.get_note_tags(note.id)
            notes.append(note)
        return notes
    
    def create_note_link(self, from_note_id: int, to_note_title: str, to_note_id: Optional[int] = None):
        cursor = self.conn.cursor()
        now = datetime.now()
        cursor.execute(
            'INSERT INTO note_links (from_note_id, to_note_title, to_note_id, created_at) VALUES (?, ?, ?, ?)',
            (from_note_id, to_note_title, to_note_id, now)
        )
        self.db.commit()
    
    def update_note_links(self, note_id: int, linked_titles: List[str]):
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM note_links WHERE from_note_id = ?', (note_id,))
        for title in linked_titles:
            target_note = self.get_note_by_title(title)
            to_note_id = target_note.id if target_note else None
            self.create_note_link(note_id, title, to_note_id)
    
    def get_outgoing_links(self, note_id: int) -> List[NoteLink]:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM note_links WHERE from_note_id = ?', (note_id,))
        return [NoteLink.from_row(row) for row in cursor.fetchall()]
    
    def get_incoming_links(self, note_title: str) -> List[NoteLink]:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM note_links WHERE to_note_title = ?', (note_title,))
        return [NoteLink.from_row(row) for row in cursor.fetchall()]
    
    def update_resolved_links(self, note_title: str, note_id: int):
        cursor = self.conn.cursor()
        cursor.execute('UPDATE note_links SET to_note_id = ? WHERE to_note_title = ?', (note_id, note_title))
        self.db.commit()
    
    def add_to_recent(self, note_id: int):
        cursor = self.conn.cursor()
        now = datetime.now()
        cursor.execute('DELETE FROM recent_notes WHERE note_id = ?', (note_id,))
        cursor.execute('INSERT INTO recent_notes (note_id, accessed_at) VALUES (?, ?)', (note_id, now))
        cursor.execute('''
            DELETE FROM recent_notes 
            WHERE id NOT IN (SELECT id FROM recent_notes ORDER BY accessed_at DESC LIMIT 50)
        ''')
        self.db.commit()
    
    def get_recent_notes(self, limit: int = 20) -> List[Note]:
        cursor = self.conn.cursor()
        cursor.execute(f'''
            SELECT n.* FROM notes n
            JOIN recent_notes rn ON n.id = rn.note_id
            WHERE n.is_deleted = 0
            ORDER BY rn.accessed_at DESC
            LIMIT {limit}
        ''')
        notes = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            note.tags = self.get_note_tags(note.id)
            notes.append(note)
        return notes
