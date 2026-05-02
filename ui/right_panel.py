from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QGroupBox, QFrame, QPushButton, QScrollArea,
    QLineEdit, QMenu, QAction, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QCursor
from typing import Optional, List
from database import Note
from core import NoteService, LinkService


class NoteInfoWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('''
            QFrame {
                background-color: #252525;
                border-radius: 8px;
                border: 1px solid #333;
            }
        ''')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        title_label = QLabel('📋 笔记信息')
        title_label.setStyleSheet('font-size: 13px; font-weight: 600; color: #888;')
        layout.addWidget(title_label)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(6)
        
        self.created_label = QLabel('创建时间: -')
        self.created_label.setStyleSheet('font-size: 12px; color: #aaa;')
        info_layout.addWidget(self.created_label)
        
        self.updated_label = QLabel('修改时间: -')
        self.updated_label.setStyleSheet('font-size: 12px; color: #aaa;')
        info_layout.addWidget(self.updated_label)
        
        self.word_count_label = QLabel('字数: 0')
        self.word_count_label.setStyleSheet('font-size: 12px; color: #aaa;')
        info_layout.addWidget(self.word_count_label)
        
        layout.addLayout(info_layout)
    
    def set_note(self, note: Note):
        if note:
            self.created_label.setText(f'创建时间: {note.created_at.strftime("%Y-%m-%d %H:%M")}')
            self.updated_label.setText(f'修改时间: {note.updated_at.strftime("%Y-%m-%d %H:%M")}')
            self.word_count_label.setText(f'字数: {len(note.content) if note.content else 0}')
        else:
            self.created_label.setText('创建时间: -')
            self.updated_label.setText('修改时间: -')
            self.word_count_label.setText('字数: 0')


class TagsWidget(QFrame):
    tag_clicked = pyqtSignal(str)
    tags_updated = pyqtSignal()
    
    def __init__(self, note_service: NoteService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self._current_note_id: Optional[int] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('''
            QFrame {
                background-color: #252525;
                border-radius: 8px;
                border: 1px solid #333;
            }
        ''')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        header_layout = QHBoxLayout()
        title_label = QLabel('🏷️ 标签')
        title_label.setStyleSheet('font-size: 13px; font-weight: 600; color: #888;')
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        self.add_tag_input = QLineEdit()
        self.add_tag_input.setPlaceholderText('添加标签...')
        self.add_tag_input.setMaximumWidth(120)
        self.add_tag_input.setStyleSheet('font-size: 11px; padding: 4px 8px;')
        self.add_tag_input.returnPressed.connect(self._add_current_tag)
        header_layout.addWidget(self.add_tag_input)
        
        layout.addLayout(header_layout)
        
        self.tags_container = QWidget()
        self.tags_layout = QVBoxLayout(self.tags_container)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setSpacing(4)
        
        layout.addWidget(self.tags_container)
    
    def _add_current_tag(self):
        tag_name = self.add_tag_input.text().strip()
        if tag_name and self._current_note_id:
            self.note_service.add_tag(self._current_note_id, tag_name)
            self.add_tag_input.clear()
            self.tags_updated.emit()
    
    def set_note(self, note: Note):
        self._current_note_id = note.id if note else None
        self._refresh_tags(note)
    
    def _refresh_tags(self, note: Note):
        for i in reversed(range(self.tags_layout.count())):
            item = self.tags_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        if not note or not note.tags:
            no_tags_label = QLabel('暂无标签')
            no_tags_label.setStyleSheet('font-size: 12px; color: #666;')
            self.tags_layout.addWidget(no_tags_label)
            return
        
        for tag in note.tags:
            tag_widget = self._create_tag_widget(tag.name)
            self.tags_layout.addWidget(tag_widget)
    
    def _create_tag_widget(self, tag_name: str) -> QWidget:
        widget = QFrame()
        widget.setStyleSheet('''
            QFrame {
                background-color: #1a237e;
                border-radius: 4px;
            }
            QFrame:hover {
                background-color: #283593;
            }
        ''')
        
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)
        
        tag_label = QLabel(f'#{tag_name}')
        tag_label.setStyleSheet('font-size: 12px; color: #64b5f6;')
        tag_label.setCursor(Qt.PointingHandCursor)
        tag_label.mousePressEvent = lambda e: self._on_tag_clicked(tag_name)
        layout.addWidget(tag_label)
        
        layout.addStretch()
        
        remove_btn = QPushButton('×')
        remove_btn.setMaximumSize(20, 20)
        remove_btn.setStyleSheet('''
            QPushButton {
                background-color: transparent;
                color: #888;
                border: none;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                color: #e57373;
            }
        ''')
        remove_btn.clicked.connect(lambda: self._remove_tag(tag_name))
        layout.addWidget(remove_btn)
        
        return widget
    
    def _on_tag_clicked(self, tag_name: str):
        self.tag_clicked.emit(tag_name)
    
    def _remove_tag(self, tag_name: str):
        if self._current_note_id:
            self.note_service.remove_tag(self._current_note_id, tag_name)
            self.tags_updated.emit()


class LinksWidget(QFrame):
    link_clicked = pyqtSignal(int)
    
    def __init__(self, note_service: NoteService, link_service: LinkService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self.link_service = link_service
        self._current_note_id: Optional[int] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('''
            QFrame {
                background-color: #252525;
                border-radius: 8px;
                border: 1px solid #333;
            }
        ''')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        title_label = QLabel('🔗 链接关系')
        title_label.setStyleSheet('font-size: 13px; font-weight: 600; color: #888;')
        layout.addWidget(title_label)
        
        content_layout = QVBoxLayout()
        content_layout.setSpacing(12)
        
        outgoing_label = QLabel('→ 出站链接')
        outgoing_label.setStyleSheet('font-size: 12px; color: #aaa;')
        content_layout.addWidget(outgoing_label)
        
        self.outgoing_list = QListWidget()
        self.outgoing_list.setMaximumHeight(120)
        self.outgoing_list.setStyleSheet('''
            QListWidget {
                background-color: transparent;
                border: none;
            }
            QListWidget::item {
                padding: 4px 8px;
                border-radius: 4px;
            }
            QListWidget::item:hover {
                background-color: #2a2d2e;
            }
        ''')
        self.outgoing_list.itemClicked.connect(self._on_outgoing_item_clicked)
        content_layout.addWidget(self.outgoing_list)
        
        incoming_label = QLabel('← 入站链接')
        incoming_label.setStyleSheet('font-size: 12px; color: #aaa;')
        content_layout.addWidget(incoming_label)
        
        self.incoming_list = QListWidget()
        self.incoming_list.setMaximumHeight(120)
        self.incoming_list.setStyleSheet('''
            QListWidget {
                background-color: transparent;
                border: none;
            }
            QListWidget::item {
                padding: 4px 8px;
                border-radius: 4px;
            }
            QListWidget::item:hover {
                background-color: #2a2d2e;
            }
        ''')
        self.incoming_list.itemClicked.connect(self._on_incoming_item_clicked)
        content_layout.addWidget(self.incoming_list)
        
        layout.addLayout(content_layout)
    
    def _on_outgoing_item_clicked(self, item: QListWidgetItem):
        note_id = item.data(Qt.UserRole)
        if note_id:
            self.link_clicked.emit(note_id)
    
    def _on_incoming_item_clicked(self, item: QListWidgetItem):
        note_id = item.data(Qt.UserRole)
        if note_id:
            self.link_clicked.emit(note_id)
    
    def set_note(self, note: Note):
        self._current_note_id = note.id if note else None
        self._refresh_links(note)
    
    def _refresh_links(self, note: Note):
        self.outgoing_list.clear()
        self.incoming_list.clear()
        
        if not note:
            return
        
        note_info = self.note_service.get_note_info(note.id)
        if not note_info:
            return
        
        for link_info in note_info['outgoing_links']:
            item = QListWidgetItem(self.outgoing_list)
            if link_info['exists'] and link_info['target_note']:
                item.setText(f'✓ {link_info["target_note"].title}')
                item.setData(Qt.UserRole, link_info['target_note'].id)
                item.setForeground(Qt.green)
            else:
                item.setText(f'✗ {link_info["link"].to_note_title}')
                item.setData(Qt.UserRole, None)
                item.setForeground(Qt.red)
        
        for link_info in note_info['incoming_links']:
            if link_info['source_note']:
                item = QListWidgetItem(self.incoming_list)
                item.setText(link_info['source_note'].title)
                item.setData(Qt.UserRole, link_info['source_note'].id)


class RelatedNotesWidget(QFrame):
    note_clicked = pyqtSignal(int)
    
    def __init__(self, note_service: NoteService, link_service: LinkService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self.link_service = link_service
        self._current_note_id: Optional[int] = None
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet('''
            QFrame {
                background-color: #252525;
                border-radius: 8px;
                border: 1px solid #333;
            }
        ''')
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)
        
        title_label = QLabel('📑 相关笔记')
        title_label.setStyleSheet('font-size: 13px; font-weight: 600; color: #888;')
        layout.addWidget(title_label)
        
        self.related_list = QListWidget()
        self.related_list.setMaximumHeight(150)
        self.related_list.setStyleSheet('''
            QListWidget {
                background-color: transparent;
                border: none;
            }
            QListWidget::item {
                padding: 6px 8px;
                border-radius: 4px;
            }
            QListWidget::item:hover {
                background-color: #2a2d2e;
            }
        ''')
        self.related_list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.related_list)
    
    def _on_item_clicked(self, item: QListWidgetItem):
        note_id = item.data(Qt.UserRole)
        if note_id:
            self.note_clicked.emit(note_id)
    
    def set_note(self, note: Note):
        self._current_note_id = note.id if note else None
        self._refresh_related(note)
    
    def _refresh_related(self, note: Note):
        self.related_list.clear()
        
        if not note:
            return
        
        related = self.link_service.get_related_notes(note.id, limit=10)
        
        if not related:
            item = QListWidgetItem('暂无相关笔记')
            item.setForeground(Qt.gray)
            self.related_list.addItem(item)
            return
        
        for related_note, relation in related:
            item = QListWidgetItem(self.related_list)
            item.setText(related_note.title)
            item.setData(Qt.UserRole, related_note.id)
            
            if relation == 'mutual':
                item.setForeground(Qt.green)
            elif relation == 'outgoing':
                item.setForeground(Qt.cyan)
            elif relation == 'incoming':
                item.setForeground(Qt.yellow)
            elif relation.startswith('tag:'):
                item.setForeground(Qt.magenta)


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
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet('''
            QScrollArea {
                background-color: transparent;
                border: none;
            }
        ''')
        
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(12)
        
        self.info_widget = NoteInfoWidget()
        container_layout.addWidget(self.info_widget)
        
        self.tags_widget = TagsWidget(self.note_service)
        container_layout.addWidget(self.tags_widget)
        
        self.links_widget = LinksWidget(self.note_service, self.link_service)
        container_layout.addWidget(self.links_widget)
        
        self.related_widget = RelatedNotesWidget(self.note_service, self.link_service)
        container_layout.addWidget(self.related_widget)
        
        container_layout.addStretch()
        
        scroll.setWidget(container)
        layout.addWidget(scroll)
    
    def _connect_signals(self):
        self.tags_widget.tag_clicked.connect(self.tag_selected.emit)
        self.tags_widget.tags_updated.connect(self._on_tags_updated)
        self.links_widget.link_clicked.connect(self.link_clicked.emit)
        self.related_widget.note_clicked.connect(self.note_clicked.emit)
    
    def _on_tags_updated(self):
        if self._current_note:
            self._current_note.tags = self.note_service.db_ops.get_note_tags(self._current_note.id)
            self.tags_widget.set_note(self._current_note)
            self.tags_updated.emit()
    
    def load_note(self, note: Note):
        self._current_note = note
        self.info_widget.set_note(note)
        self.tags_widget.set_note(note)
        self.links_widget.set_note(note)
        self.related_widget.set_note(note)
    
    def clear_note(self):
        self._current_note = None
        self.info_widget.set_note(None)
        self.tags_widget.set_note(None)
        self.links_widget.set_note(None)
        self.related_widget.set_note(None)
    
    def refresh(self):
        if self._current_note:
            refreshed_note = self.note_service.get_note(self._current_note.id)
            if refreshed_note:
                self._current_note = refreshed_note
                self.load_note(refreshed_note)
