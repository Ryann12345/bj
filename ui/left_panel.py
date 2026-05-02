from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTabWidget,
    QListWidget, QListWidgetItem, QPushButton, QLabel, QSplitter,
    QFrame, QMenu, QAction, QMessageBox, QInputDialog
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QCursor
from typing import List, Optional, Callable
from database import Note, Tag
from core import NoteService


class NoteListItem(QWidget):
    def __init__(self, note: Note, parent=None):
        super().__init__(parent)
        self.note = note
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)
        
        title_layout = QHBoxLayout()
        title_layout.setSpacing(8)
        
        self.favorite_icon = QLabel('★' if self.note.is_favorite else '☆')
        self.favorite_icon.setStyleSheet('color: #ffc107; font-size: 12px;')
        title_layout.addWidget(self.favorite_icon)
        
        self.title_label = QLabel(self.note.title)
        self.title_label.setObjectName('titleLabel')
        self.title_label.setStyleSheet('font-size: 13px; font-weight: 500;')
        title_layout.addWidget(self.title_label, 1)
        
        layout.addLayout(title_layout)
        
        meta_layout = QHBoxLayout()
        meta_layout.setSpacing(12)
        
        preview_text = self.note.content[:60].replace('\n', ' ') + '...' if self.note.content else ''
        self.preview_label = QLabel(preview_text)
        self.preview_label.setStyleSheet('font-size: 11px; color: #888;')
        meta_layout.addWidget(self.preview_label, 1)
        
        self.date_label = QLabel(self.note.updated_at.strftime('%m-%d %H:%M'))
        self.date_label.setStyleSheet('font-size: 11px; color: #666;')
        meta_layout.addWidget(self.date_label)
        
        layout.addLayout(meta_layout)
        
        if self.note.tags:
            tag_layout = QHBoxLayout()
            tag_layout.setSpacing(4)
            for tag in self.note.tags[:3]:
                tag_label = QLabel(f'#{tag.name}')
                tag_label.setStyleSheet('font-size: 10px; color: #64b5f6; padding: 2px 4px; background-color: #1a237e; border-radius: 3px;')
                tag_layout.addWidget(tag_label)
            if len(self.note.tags) > 3:
                more_label = QLabel(f'+{len(self.note.tags) - 3}')
                more_label.setStyleSheet('font-size: 10px; color: #888;')
                tag_layout.addWidget(more_label)
            tag_layout.addStretch()
            layout.addLayout(tag_layout)


class LeftPanel(QWidget):
    note_selected = pyqtSignal(int)
    note_created = pyqtSignal(int)
    note_deleted = pyqtSignal(int)
    tag_selected = pyqtSignal(str)
    search_performed = pyqtSignal(str)
    
    def __init__(self, note_service: NoteService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self._current_filter = 'all'
        self._current_tag_filter = None
        self._search_query = ''
        self._setup_ui()
        self._connect_signals()
        self.refresh_all()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        search_frame = QFrame()
        search_frame.setStyleSheet('background-color: #252525; border-bottom: 1px solid #333;')
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(12, 8, 12, 8)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索笔记...')
        self.search_input.setClearButtonEnabled(True)
        search_layout.addWidget(self.search_input)
        
        layout.addWidget(search_frame)
        
        toolbar_frame = QFrame()
        toolbar_frame.setStyleSheet('background-color: #252525; border-bottom: 1px solid #333;')
        toolbar_layout = QHBoxLayout(toolbar_frame)
        toolbar_layout.setContentsMargins(8, 4, 8, 4)
        
        self.new_note_btn = QPushButton('新建笔记')
        self.new_note_btn.setMinimumWidth(90)
        toolbar_layout.addWidget(self.new_note_btn)
        
        toolbar_layout.addStretch()
        
        self.sort_combo = QPushButton('排序: 最近更新')
        self.sort_combo.setMinimumWidth(100)
        self.sort_combo.setStyleSheet('font-size: 11px;')
        toolbar_layout.addWidget(self.sort_combo)
        
        layout.addWidget(toolbar_frame)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        
        self.all_notes_list = QListWidget()
        self.all_notes_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tab_widget.addTab(self.all_notes_list, '📝 全部笔记')
        
        self.recent_list = QListWidget()
        self.recent_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tab_widget.addTab(self.recent_list, '🕐 最近编辑')
        
        self.favorites_list = QListWidget()
        self.favorites_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tab_widget.addTab(self.favorites_list, '⭐ 收藏')
        
        self.tags_list = QListWidget()
        self.tags_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tab_widget.addTab(self.tags_list, '🏷️ 标签')
        
        layout.addWidget(self.tab_widget)
        
        self.tab_widget.currentChanged.connect(self._on_tab_changed)
    
    def _connect_signals(self):
        self.search_input.textChanged.connect(self._on_search)
        self.new_note_btn.clicked.connect(self._create_new_note)
        self.sort_combo.clicked.connect(self._show_sort_menu)
        
        self.all_notes_list.itemClicked.connect(self._on_note_item_clicked)
        self.recent_list.itemClicked.connect(self._on_note_item_clicked)
        self.favorites_list.itemClicked.connect(self._on_note_item_clicked)
        self.tags_list.itemClicked.connect(self._on_tag_item_clicked)
        
        self.all_notes_list.customContextMenuRequested.connect(self._show_note_context_menu)
        self.recent_list.customContextMenuRequested.connect(self._show_note_context_menu)
        self.favorites_list.customContextMenuRequested.connect(self._show_note_context_menu)
        self.tags_list.customContextMenuRequested.connect(self._show_tag_context_menu)
    
    def _on_search(self, query: str):
        self._search_query = query
        self.search_performed.emit(query)
        self.refresh_all()
    
    def _on_tab_changed(self, index: int):
        tab_text = self.tab_widget.tabText(index)
        if '全部' in tab_text:
            self._current_filter = 'all'
            self._current_tag_filter = None
        elif '最近' in tab_text:
            self._current_filter = 'recent'
            self._current_tag_filter = None
        elif '收藏' in tab_text:
            self._current_filter = 'favorites'
            self._current_tag_filter = None
        elif '标签' in tab_text:
            self._current_filter = 'tags'
        self.refresh_all()
    
    def _on_note_item_clicked(self, item: QListWidgetItem):
        note_id = item.data(Qt.UserRole)
        if note_id:
            self.note_selected.emit(note_id)
    
    def _on_tag_item_clicked(self, item: QListWidgetItem):
        tag_name = item.data(Qt.UserRole)
        if tag_name:
            self._current_tag_filter = tag_name
            self.tag_selected.emit(tag_name)
    
    def _create_new_note(self):
        title, ok = QInputDialog.getText(self, '新建笔记', '请输入笔记标题:')
        if ok and title.strip():
            try:
                note = self.note_service.create_note(title.strip())
                self.refresh_all()
                self.note_created.emit(note.id)
                self.note_selected.emit(note.id)
            except ValueError as e:
                QMessageBox.warning(self, '创建失败', str(e))
    
    def _show_sort_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet('''
            QMenu {
                background-color: #252525;
                border: 1px solid #333;
                border-radius: 6px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #3a3a3a;
            }
        ''')
        
        actions = [
            ('最近更新', 'updated_at'),
            ('创建时间', 'created_at'),
            ('标题排序', 'title')
        ]
        
        for label, sort_key in actions:
            action = QAction(label, self)
            action.triggered.connect(lambda checked, k=sort_key: self._sort_notes(k))
            menu.addAction(action)
        
        menu.exec_(self.sort_combo.mapToGlobal(self.sort_combo.rect().bottomLeft()))
    
    def _sort_notes(self, sort_by: str):
        sort_labels = {
            'updated_at': '最近更新',
            'created_at': '创建时间',
            'title': '标题排序'
        }
        self.sort_combo.setText(f'排序: {sort_labels.get(sort_by, "最近更新")}')
        self.refresh_all()
    
    def _show_note_context_menu(self, pos):
        list_widget = self.sender()
        item = list_widget.itemAt(pos)
        if not item:
            return
        
        note_id = item.data(Qt.UserRole)
        if not note_id:
            return
        
        note = self.note_service.db_ops.get_note_by_id(note_id)
        if not note:
            return
        
        menu = QMenu(self)
        menu.setStyleSheet('''
            QMenu {
                background-color: #252525;
                border: 1px solid #333;
                border-radius: 6px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #3a3a3a;
            }
        ''')
        
        edit_action = QAction('编辑标题', self)
        edit_action.triggered.connect(lambda: self._edit_note_title(note_id))
        menu.addAction(edit_action)
        
        fav_text = '取消收藏' if note.is_favorite else '添加收藏'
        fav_action = QAction(fav_text, self)
        fav_action.triggered.connect(lambda: self._toggle_favorite(note_id))
        menu.addAction(fav_action)
        
        menu.addSeparator()
        
        delete_action = QAction('删除笔记', self)
        delete_action.triggered.connect(lambda: self._delete_note(note_id))
        menu.addAction(delete_action)
        
        menu.exec_(list_widget.mapToGlobal(pos))
    
    def _show_tag_context_menu(self, pos):
        list_widget = self.sender()
        item = list_widget.itemAt(pos)
        if not item:
            return
        
        tag_name = item.data(Qt.UserRole)
        if not tag_name:
            return
        
        menu = QMenu(self)
        menu.setStyleSheet('''
            QMenu {
                background-color: #252525;
                border: 1px solid #333;
                border-radius: 6px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 24px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #3a3a3a;
            }
        ''')
        
        clear_action = QAction('清除标签筛选', self)
        clear_action.triggered.connect(self._clear_tag_filter)
        menu.addAction(clear_action)
        
        menu.exec_(list_widget.mapToGlobal(pos))
    
    def _edit_note_title(self, note_id: int):
        note = self.note_service.db_ops.get_note_by_id(note_id)
        if not note:
            return
        
        new_title, ok = QInputDialog.getText(self, '编辑标题', '新标题:', text=note.title)
        if ok and new_title.strip() and new_title.strip() != note.title:
            try:
                self.note_service.update_note(note, title=new_title.strip())
                self.refresh_all()
            except ValueError as e:
                QMessageBox.warning(self, '修改失败', str(e))
    
    def _toggle_favorite(self, note_id: int):
        note = self.note_service.db_ops.get_note_by_id(note_id)
        if note:
            self.note_service.update_note(note, is_favorite=not note.is_favorite)
            self.refresh_all()
    
    def _delete_note(self, note_id: int):
        note = self.note_service.db_ops.get_note_by_id(note_id)
        if not note:
            return
        
        reply = QMessageBox.question(
            self, '确认删除',
            f'确定要删除笔记 "{note.title}" 吗？\n此操作不可恢复。',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.note_service.delete_note(note_id)
            self.note_deleted.emit(note_id)
            self.refresh_all()
    
    def _clear_tag_filter(self):
        self._current_tag_filter = None
        self.tab_widget.setCurrentIndex(0)
        self.refresh_all()
    
    def _populate_note_list(self, list_widget: QListWidget, notes: List[Note]):
        list_widget.clear()
        
        if self._search_query:
            search_lower = self._search_query.lower()
            notes = [n for n in notes if 
                     search_lower in n.title.lower() or 
                     search_lower in n.content.lower()]
        
        for note in notes:
            item = QListWidgetItem(list_widget)
            item.setData(Qt.UserRole, note.id)
            item_widget = NoteListItem(note)
            item.setSizeHint(item_widget.sizeHint())
            list_widget.addItem(item)
            list_widget.setItemWidget(item, item_widget)
    
    def _populate_tag_list(self):
        self.tags_list.clear()
        tags = self.note_service.get_all_tags()
        
        for tag in tags:
            tagged_notes = self.note_service.get_notes_by_tag(tag.name)
            count = len(tagged_notes)
            
            item = QListWidgetItem(self.tags_list)
            item.setData(Qt.UserRole, tag.name)
            
            widget = QWidget()
            layout = QHBoxLayout(widget)
            layout.setContentsMargins(12, 8, 12, 8)
            
            tag_label = QLabel(f'🏷️ {tag.name}')
            tag_label.setStyleSheet('font-size: 13px;')
            layout.addWidget(tag_label)
            
            count_label = QLabel(f'({count})')
            count_label.setStyleSheet('font-size: 11px; color: #888;')
            layout.addWidget(count_label)
            
            layout.addStretch()
            
            item.setSizeHint(widget.sizeHint())
            self.tags_list.setItemWidget(item, widget)
    
    def refresh_all(self):
        from database import DatabaseConnection
        sort_by = 'updated_at'
        if '标题' in self.sort_combo.text():
            sort_by = 'title'
        elif '创建' in self.sort_combo.text():
            sort_by = 'created_at'
        
        all_notes = self.note_service.get_all_notes(sort_by=sort_by)
        self._populate_note_list(self.all_notes_list, all_notes)
        
        recent_notes = self.note_service.get_recent_notes(limit=50)
        self._populate_note_list(self.recent_list, recent_notes)
        
        favorite_notes = self.note_service.get_favorite_notes()
        self._populate_note_list(self.favorites_list, favorite_notes)
        
        if self._current_tag_filter:
            tag_notes = self.note_service.get_notes_by_tag(self._current_tag_filter)
            self._populate_note_list(self.tags_list, tag_notes)
        else:
            self._populate_tag_list()
    
    def select_note_by_id(self, note_id: int):
        for list_widget in [self.all_notes_list, self.recent_list, self.favorites_list]:
            for i in range(list_widget.count()):
                item = list_widget.item(i)
                if item.data(Qt.UserRole) == note_id:
                    list_widget.setCurrentItem(item)
                    return
