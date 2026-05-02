from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QTextBrowser, QLineEdit,
    QPushButton, QSplitter, QFrame, QLabel, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QCursor
from typing import Optional
from database import Note
from core import NoteService, MarkdownParser
from .styles import ThemeColors, ThemeSpacing, ThemeRadius, ThemeFont


class MarkdownEditor(QTextEdit):
    content_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._auto_save_timer = QTimer()
        self._auto_save_timer.setSingleShot(True)
        self._auto_save_timer.timeout.connect(self._on_auto_save_timeout)
    
    def _setup_ui(self):
        font = QFont(ThemeFont.MONO_FAMILY, 14)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        self.setTabStopWidth(48)
        self.setAcceptRichText(False)
        self.setLineWrapMode(QTextEdit.WidgetWidth)
        self.setPlaceholderText('在这里输入 Markdown 内容...\n\n提示：使用 [[笔记名]] 创建双向链接')
        self.setCursorWidth(2)
        
        self.setStyleSheet(f'''
            QTextEdit {{
                background-color: {ThemeColors.BG_PRIMARY};
                border: none;
                padding: 24px 32px;
                color: {ThemeColors.TEXT_PRIMARY};
                selection-background-color: {ThemeColors.ACCENT_PRIMARY};
                selection-color: {ThemeColors.BG_PRIMARY};
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 10px;
                margin: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {ThemeColors.BORDER_MEDIUM};
                border-radius: 5px;
                min-height: 40px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {ThemeColors.BORDER_STRONG};
            }}
        ''')
        
        self.textChanged.connect(self._on_text_changed)
    
    def _on_text_changed(self):
        self._auto_save_timer.start(1000)
    
    def _on_auto_save_timeout(self):
        self.content_changed.emit()
    
    def insert_link(self, note_title: str):
        cursor = self.textCursor()
        cursor.insertText(f'[[{note_title}]]')
        self.setTextCursor(cursor)


class MarkdownPreview(QTextBrowser):
    link_clicked = pyqtSignal(str)
    
    def __init__(self, markdown_parser: MarkdownParser, parent=None):
        super().__init__(parent)
        self.markdown_parser = markdown_parser
        self._setup_ui()
    
    def _setup_ui(self):
        self.setReadOnly(True)
        self.setOpenExternalLinks(False)
        self.setOpenLinks(False)
        self.setLineWrapMode(QTextBrowser.WidgetWidth)
        
        self.setStyleSheet(f'''
            QTextBrowser {{
                background-color: {ThemeColors.BG_PRIMARY};
                border: none;
                padding: 24px 32px;
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 10px;
                margin: 4px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {ThemeColors.BORDER_MEDIUM};
                border-radius: 5px;
                min-height: 40px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {ThemeColors.BORDER_STRONG};
            }}
        ''')
        
        self.anchorClicked.connect(self._on_anchor_clicked)
    
    def _on_anchor_clicked(self, url):
        url_str = url.toString()
        if url_str.startswith('note://'):
            self.link_clicked.emit(url_str)
    
    def set_markdown(self, content: str):
        html = self.markdown_parser.parse_to_html(content)
        full_html = self._wrap_html(html)
        self.setHtml(full_html)
    
    def _wrap_html(self, content: str) -> str:
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, 'Helvetica Neue', Arial, sans-serif;
                    line-height: 1.8;
                    color: {ThemeColors.TEXT_PRIMARY};
                    background-color: {ThemeColors.BG_PRIMARY};
                    font-size: 15px;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: {ThemeColors.TEXT_PRIMARY};
                    margin-top: 1.8em;
                    margin-bottom: 0.6em;
                    font-weight: 600;
                    line-height: 1.3;
                }}
                h1 {{
                    font-size: 2em;
                    border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
                    padding-bottom: 0.4em;
                    margin-top: 0.5em;
                }}
                h2 {{
                    font-size: 1.6em;
                    border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
                    padding-bottom: 0.3em;
                }}
                h3 {{
                    font-size: 1.35em;
                }}
                h4 {{
                    font-size: 1.2em;
                }}
                h5, h6 {{
                    font-size: 1.1em;
                }}
                p {{
                    margin: 1em 0;
                }}
                a {{
                    color: {ThemeColors.ACCENT_PRIMARY};
                    text-decoration: none;
                }}
                a:hover {{
                    text-decoration: underline;
                }}
                a.internal-link.exists {{
                    color: {ThemeColors.ACCENT_SECONDARY};
                }}
                a.internal-link.not-exists {{
                    color: {ThemeColors.ACCENT_ERROR};
                }}
                a.internal-link {{
                    font-weight: 500;
                }}
                code {{
                    background-color: {ThemeColors.BG_HOVER};
                    color: {ThemeColors.ACCENT_TEAL};
                    padding: 0.2em 0.5em;
                    border-radius: {ThemeRadius.SM};
                    font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
                    font-size: 0.9em;
                }}
                pre {{
                    background-color: {ThemeColors.BG_SECONDARY};
                    padding: 16px 20px;
                    border-radius: {ThemeRadius.LG};
                    overflow-x: auto;
                    margin: 1.2em 0;
                    border: 1px solid {ThemeColors.BORDER_SUBTLE};
                }}
                pre code {{
                    background-color: transparent;
                    padding: 0;
                    color: {ThemeColors.TEXT_PRIMARY};
                }}
                blockquote {{
                    border-left: 3px solid {ThemeColors.ACCENT_PURPLE};
                    margin: 1.2em 0;
                    padding: 0.8em 1.2em;
                    color: {ThemeColors.TEXT_SECONDARY};
                    background-color: {ThemeColors.BG_SECONDARY};
                    border-radius: 0 {ThemeRadius.LG} {ThemeRadius.LG} 0;
                }}
                blockquote p {{
                    margin: 0.4em 0;
                }}
                ul, ol {{
                    padding-left: 2em;
                    margin: 1em 0;
                }}
                li {{
                    margin: 0.5em 0;
                }}
                ul li::marker {{
                    color: {ThemeColors.ACCENT_PRIMARY};
                }}
                ol li::marker {{
                    color: {ThemeColors.ACCENT_PRIMARY};
                    font-weight: 500;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    margin: 1.2em 0;
                    border-radius: {ThemeRadius.LG};
                    overflow: hidden;
                }}
                th, td {{
                    border: 1px solid {ThemeColors.BORDER_SUBTLE};
                    padding: 12px 16px;
                    text-align: left;
                }}
                th {{
                    background-color: {ThemeColors.BG_SECONDARY};
                    font-weight: 600;
                    color: {ThemeColors.TEXT_PRIMARY};
                }}
                tr:nth-child(even) {{
                    background-color: {ThemeColors.BG_SECONDARY};
                }}
                tr:hover {{
                    background-color: {ThemeColors.BG_HOVER};
                }}
                hr {{
                    border: 0;
                    border-top: 1px solid {ThemeColors.BORDER_SUBTLE};
                    margin: 2.5em 0;
                }}
                img {{
                    max-width: 100%;
                    border-radius: {ThemeRadius.LG};
                }}
                input[type="checkbox"] {{
                    width: 16px;
                    height: 16px;
                    margin-right: 8px;
                    accent-color: {ThemeColors.ACCENT_PRIMARY};
                }}
                strong {{
                    color: {ThemeColors.TEXT_PRIMARY};
                    font-weight: 600;
                }}
                em {{
                    color: {ThemeColors.TEXT_SECONDARY};
                }}
                del {{
                    color: {ThemeColors.TEXT_MUTED};
                    text-decoration-color: {ThemeColors.ACCENT_ERROR};
                }}
            </style>
        </head>
        <body>
            {content}
        </body>
        </html>
        '''


class ViewModeButton(QPushButton):
    def __init__(self, icon: str, label: str, is_active: bool = False, parent=None):
        super().__init__(label, parent)
        self._icon = icon
        self._label = label
        self._is_active = is_active
        self._update_style()
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self.setChecked(is_active)
    
    def _update_style(self):
        if self._is_active:
            self.setStyleSheet(f'''
                QPushButton {{
                    background-color: {ThemeColors.BG_HOVER};
                    color: {ThemeColors.TEXT_PRIMARY};
                    border: 1px solid {ThemeColors.BORDER_MEDIUM};
                    border-radius: {ThemeRadius.MD};
                    padding: 6px 12px;
                    font-size: {ThemeFont.SIZE_SM};
                    font-weight: {ThemeFont.WEIGHT_MEDIUM};
                }}
            ''')
        else:
            self.setStyleSheet(f'''
                QPushButton {{
                    background-color: transparent;
                    color: {ThemeColors.TEXT_MUTED};
                    border: 1px solid transparent;
                    border-radius: {ThemeRadius.MD};
                    padding: 6px 12px;
                    font-size: {ThemeFont.SIZE_SM};
                }}
                QPushButton:hover {{
                    background-color: {ThemeColors.BG_SECONDARY};
                    color: {ThemeColors.TEXT_SECONDARY};
                }}
            ''')
    
    def set_active(self, active: bool):
        self._is_active = active
        self.setChecked(active)
        self._update_style()


class CenterPanel(QWidget):
    note_saved = pyqtSignal(int)
    note_link_clicked = pyqtSignal(int)
    note_created_from_link = pyqtSignal(str)
    
    def __init__(self, note_service: NoteService, markdown_parser: MarkdownParser, parent=None):
        super().__init__(parent)
        self.note_service = note_service
        self.markdown_parser = markdown_parser
        self._current_note: Optional[Note] = None
        self._view_mode = 'split'
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        header = QFrame()
        header.setObjectName('editorHeader')
        header.setMinimumHeight(56)
        header.setStyleSheet(f'''
            #editorHeader {{
                background-color: {ThemeColors.BG_SECONDARY};
                border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
            }}
        ''')
        
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 8, 20, 8)
        header_layout.setSpacing(12)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText('笔记标题')
        self.title_edit.setStyleSheet(f'''
            QLineEdit {{
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: {ThemeRadius.MD};
                padding: 8px 12px;
                font-size: {ThemeFont.SIZE_XL};
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
            QLineEdit:hover {{
                background-color: {ThemeColors.BG_HOVER};
                border-color: {ThemeColors.BORDER_SUBTLE};
            }}
            QLineEdit:focus {{
                background-color: {ThemeColors.BG_HOVER};
                border-color: {ThemeColors.ACCENT_PRIMARY};
            }}
        ''')
        header_layout.addWidget(self.title_edit, 1)
        
        self.favorite_btn = QPushButton('☆')
        self.favorite_btn.setToolTip('收藏/取消收藏')
        self.favorite_btn.setMaximumWidth(36)
        self.favorite_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: transparent;
                border: none;
                border-radius: {ThemeRadius.MD};
                padding: 6px;
                font-size: 18px;
                color: {ThemeColors.TEXT_MUTED};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.BG_HOVER};
            }}
        ''')
        self.favorite_btn.setCursor(Qt.PointingHandCursor)
        header_layout.addWidget(self.favorite_btn)
        
        view_mode_container = QFrame()
        view_mode_container.setStyleSheet(f'''
            background-color: {ThemeColors.BG_TERTIARY};
            border-radius: {ThemeRadius.LG};
            padding: 2px;
        ''')
        view_mode_layout = QHBoxLayout(view_mode_container)
        view_mode_layout.setContentsMargins(2, 2, 2, 2)
        view_mode_layout.setSpacing(2)
        
        self.edit_btn = ViewModeButton('', '编辑', self._view_mode == 'edit')
        self.split_btn = ViewModeButton('', '分割', self._view_mode == 'split')
        self.preview_btn = ViewModeButton('', '预览', self._view_mode == 'preview')
        
        view_mode_layout.addWidget(self.edit_btn)
        view_mode_layout.addWidget(self.split_btn)
        view_mode_layout.addWidget(self.preview_btn)
        
        header_layout.addWidget(view_mode_container)
        
        self.save_btn = QPushButton('保存')
        self.save_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_PRIMARY};
                color: {ThemeColors.BG_PRIMARY};
                border: none;
                border-radius: {ThemeRadius.MD};
                padding: 8px 20px;
                font-size: {ThemeFont.SIZE_SM};
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
                min-width: 60px;
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_SECONDARY};
            }}
        ''')
        self.save_btn.setCursor(Qt.PointingHandCursor)
        header_layout.addWidget(self.save_btn)
        
        layout.addWidget(header)
        
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setHandleWidth(1)
        self.splitter.setStyleSheet(f'''
            QSplitter::handle {{
                background-color: {ThemeColors.BORDER_SUBTLE};
            }}
            QSplitter::handle:hover {{
                background-color: {ThemeColors.ACCENT_PRIMARY};
            }}
        ''')
        
        self.editor = MarkdownEditor()
        self.splitter.addWidget(self.editor)
        
        self.preview = MarkdownPreview(self.markdown_parser)
        self.splitter.addWidget(self.preview)
        
        self.splitter.setSizes([500, 500])
        
        layout.addWidget(self.splitter, 1)
        
        footer = QFrame()
        footer.setObjectName('editorFooter')
        footer.setMinimumHeight(32)
        footer.setStyleSheet(f'''
            #editorFooter {{
                background-color: {ThemeColors.BG_SECONDARY};
                border-top: 1px solid {ThemeColors.BORDER_SUBTLE};
            }}
        ''')
        
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(20, 4, 20, 4)
        footer_layout.setSpacing(16)
        
        self.status_icon = QLabel('')
        self.status_icon.setMaximumWidth(16)
        footer_layout.addWidget(self.status_icon)
        
        self.status_label = QLabel('未打开笔记')
        self.status_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        footer_layout.addWidget(self.status_label)
        
        footer_layout.addStretch()
        
        self.word_count_label = QLabel('字数: 0')
        self.word_count_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        footer_layout.addWidget(self.word_count_label)
        
        layout.addWidget(footer)
        
        self._update_view_mode()
    
    def _connect_signals(self):
        self.editor.content_changed.connect(self._on_content_changed)
        self.preview.link_clicked.connect(self._on_link_clicked)
        self.title_edit.editingFinished.connect(self._on_title_changed)
        self.favorite_btn.clicked.connect(self._toggle_favorite)
        self.save_btn.clicked.connect(self._save_current_note)
        
        self.edit_btn.clicked.connect(lambda: self._set_view_mode('edit'))
        self.split_btn.clicked.connect(lambda: self._set_view_mode('split'))
        self.preview_btn.clicked.connect(lambda: self._set_view_mode('preview'))
    
    def _set_view_mode(self, mode: str):
        if mode != self._view_mode:
            self._view_mode = mode
            self.edit_btn.set_active(mode == 'edit')
            self.split_btn.set_active(mode == 'split')
            self.preview_btn.set_active(mode == 'preview')
            self._update_view_mode()
    
    def _on_content_changed(self):
        if self._current_note:
            content = self.editor.toPlainText()
            self._current_note.content = content
            self.preview.set_markdown(content)
            self._update_word_count(content)
            self._set_status_unsaved()
    
    def _on_title_changed(self):
        if self._current_note:
            new_title = self.title_edit.text().strip()
            if new_title and new_title != self._current_note.title:
                try:
                    self.note_service.update_note(self._current_note, title=new_title)
                    self._set_status_saved()
                except ValueError as e:
                    from PyQt5.QtWidgets import QMessageBox
                    QMessageBox.warning(self, '标题修改失败', str(e))
                    self.title_edit.setText(self._current_note.title)
    
    def _on_link_clicked(self, url: str):
        if url.startswith('note://create/'):
            note_title = url.replace('note://create/', '')
            self.note_created_from_link.emit(note_title)
        elif url.startswith('note://'):
            try:
                note_id = int(url.replace('note://', ''))
                self.note_link_clicked.emit(note_id)
            except ValueError:
                pass
    
    def _toggle_favorite(self):
        if self._current_note:
            self.note_service.update_note(self._current_note, is_favorite=not self._current_note.is_favorite)
            self._update_favorite_button()
    
    def _update_view_mode(self):
        if self._view_mode == 'split':
            self.editor.show()
            self.preview.show()
            self.splitter.setSizes([500, 500])
        elif self._view_mode == 'edit':
            self.editor.show()
            self.preview.hide()
        elif self._view_mode == 'preview':
            self.editor.hide()
            self.preview.show()
    
    def _update_favorite_button(self):
        if self._current_note and self._current_note.is_favorite:
            self.favorite_btn.setText('★')
            self.favorite_btn.setStyleSheet(f'''
                QPushButton {{
                    background-color: transparent;
                    border: none;
                    border-radius: {ThemeRadius.MD};
                    padding: 6px;
                    font-size: 18px;
                    color: {ThemeColors.ACCENT_WARNING};
                }}
                QPushButton:hover {{
                    background-color: {ThemeColors.BG_HOVER};
                }}
            ''')
        else:
            self.favorite_btn.setText('☆')
            self.favorite_btn.setStyleSheet(f'''
                QPushButton {{
                    background-color: transparent;
                    border: none;
                    border-radius: {ThemeRadius.MD};
                    padding: 6px;
                    font-size: 18px;
                    color: {ThemeColors.TEXT_MUTED};
                }}
                QPushButton:hover {{
                    background-color: {ThemeColors.BG_HOVER};
                }}
            ''')
    
    def _update_word_count(self, content: str):
        count = len(content) if content else 0
        self.word_count_label.setText(f'字数: {count}')
    
    def _set_status_unsaved(self):
        self.status_icon.setText('●')
        self.status_icon.setStyleSheet(f'color: {ThemeColors.ACCENT_WARNING}; font-size: 12px;')
        self.status_label.setText('未保存')
        self.status_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.ACCENT_WARNING};
        ''')
    
    def _set_status_saved(self):
        self.status_icon.setText('✓')
        self.status_icon.setStyleSheet(f'color: {ThemeColors.ACCENT_SECONDARY}; font-size: 12px;')
        self.status_label.setText('已保存')
        self.status_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.ACCENT_SECONDARY};
        ''')
    
    def _save_current_note(self):
        if not self._current_note:
            return
        
        title = self.title_edit.text().strip()
        content = self.editor.toPlainText()
        
        try:
            updated_note = self.note_service.update_note(
                self._current_note,
                title=title,
                content=content
            )
            self._current_note = updated_note
            self._set_status_saved()
            self.note_saved.emit(self._current_note.id)
        except ValueError as e:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(self, '保存失败', str(e))
    
    def load_note(self, note: Note):
        self._current_note = note
        self.title_edit.setText(note.title)
        self.title_edit.setEnabled(True)
        self.editor.setPlainText(note.content)
        self.editor.setEnabled(True)
        self.preview.set_markdown(note.content)
        self._update_favorite_button()
        self._update_word_count(note.content)
        
        self.status_icon.setText('✓')
        self.status_icon.setStyleSheet(f'color: {ThemeColors.ACCENT_SECONDARY}; font-size: 12px;')
        self.status_label.setText(f'已加载 - {note.updated_at.strftime("%Y-%m-%d %H:%M")}')
        self.status_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
        ''')
    
    def clear_note(self):
        self._current_note = None
        self.title_edit.clear()
        self.title_edit.setEnabled(False)
        self.editor.clear()
        self.editor.setEnabled(False)
        self.preview.setHtml('')
        self._update_favorite_button()
        self._update_word_count('')
        
        self.status_icon.setText('')
        self.status_label.setText('未打开笔记')
        self.status_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XS};
            color: {ThemeColors.TEXT_MUTED};
        ''')
    
    def create_note_from_link(self, title: str):
        try:
            note = self.note_service.create_note(title)
            self.load_note(note)
            self.note_saved.emit(note.id)
            return note
        except ValueError as e:
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(self, '创建失败', str(e))
            return None
    
    def get_current_note(self) -> Optional[Note]:
        return self._current_note
