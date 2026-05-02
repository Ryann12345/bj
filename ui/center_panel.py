from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QTextBrowser, QLineEdit,
    QPushButton, QTabWidget, QSplitter, QFrame, QLabel,
    QToolButton, QMenu, QAction, QMessageBox, QInputDialog
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QTextCursor, QIcon
from typing import Optional
from database import Note
from core import NoteService, MarkdownParser


class MarkdownEditor(QTextEdit):
    content_changed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._auto_save_timer = QTimer()
        self._auto_save_timer.setSingleShot(True)
        self._auto_save_timer.timeout.connect(self._on_auto_save_timeout)
    
    def _setup_ui(self):
        font = QFont('Consolas', 14)
        font.setStyleHint(QFont.Monospace)
        self.setFont(font)
        self.setTabStopWidth(40)
        self.setAcceptRichText(False)
        self.setLineWrapMode(QTextEdit.WidgetWidth)
        self.setPlaceholderText('在这里输入 Markdown 内容...\n\n提示：使用 [[笔记名]] 创建双向链接')
        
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
        self.setStyleSheet('''
            QTextBrowser {
                background-color: #1e1e1e;
                border: none;
                padding: 20px;
            }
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
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                    line-height: 1.6;
                    color: #e0e0e0;
                    background-color: #1e1e1e;
                    margin: 0;
                    padding: 20px;
                    font-size: 14px;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: #ffffff;
                    margin-top: 1.5em;
                    margin-bottom: 0.5em;
                    font-weight: 600;
                }}
                h1 {{ font-size: 2em; border-bottom: 1px solid #333; padding-bottom: 0.3em; }}
                h2 {{ font-size: 1.5em; border-bottom: 1px solid #333; padding-bottom: 0.3em; }}
                h3 {{ font-size: 1.25em; }}
                p {{ margin: 1em 0; }}
                a {{ color: #64b5f6; text-decoration: none; }}
                a:hover {{ text-decoration: underline; }}
                a.internal-link.exists {{ color: #81c784; }}
                a.internal-link.not-exists {{ color: #e57373; }}
                code {{
                    background-color: #2d2d2d;
                    padding: 0.2em 0.4em;
                    border-radius: 3px;
                    font-family: 'Consolas', 'Fira Code', monospace;
                    font-size: 0.9em;
                }}
                pre {{
                    background-color: #2d2d2d;
                    padding: 16px;
                    border-radius: 6px;
                    overflow-x: auto;
                    margin: 1em 0;
                }}
                pre code {{
                    background-color: transparent;
                    padding: 0;
                }}
                blockquote {{
                    border-left: 4px solid #4caf50;
                    margin: 1em 0;
                    padding: 0.5em 1em;
                    color: #9e9e9e;
                    background-color: #252525;
                }}
                ul, ol {{ padding-left: 2em; margin: 1em 0; }}
                li {{ margin: 0.5em 0; }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    margin: 1em 0;
                }}
                th, td {{
                    border: 1px solid #333;
                    padding: 8px 12px;
                    text-align: left;
                }}
                th {{ background-color: #2d2d2d; font-weight: 600; }}
                tr:nth-child(even) {{ background-color: #252525; }}
                hr {{ border: 0; border-top: 1px solid #333; margin: 2em 0; }}
                img {{ max-width: 100%; border-radius: 4px; }}
            </style>
        </head>
        <body>
            {content}
        </body>
        </html>
        '''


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
        
        toolbar_frame = QFrame()
        toolbar_frame.setStyleSheet('background-color: #252525; border-bottom: 1px solid #333;')
        toolbar_layout = QHBoxLayout(toolbar_frame)
        toolbar_layout.setContentsMargins(12, 8, 12, 8)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText('笔记标题')
        self.title_edit.setStyleSheet('font-size: 16px; font-weight: 600; padding: 8px 12px;')
        toolbar_layout.addWidget(self.title_edit, 1)
        
        toolbar_layout.addSpacing(16)
        
        self.favorite_btn = QPushButton('☆')
        self.favorite_btn.setToolTip('收藏')
        self.favorite_btn.setMaximumWidth(36)
        toolbar_layout.addWidget(self.favorite_btn)
        
        self.view_mode_btn = QPushButton('分割视图')
        self.view_mode_btn.setMaximumWidth(90)
        toolbar_layout.addWidget(self.view_mode_btn)
        
        self.save_btn = QPushButton('保存')
        self.save_btn.setMaximumWidth(60)
        self.save_btn.setStyleSheet('background-color: #0078d4; color: white; border-color: #0078d4;')
        toolbar_layout.addWidget(self.save_btn)
        
        layout.addWidget(toolbar_frame)
        
        content_frame = QFrame()
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        self.splitter = QSplitter(Qt.Horizontal)
        
        self.editor = MarkdownEditor()
        self.splitter.addWidget(self.editor)
        
        self.preview = MarkdownPreview(self.markdown_parser)
        self.splitter.addWidget(self.preview)
        
        self.splitter.setSizes([500, 500])
        
        content_layout.addWidget(self.splitter)
        layout.addWidget(content_frame)
        
        status_frame = QFrame()
        status_frame.setStyleSheet('background-color: #252525; border-top: 1px solid #333;')
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(12, 4, 12, 4)
        
        self.status_label = QLabel('未打开笔记')
        self.status_label.setStyleSheet('font-size: 11px; color: #888;')
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.word_count_label = QLabel('字数: 0')
        self.word_count_label.setStyleSheet('font-size: 11px; color: #888;')
        status_layout.addWidget(self.word_count_label)
        
        layout.addWidget(status_frame)
        
        self._update_view_mode()
    
    def _connect_signals(self):
        self.editor.content_changed.connect(self._on_content_changed)
        self.preview.link_clicked.connect(self._on_link_clicked)
        self.title_edit.editingFinished.connect(self._on_title_changed)
        self.favorite_btn.clicked.connect(self._toggle_favorite)
        self.view_mode_btn.clicked.connect(self._toggle_view_mode)
        self.save_btn.clicked.connect(self._save_current_note)
    
    def _on_content_changed(self):
        if self._current_note:
            content = self.editor.toPlainText()
            self._current_note.content = content
            self.preview.set_markdown(content)
            self._update_word_count(content)
            self.status_label.setText('● 未保存')
            self.status_label.setStyleSheet('font-size: 11px; color: #ffc107;')
    
    def _on_title_changed(self):
        if self._current_note:
            new_title = self.title_edit.text().strip()
            if new_title and new_title != self._current_note.title:
                try:
                    self.note_service.update_note(self._current_note, title=new_title)
                    self.status_label.setText('✓ 已保存')
                    self.status_label.setStyleSheet('font-size: 11px; color: #81c784;')
                except ValueError as e:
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
    
    def _toggle_view_mode(self):
        modes = ['split', 'edit', 'preview']
        current_index = modes.index(self._view_mode)
        self._view_mode = modes[(current_index + 1) % len(modes)]
        self._update_view_mode()
    
    def _update_view_mode(self):
        mode_labels = {
            'split': '分割视图',
            'edit': '编辑模式',
            'preview': '预览模式'
        }
        self.view_mode_btn.setText(mode_labels[self._view_mode])
        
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
            self.favorite_btn.setStyleSheet('color: #ffc107;')
        else:
            self.favorite_btn.setText('☆')
            self.favorite_btn.setStyleSheet('')
    
    def _update_word_count(self, content: str):
        count = len(content) if content else 0
        self.word_count_label.setText(f'字数: {count}')
    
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
            self.status_label.setText('✓ 已保存')
            self.status_label.setStyleSheet('font-size: 11px; color: #81c784;')
            self.note_saved.emit(self._current_note.id)
        except ValueError as e:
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
        self.status_label.setText(f'✓ 已加载 - {note.updated_at.strftime("%Y-%m-%d %H:%M")}')
        self.status_label.setStyleSheet('font-size: 11px; color: #81c784;')
    
    def clear_note(self):
        self._current_note = None
        self.title_edit.clear()
        self.title_edit.setEnabled(False)
        self.editor.clear()
        self.editor.setEnabled(False)
        self.preview.setHtml('')
        self._update_favorite_button()
        self._update_word_count('')
        self.status_label.setText('未打开笔记')
        self.status_label.setStyleSheet('font-size: 11px; color: #888;')
    
    def create_note_from_link(self, title: str):
        try:
            note = self.note_service.create_note(title)
            self.load_note(note)
            self.note_saved.emit(note.id)
            return note
        except ValueError as e:
            QMessageBox.warning(self, '创建失败', str(e))
            return None
    
    def get_current_note(self) -> Optional[Note]:
        return self._current_note
