import re
from typing import List, Optional, Tuple
from database import DatabaseOperations, Note


class LinkService:
    def __init__(self, db_ops: DatabaseOperations = None):
        if db_ops is None:
            db_ops = DatabaseOperations()
        self.db_ops = db_ops
    
    LINK_PATTERN = r'\[\[([^\]]+)\]\]'
    
    def extract_links(self, content: str) -> List[str]:
        matches = re.findall(self.LINK_PATTERN, content)
        unique_links = list(dict.fromkeys([link.strip() for link in matches if link.strip()]))
        return unique_links
    
    def replace_links_for_preview(self, content: str, style: str = 'html') -> str:
        def replace_match(match):
            link_text = match.group(1).strip()
            note = self.db_ops.get_note_by_title(link_text)
            exists = note is not None
            
            if style == 'html':
                if exists:
                    return f'<a href="note://{note.id}" class="internal-link exists" data-note-id="{note.id}">{link_text}</a>'
                else:
                    return f'<a href="note://create/{link_text}" class="internal-link not-exists" data-note-title="{link_text}">{link_text}</a>'
            elif style == 'markdown':
                if exists:
                    return f'**[[{link_text}]]**'
                else:
                    return f'~~[[{link_text}]]~~'
            else:
                return match.group(0)
        
        return re.sub(self.LINK_PATTERN, replace_match, content)
    
    def get_backlinks(self, note_title: str) -> List[Tuple[Note, str]]:
        cursor = self.db_ops.conn.cursor()
        cursor.execute('''
            SELECT DISTINCT n.* FROM notes n
            JOIN note_links nl ON n.id = nl.from_note_id
            WHERE nl.to_note_title = ?
            ORDER BY n.updated_at DESC
        ''', (note_title,))
        
        result = []
        for row in cursor.fetchall():
            note = Note.from_row(row)
            result.append((note, 'backlink'))
        return result
    
    def get_related_notes(self, note_id: int, limit: int = 10) -> List[Tuple[Note, str]]:
        note = self.db_ops.get_note_by_id(note_id)
        if not note:
            return []
        
        related = {}
        
        outgoing_links = self.db_ops.get_outgoing_links(note_id)
        for link in outgoing_links:
            target_note = None
            if link.to_note_id:
                target_note = self.db_ops.get_note_by_id(link.to_note_id)
            if not target_note:
                target_note = self.db_ops.get_note_by_title(link.to_note_title)
            if target_note and target_note.id != note_id:
                related[target_note.id] = (target_note, 'outgoing')
        
        incoming = self.get_backlinks(note.title)
        for source_note, _ in incoming:
            if source_note.id != note_id:
                if source_note.id in related:
                    related[source_note.id] = (source_note, 'mutual')
                else:
                    related[source_note.id] = (source_note, 'incoming')
        
        for tag in note.tags:
            tag_notes = self.db_ops.get_notes_by_tag(tag.name)
            for tag_note in tag_notes:
                if tag_note.id != note_id and tag_note.id not in related:
                    related[tag_note.id] = (tag_note, f'tag:{tag.name}')
        
        result = list(related.values())[:limit]
        result.sort(key=lambda x: x[0].updated_at, reverse=True)
        return result
    
    def resolve_link(self, link_text: str) -> Optional[Note]:
        return self.db_ops.get_note_by_title(link_text.strip())
    
    def create_note_from_link(self, link_text: str, initial_content: str = '') -> Note:
        title = link_text.strip()
        return self.db_ops.create_note(title, initial_content)
    
    def get_all_unresolved_links(self) -> List[Tuple[str, Note]]:
        cursor = self.db_ops.conn.cursor()
        cursor.execute('''
            SELECT DISTINCT nl.to_note_title, n.* FROM note_links nl
            JOIN notes n ON nl.from_note_id = n.id
            WHERE nl.to_note_id IS NULL
            ORDER BY nl.created_at DESC
        ''')
        
        result = []
        for row in cursor.fetchall():
            note = Note(
                id=row['id'],
                title=row['title'],
                content=row['content'],
                created_at=row['created_at'] if isinstance(row['created_at'], type(row['created_at'])) else row['created_at'],
                updated_at=row['updated_at'] if isinstance(row['updated_at'], type(row['updated_at'])) else row['updated_at'],
                is_favorite=bool(row['is_favorite'])
            )
            result.append((row['to_note_title'], note))
        return result
