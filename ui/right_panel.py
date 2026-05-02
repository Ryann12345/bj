from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QScrollArea, QLineEdit, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QCursor
from typing import Optional, List
from database import Note
from core import NoteService, LinkService
from .styles import ThemeColors, ThemeSpacing, ThemeRadius, ThemeFont


class SectionHeader(QFrame):
    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self._title = title
        self._setup_ui()
    
    def _setup_ui(self):
        self.setMinimumHeight(32)
        self.setStyleSheet('background-color: transparent;')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(self._title)
        title_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            color: {ThemeColors.TEXT_MUTED};
            text-transform: uppercase;
            letter-spacing: 0.5px;
        ''')
        layout.addWidget(title_label)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet(f'background-color: {ThemeColors.BORDER_SUBTLE};')
        line.setMaximumHeight(1)
        layout.addWidget(line, 1)


class NoteInfoSection(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('background-color: transparent;')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.header = SectionHeader('📋 笔记信息')
        layout.addWidget(self.header)
        
        info_container = QFrame()
        info_container.setStyleSheet(f'''
            background-color: {ThemeColors.BG_SECONDARY};
            border-radius: {ThemeRadius.LG};
        ''')
        
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(16, 12, 16, 12)
        info_layout.setSpacing(10)
        
        self.created_row = self._create_info_row('创建时间')
        info_layout.addWidget(self.created_row)
        
        self.updated_row = self._create_info_row('修改时间')
        info_layout.addWidget(self.updated_row)
        
        self.word_row = self._create_info_row('字数')
        info_layout.addWidget(self.word_row)
        
        layout.addWidget(info_container)
    
    def _create_info_row(self, label: str) -> QFrame:
        row = QFrame()
        row.setStyleSheet('background-color: transparent;')
        
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        
        label_widget = QLabel(label)
        label_widget.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        layout.addWidget(label_widget)
        
        layout.addStretch()
        
        value_widget = QLabel('-')
        value_widget.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_SECONDARY};
            font-weight: {ThemeFont.WEIGHT_MEDIUM};
        ''')
        value_widget.setObjectName('infoValue')
        layout.addWidget(value_widget)
        
        return row
    
    def _update_row_value(self, row: QFrame, value: str):
        for i in range(row.layout().count()):
            item = row.layout().itemAt(i)
            if item.widget() and item.widget().objectName() == 'infoValue':
                item.widget().setText(value)
                break
    
    def set_note(self, note: Note):
        if note:
            self._update_row_value(self.created_row, note.created_at.strftime('%Y-%m-%d %H:%M'))
            self._update_row_value(self.updated_row, note.updated_at.strftime('%Y-%m-%d %H:%M'))
            self._update_row_value(self.word_row, str(len(note.content) if note.content else 0))
        else:
            self._update_row_value(self.created_row, '-')
            self._update_row_value(self.updated_row, '-')
            self._update_row_value(self.word_row, '0')


class TagChip(QFrame):
    tag_clicked = pyqtSignal(str)
    remove_requested = pyqtSignal(str)
    
    def __init__(self, tag_name: str, parent=None):
        super().__init__(parent)
        self._tag_name = tag_name
        self._setup_ui()
    
    def _setup_ui(self):
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f'''
            QFrame {{
                background-color: rgba(148, 226, 213, 0.1);
                border: 1px solid rgba(148, 226, 213, 0.2);
                border-radius: {ThemeRadius.FULL};
            }}
            QFrame:hover {{
                background-color: rgba(148, 226, 213, 0.15);
                border-color: rgba(148, 226, 213, 0.3);
            }}
        ''')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 8, 6)
        layout.setSpacing(6)
        
        name_label = QLabel(f'#{self._tag_name}')
        name_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.ACCENT_TEAL};
            font-weight: {ThemeFont.WEIGHT_MEDIUM};
        ''')
        layout.addWidget(name_label)
        
        remove_btn = QPushButton('×')
        remove_btn.setMaximumSize(18, 18)
        remove_btn.setCursor(Qt.PointingHandCursor)
        remove_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: transparent;
                color: {ThemeColors.TEXT_MUTED};
                border: none;
                font-size: 14px;
                font-weight: bold;
                padding: 0;
                margin: 0;
            }}
            QPushButton:hover {{
                color: {ThemeColors.ACCENT_ERROR};
            }}
        ''')
        remove_btn.clicked.connect(lambda: self.remove_requested.emit(self._tag_name))
        layout.addWidget(remove_btn)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.tag_clicked.emit(self._tag_name)
        super().mousePressEvent(event)


class TagsSection(QFrame):
    tag_clicked = pyqtSignal(str)
    tags_updated = pyqtSignal()
    
    def __init__(self, note_service: NoteService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self._current_note_id: Optional[int] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('background-color: transparent;')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.header = SectionHeader('🏷️ 标签')
        layout.addWidget(self.header)
        
        add_container = QFrame()
        add_container.setStyleSheet(f'''
            background-color: {ThemeColors.BG_SECONDARY};
            border-radius: {ThemeRadius.LG};
        ''')
        
        add_layout = QVBoxLayout(add_container)
        add_layout.setContentsMargins(12, 12, 12, 12)
        add_layout.setSpacing(12)
        
        self.tags_flow = QFrame()
        self.tags_flow.setStyleSheet('background-color: transparent;')
        self.tags_layout = QHBoxLayout(self.tags_flow)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setSpacing(6)
        self.tags_layout.setAlignment(Qt.AlignLeft)
        
        self.empty_tags_label = QLabel('暂无标签')
        self.empty_tags_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        
        add_layout.addWidget(self.tags_flow)
        
        input_row = QHBoxLayout()
        input_row.setSpacing(8)
        
        self.add_tag_input = QLineEdit()
        self.add_tag_input.setPlaceholderText('输入标签，按回车添加...')
        self.add_tag_input.setStyleSheet(f'''
            QLineEdit {{
                background-color: {ThemeColors.BG_TERTIARY};
                border: 1px solid {ThemeColors.BORDER_SUBTLE};
                border-radius: {ThemeRadius.MD};
                padding: 8px 12px;
                font-size: {ThemeFont.SIZE_SM};
            }}
            QLineEdit:focus {{
                border-color: {ThemeColors.ACCENT_TEAL};
                background-color: {ThemeColors.BG_SECONDARY};
            }}
        ''')
        self.add_tag_input.returnPressed.connect(self._add_current_tag)
        input_row.addWidget(self.add_tag_input, 1)
        
        add_btn = QPushButton('添加')
        add_btn.setMaximumWidth(60)
        add_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_TEAL};
                color: white;
                border: none;
                border-radius: {ThemeRadius.MD};
                padding: 8px 12px;
                font-size: {ThemeFont.SIZE_SM};
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_SECONDARY};
            }}
        ''')
        add_btn.clicked.connect(self._add_current_tag)
        input_row.addWidget(add_btn)
        
        add_layout.addLayout(input_row)
        
        layout.addWidget(add_container)
    
    def _add_current_tag(self):
        tag_name = self.add_tag_input.text().strip()
        if tag_name and self._current_note_id:
            self.note_service.add_tag(self._current_note_id, tag_name)
            self.add_tag_input.clear()
            self.tags_updated.emit()
    
    def _on_tag_clicked(self, tag_name: str):
        self.tag_clicked.emit(tag_name)
    
    def _on_remove_tag(self, tag_name: str):
        if self._current_note_id:
            self.note_service.remove_tag(self._current_note_id, tag_name)
            self.tags_updated.emit()
    
    def set_note(self, note: Note):
        self._current_note_id = note.id if note else None
        self._refresh_tags(note)
    
    def _refresh_tags(self, note: Note):
        for i in reversed(range(self.tags_layout.count())):
            item = self.tags_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        if self.empty_tags_label.parent():
            self.tags_layout.removeWidget(self.empty_tags_label)
        
        if not note:
            self.tags_layout.addWidget(self.empty_tags_label)
            self.add_tag_input.setEnabled(False)
            return
        
        self.add_tag_input.setEnabled(True)
        
        if not note.tags:
            self.tags_layout.addWidget(self.empty_tags_label)
            return
        
        for tag in note.tags:
            chip = TagChip(tag.name)
            chip.tag_clicked.connect(self._on_tag_clicked)
            chip.remove_requested.connect(self._on_remove_tag)
            self.tags_layout.addWidget(chip)
        
        self.tags_layout.addStretch()


class LinkItem(QFrame):
    clicked = pyqtSignal(int)
    
    def __init__(self, title: str, note_id: Optional[int], is_outgoing: bool = True, exists: bool = True, parent=None):
        super().__init__(parent)
        self._title = title
        self._note_id = note_id
        self._is_outgoing = is_outgoing
        self._exists = exists
        self._setup_ui()
    
    def _setup_ui(self):
        self.setCursor(Qt.PointingHandCursor if self._exists and self._note_id else Qt.ArrowCursor)
        self.setStyleSheet(f'''
            QFrame {{
                background-color: transparent;
                border-radius: {ThemeRadius.MD};
            }}
            QFrame:hover {{
                background-color: {ThemeColors.BG_HOVER};
            }}
        ''')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(8)
        
        arrow = QLabel('→' if self._is_outgoing else '←')
        arrow.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        arrow.setMaximumWidth(16)
        layout.addWidget(arrow)
        
        title_label = QLabel(self._title)
        if self._exists and self._note_id:
            title_label.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.ACCENT_PRIMARY};
                font-weight: {ThemeFont.WEIGHT_MEDIUM};
            ''')
        else:
            title_label.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.ACCENT_ERROR};
                font-style: italic;
            ''')
        layout.addWidget(title_label, 1)
        
        if not self._exists:
            status_label = QLabel('(未创建)')
            status_label.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_XS};
                color: {ThemeColors.TEXT_MUTED};
            ''')
            layout.addWidget(status_label)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._exists and self._note_id:
            self.clicked.emit(self._note_id)
        super().mousePressEvent(event)


class LinksSection(QFrame):
    link_clicked = pyqtSignal(int)
    
    def __init__(self, note_service: NoteService, link_service: LinkService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self.link_service = link_service
        self._current_note_id: Optional[int] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('background-color: transparent;')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.header = SectionHeader('🔗 链接关系')
        layout.addWidget(self.header)
        
        links_container = QFrame()
        links_container.setStyleSheet(f'''
            background-color: {ThemeColors.BG_SECONDARY};
            border-radius: {ThemeRadius.LG};
        ''')
        
        links_layout = QVBoxLayout(links_container)
        links_layout.setContentsMargins(0, 8, 0, 8)
        links_layout.setSpacing(4)
        
        outgoing_label = QLabel('出站链接')
        outgoing_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
            padding: 4px 12px;
        ''')
        links_layout.addWidget(outgoing_label)
        
        self.outgoing_container = QFrame()
        self.outgoing_container.setStyleSheet('background-color: transparent;')
        self.outgoing_layout = QVBoxLayout(self.outgoing_container)
        self.outgoing_layout.setContentsMargins(0, 0, 0, 0)
        self.outgoing_layout.setSpacing(2)
        
        self.outgoing_empty = QLabel('无出站链接')
        self.outgoing_empty.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
            padding: 4px 16px;
        ''')
        self.outgoing_layout.addWidget(self.outgoing_empty)
        
        links_layout.addWidget(self.outgoing_container)
        
        spacer = QFrame()
        spacer.setMinimumHeight(8)
        spacer.setMaximumHeight(8)
        spacer.setStyleSheet(f'''
            background-color: transparent;
            border-top: 1px solid {ThemeColors.BORDER_SUBTLE};
            margin: 0 16px;
        ''')
        links_layout.addWidget(spacer)
        
        incoming_label = QLabel('入站链接')
        incoming_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
            padding: 4px 12px;
        ''')
        links_layout.addWidget(incoming_label)
        
        self.incoming_container = QFrame()
        self.incoming_container.setStyleSheet('background-color: transparent;')
        self.incoming_layout = QVBoxLayout(self.incoming_container)
        self.incoming_layout.setContentsMargins(0, 0, 0, 0)
        self.incoming_layout.setSpacing(2)
        
        self.incoming_empty = QLabel('无入站链接')
        self.incoming_empty.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
            padding: 4px 16px;
        ''')
        self.incoming_layout.addWidget(self.incoming_empty)
        
        links_layout.addWidget(self.incoming_container)
        
        layout.addWidget(links_container)
    
    def _on_link_clicked(self, note_id: int):
        self.link_clicked.emit(note_id)
    
    def set_note(self, note: Note):
        self._current_note_id = note.id if note else None
        self._refresh_links(note)
    
    def _refresh_links(self, note: Note):
        for i in reversed(range(self.outgoing_layout.count())):
            item = self.outgoing_layout.itemAt(i)
            if item.widget() and item.widget() != self.outgoing_empty:
                item.widget().deleteLater()
        
        for i in reversed(range(self.incoming_layout.count())):
            item = self.incoming_layout.itemAt(i)
            if item.widget() and item.widget() != self.incoming_empty:
                item.widget().deleteLater()
        
        if not note:
            self.outgoing_empty.show()
            self.incoming_empty.show()
            return
        
        note_info = self.note_service.get_note_info(note.id)
        if not note_info:
            self.outgoing_empty.show()
            self.incoming_empty.show()
            return
        
        outgoing_links = note_info.get('outgoing_links', [])
        if outgoing_links:
            self.outgoing_empty.hide()
            for link_info in outgoing_links:
                exists = link_info.get('exists', False)
                target_note = link_info.get('target_note')
                title = link_info['link'].to_note_title if link_info.get('link') else '未知'
                note_id = target_note.id if target_note else None
                
                item = LinkItem(title, note_id, is_outgoing=True, exists=exists)
                if exists and note_id:
                    item.clicked.connect(self._on_link_clicked)
                self.outgoing_layout.insertWidget(self.outgoing_layout.count() - 1, item)
        else:
            self.outgoing_empty.show()
        
        incoming_links = note_info.get('incoming_links', [])
        if incoming_links:
            self.incoming_empty.hide()
            for link_info in incoming_links:
                source_note = link_info.get('source_note')
                if source_note:
                    item = LinkItem(source_note.title, source_note.id, is_outgoing=False, exists=True)
                    item.clicked.connect(self._on_link_clicked)
                    self.incoming_layout.insertWidget(self.incoming_layout.count() - 1, item)
        else:
            self.incoming_empty.show()


class RelatedNoteItem(QFrame):
    clicked = pyqtSignal(int)
    
    def __init__(self, title: str, note_id: int, relation_type: str, parent=None):
        super().__init__(parent)
        self._title = title
        self._note_id = note_id
        self._relation_type = relation_type
        self._setup_ui()
    
    def _setup_ui(self):
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f'''
            QFrame {{
                background-color: transparent;
                border-radius: {ThemeRadius.MD};
            }}
            QFrame:hover {{
                background-color: {ThemeColors.BG_HOVER};
            }}
        ''')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(8)
        
        title_label = QLabel(self._title)
        title_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_SECONDARY};
            font-weight: {ThemeFont.WEIGHT_MEDIUM};
        ''')
        layout.addWidget(title_label, 1)
        
        relation_labels = {
            'mutual': ('相互', ThemeColors.ACCENT_SECONDARY),
            'outgoing': ('出站', ThemeColors.ACCENT_PRIMARY),
            'incoming': ('入站', ThemeColors.ACCENT_ORANGE),
        }
        
        if self._relation_type.startswith('tag:'):
            label_text = f'标签: {self._relation_type[4:]}'
            label_color = ThemeColors.ACCENT_PURPLE
        else:
            label_text, label_color = relation_labels.get(self._relation_type, ('相关', ThemeColors.TEXT_MUTED))
        
        type_label = QLabel(label_text)
        type_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {label_color};
            background-color: rgba(203, 166, 247, 0.1);
            padding: 2px 6px;
            border-radius: {ThemeRadius.SM};
        ''')
        layout.addWidget(type_label)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._note_id)
        super().mousePressEvent(event)


class RelatedSection(QFrame):
    note_clicked = pyqtSignal(int)
    
    def __init__(self, note_service: NoteService, link_service: LinkService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self.link_service = link_service
        self._current_note_id: Optional[int] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('background-color: transparent;')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        self.header = SectionHeader('📑 相关笔记')
        layout.addWidget(self.header)
        
        related_container = QFrame()
        related_container.setStyleSheet(f'''
            background-color: {ThemeColors.BG_SECONDARY};
            border-radius: {ThemeRadius.LG};
        ''')
        
        related_layout = QVBoxLayout(related_container)
        related_layout.setContentsMargins(0, 8, 0, 8)
        related_layout.setSpacing(2)
        
        self.related_container = QFrame()
        self.related_container.setStyleSheet('background-color: transparent;')
        self.related_layout = QVBoxLayout(self.related_container)
        self.related_layout.setContentsMargins(0, 0, 0, 0)
        self.related_layout.setSpacing(2)
        
        self.related_empty = QLabel('暂无相关笔记')
        self.related_empty.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
            padding: 4px 16px;
        ''')
        self.related_layout.addWidget(self.related_empty)
        
        related_layout.addWidget(self.related_container)
        
        layout.addWidget(related_container)
    
    def _on_note_clicked(self, note_id: int):
        self.note_clicked.emit(note_id)
    
    def set_note(self, note: Note):
        self._current_note_id = note.id if note else None
        self._refresh_related(note)
    
    def _refresh_related(self, note: Note):
        for i in reversed(range(self.related_layout.count())):
            item = self.related_layout.itemAt(i)
            if item.widget() and item.widget() != self.related_empty:
                item.widget().deleteLater()
        
        if not note:
            self.related_empty.show()
            return
        
        related = self.link_service.get_related_notes(note.id, limit=10)
        
        if not related:
            self.related_empty.show()
            return
        
        self.related_empty.hide()
        
        for related_note, relation in related:
            item = RelatedNoteItem(related_note.title, related_note.id, relation)
            item.clicked.connect(self._on_note_clicked)
            self.related_layout.insertWidget(self.related_layout.count() - 1, item)


class RightPanel(QWidget):
    tag_selected = pyqtSignal(str)
    link_clicked = pyqtSignal(int)
    note_clicked = pyqtSignal(int)
    tags_updated = pyqtSignal()
    
    def __init__(self, note_service: NoteService, link_service: LinkService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self.link_service = link_service
        self._current_note: Optional[Note] = None
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self):
        self.setStyleSheet(f'''
            QWidget {{
                background-color: {ThemeColors.BG_PRIMARY};
            }}
        ''')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(20)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(f'''
            QScrollArea {{
                background-color: transparent;
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 8px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {ThemeColors.BORDER_MEDIUM};
                border-radius: 4px;
                min-height: 40px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {ThemeColors.BORDER_STRONG};
            }}
        ''')
        
        container = QWidget()
        container.setStyleSheet(f'background-color: {ThemeColors.BG_PRIMARY};')
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(20)
        
        self.info_section = NoteInfoSection()
        container_layout.addWidget(self.info_section)
        
        self.tags_section = TagsSection(self.note_service)
        container_layout.addWidget(self.tags_section)
        
        self.links_section = LinksSection(self.note_service, self.link_service)
        container_layout.addWidget(self.links_section)
        
        self.related_section = RelatedSection(self.note_service, self.link_service)
        container_layout.addWidget(self.related_section)
        
        container_layout.addStretch()
        
        scroll.setWidget(container)
        layout.addWidget(scroll)
    
    def _connect_signals(self):
        self.tags_section.tag_clicked.connect(self.tag_selected.emit)
        self.tags_section.tags_updated.connect(self._on_tags_updated)
        self.links_section.link_clicked.connect(self.link_clicked.emit)
        self.related_section.note_clicked.connect(self.note_clicked.emit)
    
    def _on_tags_updated(self):
        if self._current_note:
            self._current_note.tags = self.note_service.db_ops.get_note_tags(self._current_note.id)
            self.tags_section.set_note(self._current_note)
            self.tags_updated.emit()
    
    def load_note(self, note: Note):
        self._current_note = note
        self.info_section.set_note(note)
        self.tags_section.set_note(note)
        self.links_section.set_note(note)
        self.related_section.set_note(note)
    
    def clear_note(self):
        self._current_note = None
        self.info_section.set_note(None)
        self.tags_section.set_note(None)
        self.links_section.set_note(None)
        self.related_section.set_note(None)
    
    def refresh(self):
        if self._current_note:
            refreshed_note = self.note_service.get_note(self._current_note.id)
            if refreshed_note:
                self._current_note = refreshed_note
                self.load_note(refreshed_note)
