from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class Note:
    id: Optional[int] = None
    title: str = ''
    content: str = ''
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    is_favorite: bool = False
    is_deleted: bool = False
    deleted_at: Optional[datetime] = None
    tags: List['Tag'] = field(default_factory=list)
    
    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        
        deleted_at = None
        if 'deleted_at' in row.keys() and row['deleted_at']:
            deleted_at = row['deleted_at'] if isinstance(row['deleted_at'], datetime) else datetime.fromisoformat(row['deleted_at'])
        
        is_deleted = False
        if 'is_deleted' in row.keys():
            is_deleted = bool(row['is_deleted'])
        
        return cls(
            id=row['id'],
            title=row['title'],
            content=row['content'],
            created_at=row['created_at'] if isinstance(row['created_at'], datetime) else datetime.fromisoformat(row['created_at']),
            updated_at=row['updated_at'] if isinstance(row['updated_at'], datetime) else datetime.fromisoformat(row['updated_at']),
            is_favorite=bool(row['is_favorite']),
            is_deleted=is_deleted,
            deleted_at=deleted_at
        )


@dataclass
class Tag:
    id: Optional[int] = None
    name: str = ''
    created_at: datetime = field(default_factory=datetime.now)
    
    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            name=row['name'],
            created_at=row['created_at'] if isinstance(row['created_at'], datetime) else datetime.fromisoformat(row['created_at'])
        )


@dataclass
class NoteTag:
    note_id: int
    tag_id: int


@dataclass
class NoteLink:
    id: Optional[int] = None
    from_note_id: int = 0
    to_note_title: str = ''
    to_note_id: Optional[int] = None
    link_type: str = 'internal'
    created_at: datetime = field(default_factory=datetime.now)
    
    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            from_note_id=row['from_note_id'],
            to_note_title=row['to_note_title'],
            to_note_id=row['to_note_id'],
            link_type=row['link_type'],
            created_at=row['created_at'] if isinstance(row['created_at'], datetime) else datetime.fromisoformat(row['created_at'])
        )


@dataclass
class RecentNote:
    id: Optional[int] = None
    note_id: int = 0
    accessed_at: datetime = field(default_factory=datetime.now)
    
    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row['id'],
            note_id=row['note_id'],
            accessed_at=row['accessed_at'] if isinstance(row['accessed_at'], datetime) else datetime.fromisoformat(row['accessed_at'])
        )
