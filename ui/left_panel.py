from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QLabel,
    QFrame, QPushButton, QListWidget, QListWidgetItem,
    QMenu, QAction, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QCursor
from typing import List, Optional
from database import Note, Tag
from core import NoteService
from .styles import ThemeColors, ThemeSpacing, ThemeRadius, ThemeFont


class NoteCardWidget(QFrame):
    clicked = pyqtSignal(int)
    context_menu_requested = pyqtSignal(int, QCursor)
    
    def __init__(self, note: Note, is_selected: bool = False, parent=None):
        super().__init__(parent)
        self.note = note
        self._is_selected = is_selected
        self._setup_ui()
        self.setCursor(Qt.PointingHandCursor)
    
    def _setup_ui(self):
        self.setObjectName('noteCard')
        self.setMinimumHeight(72)
        self.setMaximumHeight(88)
        self._update_style()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        
        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        
        if self.note.is_favorite:
            fav_icon = QLabel('★')
            fav_icon.setStyleSheet(f'color: {ThemeColors.ACCENT_WARNING}; font-size: 14px;')
            fav_icon.setMaximumWidth(16)
            top_row.addWidget(fav_icon)
        
        title_label = QLabel(self.note.title)
        title_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_LG};
            font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            color: {ThemeColors.TEXT_PRIMARY if self._is_selected else ThemeColors.TEXT_SECONDARY};
        ''')
        title_label.setObjectName('cardTitle')
        title_label.setWordWrap(True)
        title_label.setMaximumHeight(40)
        top_row.addWidget(title_label, 1)
        
        time_label = QLabel(self.note.updated_at.strftime('%m-%d %H:%M'))
        time_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        time_label.setMaximumWidth(70)
        top_row.addWidget(time_label)
        
        layout.addLayout(top_row)
        
        if self.note.content or self.note.tags:
            bottom_row = QHBoxLayout()
            bottom_row.setSpacing(8)
            
            if self.note.content:
                preview = self.note.content[:80].replace('\n', ' ').strip()
                if preview:
                    preview_label = QLabel(preview + ('...' if len(preview) >= 80 else ''))
                    preview_label.setStyleSheet(f'''
                        font-size: {ThemeFont.SIZE_SM};
                        color: {ThemeColors.TEXT_MUTED};
                    ''')
                    preview_label.setObjectName('cardPreview')
                    preview_label.setWordWrap(True)
                    preview_label.setMaximumHeight(32)
                    bottom_row.addWidget(preview_label, 1)
            
            if self.note.tags:
                tags_row = QHBoxLayout()
                tags_row.setSpacing(4)
                for tag in self.note.tags[:2]:
                    tag_chip = QLabel(f'#{tag.name}')
                    tag_chip.setStyleSheet(f'''
                        font-size: {ThemeFont.SIZE_XS};
                        color: {ThemeColors.ACCENT_TEAL};
                        background-color: rgba(148, 226, 213, 0.1);
                        padding: 2px 6px;
                        border-radius: {ThemeRadius.SM};
                    ''')
                    tags_row.addWidget(tag_chip)
                if len(self.note.tags) > 2:
                    more_label = QLabel(f'+{len(self.note.tags) - 2}')
                    more_label.setStyleSheet(f'''
                        font-size: {ThemeFont.SIZE_XS};
                        color: {ThemeColors.TEXT_MUTED};
                    ''')
                    tags_row.addWidget(more_label)
                bottom_row.addLayout(tags_row)
            
            layout.addLayout(bottom_row)
    
    def _update_style(self):
        if self._is_selected:
            self.setStyleSheet(f'''
                #noteCard {{
                    background-color: {ThemeColors.BG_HOVER};
                    border: 1px solid {ThemeColors.ACCENT_PRIMARY};
                    border-radius: {ThemeRadius.LG};
                }}
            ''')
        else:
            self.setStyleSheet(f'''
                #noteCard {{
                    background-color: transparent;
                    border: 1px solid transparent;
                    border-radius: {ThemeRadius.LG};
                }}
                #noteCard:hover {{
                    background-color: {ThemeColors.BG_SECONDARY};
                    border: 1px solid {ThemeColors.BORDER_SUBTLE};
                }}
            ''')
    
    def set_selected(self, selected: bool):
        self._is_selected = selected
        self._update_style()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.note.id)
        elif event.button() == Qt.RightButton:
            self.context_menu_requested.emit(self.note.id, QCursor.pos())
        super().mousePressEvent(event)


class TrashNoteCardWidget(QFrame):
    restore_requested = pyqtSignal(int)
    permanent_delete_requested = pyqtSignal(int)
    
    def __init__(self, note: Note, is_selected: bool = False, parent=None):
        super().__init__(parent)
        self.note = note
        self._is_selected = is_selected
        self._setup_ui()
    
    def _setup_ui(self):
        self.setObjectName('trashNoteCard')
        self.setMinimumHeight(72)
        self.setMaximumHeight(88)
        self._update_style()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        
        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        
        title_label = QLabel(self.note.title)
        title_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_LG};
            font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            color: {ThemeColors.TEXT_MUTED};
            text-decoration: line-through;
        ''')
        top_row.addWidget(title_label, 1)
        
        time_label = QLabel(self.note.deleted_at.strftime('%m-%d %H:%M') if self.note.deleted_at else '')
        time_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        time_label.setMaximumWidth(70)
        top_row.addWidget(time_label)
        
        layout.addLayout(top_row)
        
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(8)
        
        if self.note.content:
            preview = self.note.content[:60].replace('\n', ' ').strip()
            if preview:
                preview_label = QLabel(preview + ('...' if len(preview) >= 60 else ''))
                preview_label.setStyleSheet(f'''
                    font-size: {ThemeFont.SIZE_SM};
                    color: {ThemeColors.TEXT_MUTED};
                ''')
                bottom_row.addWidget(preview_label, 1)
        
        bottom_row.addStretch()
        
        restore_btn = QPushButton('恢复')
        restore_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_SECONDARY};
                color: white;
                border: none;
                border-radius: {ThemeRadius.MD};
                padding: 4px 12px;
                font-size: {ThemeFont.SIZE_SM};
                font-weight: {ThemeFont.WEIGHT_MEDIUM};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_PRIMARY};
            }}
        ''')
        restore_btn.setCursor(Qt.PointingHandCursor)
        restore_btn.clicked.connect(lambda: self.restore_requested.emit(self.note.id))
        bottom_row.addWidget(restore_btn)
        
        delete_btn = QPushButton('永久删除')
        delete_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_ERROR};
                color: white;
                border: none;
                border-radius: {ThemeRadius.MD};
                padding: 4px 12px;
                font-size: {ThemeFont.SIZE_SM};
                font-weight: {ThemeFont.WEIGHT_MEDIUM};
            }}
            QPushButton:hover {{
                background-color: #ef4444;
            }}
        ''')
        delete_btn.setCursor(Qt.PointingHandCursor)
        delete_btn.clicked.connect(lambda: self.permanent_delete_requested.emit(self.note.id))
        bottom_row.addWidget(delete_btn)
        
        layout.addLayout(bottom_row)
    
    def _update_style(self):
        self.setStyleSheet(f'''
            #trashNoteCard {{
                background-color: {ThemeColors.BG_SECONDARY};
                border: 1px solid {ThemeColors.BORDER_SUBTLE};
                border-radius: {ThemeRadius.LG};
                opacity: 0.8;
            }}
            #trashNoteCard:hover {{
                background-color: {ThemeColors.BG_HOVER};
                border: 1px solid {ThemeColors.BORDER_MEDIUM};
                opacity: 1;
            }}
        ''')


class TagChipWidget(QFrame):
    clicked = pyqtSignal(str)
    
    def __init__(self, tag: Tag, note_count: int, is_selected: bool = False, parent=None):
        super().__init__(parent)
        self.tag = tag
        self.note_count = note_count
        self._is_selected = is_selected
        self._setup_ui()
        self.setCursor(Qt.PointingHandCursor)
    
    def _setup_ui(self):
        self.setObjectName('tagChip')
        self.setMinimumHeight(40)
        self._update_style()
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)
        
        icon_label = QLabel('🏷️')
        icon_label.setMaximumWidth(20)
        layout.addWidget(icon_label)
        
        name_label = QLabel(self.tag.name)
        name_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_MD};
            font-weight: {ThemeFont.WEIGHT_MEDIUM};
            color: {ThemeColors.TEXT_PRIMARY if self._is_selected else ThemeColors.TEXT_SECONDARY};
        ''')
        layout.addWidget(name_label, 1)
        
        count_label = QLabel(str(self.note_count))
        count_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
            background-color: {ThemeColors.BG_HOVER};
            padding: 2px 8px;
            border-radius: {ThemeRadius.FULL};
        ''')
        layout.addWidget(count_label)
    
    def _update_style(self):
        if self._is_selected:
            self.setStyleSheet(f'''
                #tagChip {{
                    background-color: {ThemeColors.BG_HOVER};
                    border: 1px solid {ThemeColors.ACCENT_PRIMARY};
                    border-radius: {ThemeRadius.LG};
                }}
            ''')
        else:
            self.setStyleSheet(f'''
                #tagChip {{
                    background-color: transparent;
                    border: 1px solid transparent;
                    border-radius: {ThemeRadius.LG};
                }}
                #tagChip:hover {{
                    background-color: {ThemeColors.BG_SECONDARY};
                    border: 1px solid {ThemeColors.BORDER_SUBTLE};
                }}
            ''')
    
    def set_selected(self, selected: bool):
        self._is_selected = selected
        self._update_style()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.tag.name)
        super().mousePressEvent(event)


class SearchBar(QFrame):
    search_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
    
    def _setup_ui(self):
        self.setObjectName('searchBar')
        self.setStyleSheet(f'''
            #searchBar {{
                background-color: {ThemeColors.BG_SECONDARY};
                border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
            }}
        ''')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        
        search_icon = QLabel('🔍')
        search_icon.setMaximumWidth(20)
        layout.addWidget(search_icon)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索笔记...')
        self.search_input.setStyleSheet(f'''
            QLineEdit {{
                background-color: {ThemeColors.BG_TERTIARY};
                border: 1px solid transparent;
                border-radius: {ThemeRadius.LG};
                padding: 8px 12px;
                font-size: {ThemeFont.SIZE_MD};
            }}
            QLineEdit:focus {{
                border-color: {ThemeColors.ACCENT_PRIMARY};
                background-color: {ThemeColors.BG_SECONDARY};
            }}
        ''')
        self.search_input.textChanged.connect(self.search_changed.emit)
        layout.addWidget(self.search_input)


class ToolBar(QFrame):
    new_note_clicked = pyqtSignal()
    sort_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
    
    def _setup_ui(self):
        self.setObjectName('toolBar')
        self.setMinimumHeight(48)
        self.setStyleSheet(f'''
            #toolBar {{
                background-color: {ThemeColors.BG_SECONDARY};
                border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
            }}
        ''')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(8)
        
        self.new_btn = QPushButton('+ 新建笔记')
        self.new_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_PRIMARY};
                color: {ThemeColors.BG_PRIMARY};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 8px 16px;
                font-size: {ThemeFont.SIZE_SM};
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_SECONDARY};
            }}
        ''')
        self.new_btn.clicked.connect(self.new_note_clicked.emit)
        layout.addWidget(self.new_btn)
        
        layout.addStretch()
        
        self.sort_btn = QPushButton('⇅ 排序')
        self.sort_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: transparent;
                color: {ThemeColors.TEXT_MUTED};
                border: 1px solid {ThemeColors.BORDER_SUBTLE};
                border-radius: {ThemeRadius.LG};
                padding: 6px 12px;
                font-size: {ThemeFont.SIZE_SM};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.BG_HOVER};
                border-color: {ThemeColors.BORDER_MEDIUM};
                color: {ThemeColors.TEXT_SECONDARY};
            }}
        ''')
        self.sort_btn.clicked.connect(self.sort_clicked.emit)
        layout.addWidget(self.sort_btn)


class CustomTabBar(QFrame):
    tab_changed = pyqtSignal(int)
    
    TAB_LABELS = ['📝 全部', '🕐 最近', '⭐ 收藏', '🏷️ 标签', '🗑️ 回收站']
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_index = 0
        self._setup_ui()
    
    def _setup_ui(self):
        self.setObjectName('customTabBar')
        self.setMinimumHeight(44)
        self.setStyleSheet(f'''
            #customTabBar {{
                background-color: {ThemeColors.BG_SECONDARY};
                border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
            }}
        ''')
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 0)
        layout.setSpacing(2)
        
        self._tab_buttons = []
        for i, label in enumerate(self.TAB_LABELS):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setChecked(i == self._current_index)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, idx=i: self._on_tab_clicked(idx))
            self._update_tab_button_style(btn, i == self._current_index)
            layout.addWidget(btn)
            self._tab_buttons.append(btn)
        
        layout.addStretch()
    
    def _update_tab_button_style(self, btn: QPushButton, is_selected: bool):
        if is_selected:
            btn.setStyleSheet(f'''
                QPushButton {{
                    background-color: {ThemeColors.BG_HOVER};
                    color: {ThemeColors.TEXT_PRIMARY};
                    border: none;
                    border-bottom: 2px solid {ThemeColors.ACCENT_PRIMARY};
                    border-radius: {ThemeRadius.MD} {ThemeRadius.MD} 0 0;
                    padding: 8px 16px;
                    font-size: {ThemeFont.SIZE_SM};
                    font-weight: {ThemeFont.WEIGHT_MEDIUM};
                }}
            ''')
        else:
            btn.setStyleSheet(f'''
                QPushButton {{
                    background-color: transparent;
                    color: {ThemeColors.TEXT_MUTED};
                    border: none;
                    border-bottom: 2px solid transparent;
                    border-radius: {ThemeRadius.MD} {ThemeRadius.MD} 0 0;
                    padding: 8px 16px;
                    font-size: {ThemeFont.SIZE_SM};
                }}
                QPushButton:hover {{
                    background-color: {ThemeColors.BG_HOVER};
                    color: {ThemeColors.TEXT_SECONDARY};
                }}
            ''')
    
    def _on_tab_clicked(self, index: int):
        if index != self._current_index:
            self._current_index = index
            for i, btn in enumerate(self._tab_buttons):
                btn.setChecked(i == index)
                self._update_tab_button_style(btn, i == index)
            self.tab_changed.emit(index)
    
    def set_current_index(self, index: int):
        if 0 <= index < len(self._tab_buttons):
            self._on_tab_clicked(index)
    
    def current_index(self) -> int:
        return self._current_index


class LeftPanel(QWidget):
    note_selected = pyqtSignal(int)
    note_created = pyqtSignal(int)
    note_deleted = pyqtSignal(int)
    tag_selected = pyqtSignal(str)
    search_performed = pyqtSignal(str)
    
    def __init__(self, note_service: NoteService, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self._current_tab = 0
        self._current_filter = 'all'
        self._current_tag_filter = None
        self._search_query = ''
        self._selected_note_id: Optional[int] = None
        self._sort_by = 'updated_at'
        self._setup_ui()
        self._connect_signals()
        self.refresh_all()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.search_bar = SearchBar()
        layout.addWidget(self.search_bar)
        
        self.tool_bar = ToolBar()
        layout.addWidget(self.tool_bar)
        
        self.tab_bar = CustomTabBar()
        layout.addWidget(self.tab_bar)
        
        self.list_container = QFrame()
        self.list_container.setObjectName('listContainer')
        self.list_container.setStyleSheet(f'''
            #listContainer {{
                background-color: {ThemeColors.BG_PRIMARY};
            }}
        ''')
        
        list_layout = QVBoxLayout(self.list_container)
        list_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet(f'''
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
        ''')
        
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(8, 8, 8, 8)
        self.scroll_layout.setSpacing(4)
        self.scroll_layout.addStretch()
        
        scroll_area.setWidget(self.scroll_content)
        list_layout.addWidget(scroll_area)
        
        layout.addWidget(self.list_container, 1)
    
    def _connect_signals(self):
        self.search_bar.search_changed.connect(self._on_search)
        self.tool_bar.new_note_clicked.connect(self._create_new_note)
        self.tool_bar.sort_clicked.connect(self._show_sort_menu)
        self.tab_bar.tab_changed.connect(self._on_tab_changed)
    
    def _on_search(self, query: str):
        self._search_query = query
        self.search_performed.emit(query)
        self.refresh_all()
    
    def _on_tab_changed(self, index: int):
        self._current_tab = index
        tab_labels = CustomTabBar.TAB_LABELS
        if '全部' in tab_labels[index]:
            self._current_filter = 'all'
            self._current_tag_filter = None
        elif '最近' in tab_labels[index]:
            self._current_filter = 'recent'
            self._current_tag_filter = None
        elif '收藏' in tab_labels[index]:
            self._current_filter = 'favorites'
            self._current_tag_filter = None
        elif '标签' in tab_labels[index]:
            self._current_filter = 'tags'
        elif '回收站' in tab_labels[index]:
            self._current_filter = 'trash'
            self._current_tag_filter = None
        self.refresh_all()
    
    def _show_sort_menu(self):
        from PyQt5.QtWidgets import QMenu
        menu = QMenu(self)
        menu.setStyleSheet(f'''
            QMenu {{
                background-color: {ThemeColors.BG_SECONDARY};
                border: 1px solid {ThemeColors.BORDER_MEDIUM};
                border-radius: {ThemeRadius.LG};
                padding: 4px;
            }}
            QMenu::item {{
                padding: 8px 20px;
                border-radius: {ThemeRadius.MD};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_SECONDARY};
            }}
            QMenu::item:selected {{
                background-color: {ThemeColors.BG_HOVER};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
        ''')
        
        sort_options = [
            ('最近更新', 'updated_at'),
            ('创建时间', 'created_at'),
            ('标题排序', 'title')
        ]
        
        for label, key in sort_options:
            action = menu.addAction(label)
            action.triggered.connect(lambda checked, k=key: self._sort_notes(k))
        
        menu.exec_(self.tool_bar.sort_btn.mapToGlobal(self.tool_bar.sort_btn.rect().bottomLeft()))
    
    def _sort_notes(self, sort_by: str):
        self._sort_by = sort_by
        sort_labels = {
            'updated_at': '最近更新',
            'created_at': '创建时间',
            'title': '标题排序'
        }
        self.tool_bar.sort_btn.setText(f'⇅ {sort_labels.get(sort_by, "排序")}')
        self.refresh_all()
    
    def _create_new_note(self):
        from .dialogs import NewNoteDialog
        dialog = NewNoteDialog(self)
        if dialog.exec_() == NewNoteDialog.Accepted:
            title = dialog.get_title()
            if title.strip():
                try:
                    note = self.note_service.create_note(title.strip())
                    self.refresh_all()
                    self.note_created.emit(note.id)
                    self._select_note(note.id)
                except Exception as e:
                    from PyQt5.QtWidgets import QMessageBox
                    QMessageBox.warning(self, '创建失败', str(e))
    
    def _select_note(self, note_id: int):
        self._selected_note_id = note_id
        self.note_selected.emit(note_id)
        self.refresh_all()
    
    def _on_note_card_clicked(self, note_id: int):
        self._select_note(note_id)
    
    def _on_context_menu_requested(self, note_id: int, pos):
        from PyQt5.QtWidgets import QMenu, QAction, QMessageBox
        note = self.note_service.db_ops.get_note_by_id(note_id)
        if not note:
            return
        
        menu = QMenu(self)
        menu.setStyleSheet(f'''
            QMenu {{
                background-color: {ThemeColors.BG_SECONDARY};
                border: 1px solid {ThemeColors.BORDER_MEDIUM};
                border-radius: {ThemeRadius.LG};
                padding: 4px;
            }}
            QMenu::item {{
                padding: 8px 20px;
                border-radius: {ThemeRadius.MD};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_SECONDARY};
            }}
            QMenu::item:selected {{
                background-color: {ThemeColors.BG_HOVER};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
            QMenu::separator {{
                height: 1px;
                background-color: {ThemeColors.BORDER_SUBTLE};
                margin: 4px 8px;
            }}
        ''')
        
        edit_action = QAction('✏️  编辑标题', self)
        edit_action.triggered.connect(lambda: self._edit_note_title(note_id))
        menu.addAction(edit_action)
        
        fav_text = '⭐  取消收藏' if note.is_favorite else '⭐  添加收藏'
        fav_action = QAction(fav_text, self)
        fav_action.triggered.connect(lambda: self._toggle_favorite(note_id))
        menu.addAction(fav_action)
        
        menu.addSeparator()
        
        delete_action = QAction('🗑️  删除笔记', self)
        delete_action.triggered.connect(lambda: self._delete_note(note_id))
        menu.addAction(delete_action)
        
        menu.exec_(pos)
    
    def _edit_note_title(self, note_id: int):
        note = self.note_service.db_ops.get_note_by_id(note_id)
        if not note:
            return
        
        from .dialogs import EditTitleDialog
        dialog = EditTitleDialog(note.title, self)
        if dialog.exec_() == EditTitleDialog.Accepted:
            new_title = dialog.get_title()
            if new_title.strip() and new_title.strip() != note.title:
                try:
                    self.note_service.update_note(note, title=new_title.strip())
                    self.refresh_all()
                except Exception as e:
                    from PyQt5.QtWidgets import QMessageBox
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
        
        from .dialogs import ConfirmDialog
        dialog = ConfirmDialog(
            f'确定要删除笔记 "{note.title}" 吗？',
            '笔记将移至回收站，可随时恢复。',
            '删除',
            self
        )
        if dialog.exec_() == ConfirmDialog.Accepted:
            self.note_service.delete_note(note_id)
            if self._selected_note_id == note_id:
                self._selected_note_id = None
            self.note_deleted.emit(note_id)
            self.refresh_all()
    
    def _on_restore_note(self, note_id: int):
        from PyQt5.QtWidgets import QMessageBox
        note = self.note_service.db_ops.get_note_by_id(note_id, include_deleted=True)
        if not note:
            return
        
        if self.note_service.restore_note(note_id):
            QMessageBox.information(self, '恢复成功', f'笔记 "{note.title}" 已成功恢复。')
            self.refresh_all()
    
    def _on_permanent_delete_note(self, note_id: int):
        from PyQt5.QtWidgets import QMessageBox
        from .dialogs import ConfirmDialog
        
        note = self.note_service.db_ops.get_note_by_id(note_id, include_deleted=True)
        if not note:
            return
        
        dialog = ConfirmDialog(
            f'确定要永久删除笔记 "{note.title}" 吗？',
            '此操作不可恢复，笔记将被永久删除。',
            '永久删除',
            self
        )
        
        if dialog.exec_() == ConfirmDialog.Accepted:
            if self.note_service.permanent_delete_note(note_id):
                QMessageBox.information(self, '删除成功', f'笔记 "{note.title}" 已永久删除。')
                self.refresh_all()
    
    def _clear_tag_filter(self):
        self._current_tag_filter = None
        self.tab_bar.set_current_index(0)
        self.refresh_all()
    
    def _on_tag_chip_clicked(self, tag_name: str):
        self._current_tag_filter = tag_name
        self.tag_selected.emit(tag_name)
        self.refresh_all()
    
    def _populate_notes(self, notes: List[Note]):
        for i in reversed(range(self.scroll_layout.count())):
            item = self.scroll_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        if self._search_query:
            search_lower = self._search_query.lower()
            notes = [n for n in notes if 
                     search_lower in n.title.lower() or 
                     search_lower in n.content.lower()]
        
        if not notes:
            empty_widget = QFrame()
            empty_widget.setMinimumHeight(120)
            empty_layout = QVBoxLayout(empty_widget)
            empty_layout.setAlignment(Qt.AlignCenter)
            
            empty_icon = QLabel('📭')
            empty_icon.setStyleSheet(f'font-size: 32px;')
            empty_icon.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_icon)
            
            empty_text = QLabel('暂无笔记' if not self._search_query else '未找到匹配的笔记')
            empty_text.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_MUTED};
            ''')
            empty_text.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_text)
            
            self.scroll_layout.insertWidget(0, empty_widget)
            return
        
        for note in notes:
            is_selected = self._selected_note_id == note.id
            card = NoteCardWidget(note, is_selected)
            card.clicked.connect(self._on_note_card_clicked)
            card.context_menu_requested.connect(self._on_context_menu_requested)
            self.scroll_layout.insertWidget(self.scroll_layout.count() - 1, card)
    
    def _populate_tags(self):
        for i in reversed(range(self.scroll_layout.count())):
            item = self.scroll_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        tags = self.note_service.get_all_tags()
        
        if self._current_tag_filter:
            header = QFrame()
            header.setMinimumHeight(40)
            header_layout = QHBoxLayout(header)
            header_layout.setContentsMargins(0, 0, 0, 0)
            
            back_btn = QPushButton('←  返回所有标签')
            back_btn.setStyleSheet(f'''
                QPushButton {{
                    background-color: transparent;
                    color: {ThemeColors.ACCENT_PRIMARY};
                    border: none;
                    font-size: {ThemeFont.SIZE_SM};
                    padding: 4px 8px;
                }}
                QPushButton:hover {{
                    color: {ThemeColors.ACCENT_SECONDARY};
                }}
            ''')
            back_btn.setCursor(Qt.PointingHandCursor)
            back_btn.clicked.connect(self._clear_tag_filter)
            header_layout.addWidget(back_btn)
            header_layout.addStretch()
            
            self.scroll_layout.insertWidget(0, header)
            
            tag_notes = self.note_service.get_notes_by_tag(self._current_tag_filter)
            self._populate_notes(tag_notes)
            return
        
        if not tags:
            empty_widget = QFrame()
            empty_widget.setMinimumHeight(120)
            empty_layout = QVBoxLayout(empty_widget)
            empty_layout.setAlignment(Qt.AlignCenter)
            
            empty_icon = QLabel('🏷️')
            empty_icon.setStyleSheet(f'font-size: 32px;')
            empty_icon.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_icon)
            
            empty_text = QLabel('暂无标签')
            empty_text.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_MUTED};
            ''')
            empty_text.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_text)
            
            self.scroll_layout.insertWidget(0, empty_widget)
            return
        
        for tag in tags:
            tag_notes = self.note_service.get_notes_by_tag(tag.name)
            chip = TagChipWidget(tag, len(tag_notes))
            chip.clicked.connect(self._on_tag_chip_clicked)
            self.scroll_layout.insertWidget(self.scroll_layout.count() - 1, chip)
    
    def _populate_trash(self):
        for i in reversed(range(self.scroll_layout.count())):
            item = self.scroll_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        notes = self.note_service.get_deleted_notes()
        
        if not notes:
            empty_widget = QFrame()
            empty_widget.setMinimumHeight(120)
            empty_layout = QVBoxLayout(empty_widget)
            empty_layout.setAlignment(Qt.AlignCenter)
            
            empty_icon = QLabel('🗑️')
            empty_icon.setStyleSheet(f'font-size: 32px;')
            empty_icon.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_icon)
            
            empty_text = QLabel('回收站为空')
            empty_text.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_MUTED};
            ''')
            empty_text.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_text)
            
            self.scroll_layout.insertWidget(0, empty_widget)
            return
        
        for note in notes:
            is_selected = self._selected_note_id == note.id
            card = TrashNoteCardWidget(note, is_selected)
            card.restore_requested.connect(self._on_restore_note)
            card.permanent_delete_requested.connect(self._on_permanent_delete_note)
            self.scroll_layout.insertWidget(self.scroll_layout.count() - 1, card)
    
    def refresh_all(self):
        if self._current_filter == 'tags':
            self._populate_tags()
            return
        
        if self._current_filter == 'trash':
            self._populate_trash()
            return
        
        sort_by = self._sort_by
        ascending = sort_by == 'title'
        
        if self._current_filter == 'all':
            notes = self.note_service.get_all_notes(sort_by=sort_by, ascending=ascending)
        elif self._current_filter == 'recent':
            notes = self.note_service.get_recent_notes(limit=50)
        elif self._current_filter == 'favorites':
            notes = self.note_service.get_favorite_notes()
        else:
            notes = []
        
        self._populate_notes(notes)
    
    def select_note_by_id(self, note_id: int):
        self._selected_note_id = note_id
        self.refresh_all()
