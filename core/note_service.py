import re
from typing import List, Optional
from datetime import datetime
from database import DatabaseOperations, Note, Tag, NoteLink


class NoteService:
    def __init__(self, db_ops: DatabaseOperations = None):
        if db_ops is None:
            db_ops = DatabaseOperations()
        self.db_ops = db_ops
    
    def create_note(self, title: str, content: str = '') -> Note:
        if not title or title.strip() == '':
            raise ValueError('笔记标题不能为空')
        existing = self.db_ops.get_note_by_title(title.strip())
        if existing:
            raise ValueError(f'已存在标题为 "{title}" 的笔记')
        note = self.db_ops.create_note(title.strip(), content)
        self._update_links_for_note(note)
        return note
    
    def get_note(self, note_id: int) -> Optional[Note]:
        note = self.db_ops.get_note_by_id(note_id)
        if note:
            self.db_ops.add_to_recent(note_id)
        return note
    
    def update_note(self, note: Note, content: str = None, title: str = None, is_favorite: bool = None) -> Note:
        if content is not None:
            note.content = content
        if title is not None and title != note.title:
            if not title or title.strip() == '':
                raise ValueError('笔记标题不能为空')
            existing = self.db_ops.get_note_by_title(title.strip())
            if existing and existing.id != note.id:
                raise ValueError(f'已存在标题为 "{title}" 的笔记')
            old_title = note.title
            note.title = title.strip()
            self.db_ops.update_resolved_links(note.title, note.id)
        if is_favorite is not None:
            note.is_favorite = is_favorite
        note.updated_at = datetime.now()
        updated_note = self.db_ops.update_note(note)
        self._update_links_for_note(updated_note)
        return updated_note
    
    def delete_note(self, note_id: int) -> bool:
        return self.db_ops.delete_note(note_id)
    
    def restore_note(self, note_id: int) -> bool:
        return self.db_ops.restore_note(note_id)
    
    def permanent_delete_note(self, note_id: int) -> bool:
        return self.db_ops.permanent_delete_note(note_id)
    
    def get_deleted_notes(self):
        return self.db_ops.get_deleted_notes()
    
    def get_all_notes(self, sort_by: str = 'updated_at', ascending: bool = False) -> List[Note]:
        return self.db_ops.get_all_notes(sort_by, ascending)
    
    def get_favorite_notes(self) -> List[Note]:
        return self.db_ops.get_favorite_notes()
    
    def get_recent_notes(self, limit: int = 20) -> List[Note]:
        return self.db_ops.get_recent_notes(limit)
    
    def search_notes(self, query: str) -> List[Note]:
        if not query or query.strip() == '':
            return self.get_all_notes()
        return self.db_ops.search_notes(query.strip())
    
    def get_notes_by_tag(self, tag_name: str) -> List[Note]:
        return self.db_ops.get_notes_by_tag(tag_name)
    
    def add_tag(self, note_id: int, tag_name: str):
        if not tag_name or tag_name.strip() == '':
            return
        self.db_ops.add_tag_to_note(note_id, tag_name.strip())
    
    def remove_tag(self, note_id: int, tag_name: str):
        self.db_ops.remove_tag_from_note(note_id, tag_name)
    
    def get_all_tags(self) -> List[Tag]:
        return self.db_ops.get_all_tags()
    
    def _update_links_for_note(self, note: Note):
        linked_titles = self._extract_linked_titles(note.content)
        self.db_ops.update_note_links(note.id, linked_titles)
        self.db_ops.update_resolved_links(note.title, note.id)
    
    def _extract_linked_titles(self, content: str) -> List[str]:
        pattern = r'\[\[([^\]]+)\]\]'
        matches = re.findall(pattern, content)
        unique_titles = list(dict.fromkeys([title.strip() for title in matches if title.strip()]))
        return unique_titles
    
    def get_outgoing_links(self, note_id: int) -> List[dict]:
        links = self.db_ops.get_outgoing_links(note_id)
        result = []
        for link in links:
            target_note = None
            if link.to_note_id:
                target_note = self.db_ops.get_note_by_id(link.to_note_id)
            if not target_note:
                target_note = self.db_ops.get_note_by_title(link.to_note_title)
            result.append({
                'link': link,
                'target_note': target_note,
                'exists': target_note is not None
            })
        return result
    
    def get_incoming_links(self, note_title: str) -> List[dict]:
        links = self.db_ops.get_incoming_links(note_title)
        result = []
        for link in links:
            source_note = self.db_ops.get_note_by_id(link.from_note_id)
            result.append({
                'link': link,
                'source_note': source_note
            })
        return result
    
    def get_note_info(self, note_id: int) -> dict:
        note = self.get_note(note_id)
        if not note:
            return None
        outgoing = self.get_outgoing_links(note_id)
        incoming = self.get_incoming_links(note.title)
        return {
            'note': note,
            'outgoing_links': outgoing,
            'incoming_links': incoming,
            'tag_count': len(note.tags),
            'word_count': len(note.content) if note.content else 0
        }
