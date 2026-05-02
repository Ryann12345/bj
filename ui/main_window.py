from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QMessageBox, QStatusBar, QMenuBar, QMenu, QAction, QToolBar,
    QInputDialog, QFileDialog
)
import os
from datetime import datetime
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QKeySequence
from typing import Optional
from database import Note
from core import NoteService, LinkService, MarkdownParser
from .left_panel import LeftPanel
from .center_panel import CenterPanel
from .right_panel import RightPanel
from .styles import get_stylesheet


class MainWindow(QMainWindow):
    def __init__(
        self,
        note_service: NoteService,
        link_service: LinkService,
        markdown_parser: MarkdownParser,
        parent=None
    ):
        super().__init__(parent)
        self.note_service = note_service
        self.link_service = link_service
        self.markdown_parser = markdown_parser
        self._current_note_id: Optional[int] = None
        
        self._setup_ui()
        self._setup_menu_bar()
        self._setup_status_bar()
        self._connect_signals()
    
    def _setup_ui(self):
        self.setWindowTitle('本地知识库')
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        self.setStyleSheet(get_stylesheet())
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        main_splitter = QSplitter(Qt.Horizontal)
        
        self.left_panel = LeftPanel(self.note_service)
        self.left_panel.setMinimumWidth(250)
        main_splitter.addWidget(self.left_panel)
        
        self.center_panel = CenterPanel(self.note_service, self.markdown_parser)
        main_splitter.addWidget(self.center_panel)
        
        self.right_panel = RightPanel(self.note_service, self.link_service)
        self.right_panel.setMinimumWidth(280)
        main_splitter.addWidget(self.right_panel)
        
        main_splitter.setSizes([300, 700, 300])
        
        layout.addWidget(main_splitter)
    
    def _setup_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu('文件(&F)')
        
        new_note_action = QAction('新建笔记(&N)', self)
        new_note_action.setShortcut(QKeySequence.New)
        new_note_action.triggered.connect(self._create_new_note)
        file_menu.addAction(new_note_action)
        
        file_menu.addSeparator()
        
        save_action = QAction('保存(&S)', self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self._save_current_note)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        import_action = QAction('导入 Markdown(&I)', self)
        import_action.setShortcut('Ctrl+I')
        import_action.triggered.connect(self._import_markdown)
        file_menu.addAction(import_action)
        
        export_action = QAction('导出当前笔记(&E)', self)
        export_action.setShortcut('Ctrl+E')
        export_action.triggered.connect(self._export_current_note)
        file_menu.addAction(export_action)
        
        export_all_action = QAction('导出所有笔记(&A)', self)
        export_all_action.setShortcut('Ctrl+Shift+E')
        export_all_action.triggered.connect(self._export_all_notes)
        file_menu.addAction(export_all_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('退出(&X)', self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        edit_menu = menubar.addMenu('编辑(&E)')
        
        delete_note_action = QAction('删除当前笔记(&D)', self)
        delete_note_action.setShortcut(QKeySequence.Delete)
        delete_note_action.triggered.connect(self._delete_current_note)
        edit_menu.addAction(delete_note_action)
        
        edit_menu.addSeparator()
        
        toggle_favorite_action = QAction('切换收藏(&F)', self)
        toggle_favorite_action.setShortcut('Ctrl+F')
        toggle_favorite_action.triggered.connect(self._toggle_current_favorite)
        edit_menu.addAction(toggle_favorite_action)
        
        view_menu = menubar.addMenu('视图(&V)')
        
        toggle_view_mode_action = QAction('切换视图模式(&V)', self)
        toggle_view_mode_action.setShortcut('Ctrl+Shift+V')
        toggle_view_mode_action.triggered.connect(self._toggle_view_mode)
        view_menu.addAction(toggle_view_mode_action)
        
        help_menu = menubar.addMenu('帮助(&H)')
        
        about_action = QAction('关于(&A)', self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_status_bar(self):
        status_bar = QStatusBar()
        self.setStatusBar(status_bar)
        status_bar.showMessage('就绪')
    
    def _connect_signals(self):
        self.left_panel.note_selected.connect(self._on_note_selected)
        self.left_panel.note_created.connect(self._on_note_created)
        self.left_panel.note_deleted.connect(self._on_note_deleted)
        self.left_panel.tag_selected.connect(self._on_tag_selected)
        self.left_panel.search_performed.connect(self._on_search)
        
        self.center_panel.note_saved.connect(self._on_note_saved)
        self.center_panel.note_link_clicked.connect(self._on_note_link_clicked)
        self.center_panel.note_created_from_link.connect(self._on_note_created_from_link)
        
        self.right_panel.tag_selected.connect(self._on_tag_selected)
        self.right_panel.link_clicked.connect(self._on_note_link_clicked)
        self.right_panel.note_clicked.connect(self._on_note_link_clicked)
        self.right_panel.tags_updated.connect(self._on_tags_updated)
    
    def _on_note_selected(self, note_id: int):
        if self._current_note_id == note_id:
            return
        
        self._current_note_id = note_id
        self.center_panel.clear_note()
        self.right_panel.clear_note()
        
        note = self.note_service.get_note(note_id)
        if note:
            self.center_panel.load_note(note)
            self.right_panel.load_note(note)
            self.statusBar().showMessage(f'已打开: {note.title}')
        else:
            self._current_note_id = None
            self.statusBar().showMessage('笔记不存在或已删除')
    
    def _on_note_created(self, note_id: int):
        self.statusBar().showMessage('笔记已创建')
    
    def _on_note_deleted(self, note_id: int):
        if self._current_note_id == note_id:
            self._current_note_id = None
            self.center_panel.clear_note()
            self.right_panel.clear_note()
        self.statusBar().showMessage('笔记已删除')
    
    def _on_tag_selected(self, tag_name: str):
        self.statusBar().showMessage(f'筛选标签: {tag_name}')
    
    def _on_search(self, query: str):
        if query:
            self.statusBar().showMessage(f'搜索: {query}')
        else:
            self.statusBar().showMessage('就绪')
    
    def _on_note_saved(self, note_id: int):
        self.left_panel.refresh_all()
        self.right_panel.refresh()
        self.left_panel.select_note_by_id(note_id)
        self.statusBar().showMessage('已保存')
    
    def _on_note_link_clicked(self, note_id: int):
        self._on_note_selected(note_id)
        self.left_panel.select_note_by_id(note_id)
    
    def _on_note_created_from_link(self, title: str):
        note = self.center_panel.create_note_from_link(title)
        if note:
            self._current_note_id = note.id
            self.right_panel.load_note(note)
            self.left_panel.refresh_all()
            self.left_panel.select_note_by_id(note.id)
            self.statusBar().showMessage(f'已创建笔记: {title}')
    
    def _on_tags_updated(self):
        self.left_panel.refresh_all()
    
    def _create_new_note(self):
        self.left_panel._create_new_note()
    
    def _save_current_note(self):
        self.center_panel._save_current_note()
    
    def _delete_current_note(self):
        if not self._current_note_id:
            QMessageBox.information(self, '提示', '请先选择要删除的笔记')
            return
        
        note = self.note_service.db_ops.get_note_by_id(self._current_note_id)
        if not note:
            return
        
        reply = QMessageBox.question(
            self, '确认删除',
            f'确定要删除笔记 "{note.title}" 吗？\n此操作不可恢复。',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.note_service.delete_note(self._current_note_id)
            self._current_note_id = None
            self.center_panel.clear_note()
            self.right_panel.clear_note()
            self.left_panel.refresh_all()
            self.statusBar().showMessage('笔记已删除')
    
    def _toggle_current_favorite(self):
        if not self._current_note_id:
            QMessageBox.information(self, '提示', '请先选择一个笔记')
            return
        
        note = self.note_service.db_ops.get_note_by_id(self._current_note_id)
        if note:
            self.note_service.update_note(note, is_favorite=not note.is_favorite)
            self.left_panel.refresh_all()
            self.center_panel._update_favorite_button()
            self.statusBar().showMessage('已更新收藏状态')
    
    def _toggle_view_mode(self):
        self.center_panel._toggle_view_mode()
    
    def _show_about(self):
        QMessageBox.about(
            self,
            '关于',
            '<h2>本地知识库</h2>'
            '<p>一款轻量级的本地知识管理软件</p>'
            '<p><b>功能特点:</b></p>'
            '<ul>'
            '<li>Markdown 编辑与实时预览</li>'
            '<li>双向链接支持</li>'
            '<li>标签分类管理</li>'
            '<li>收藏和最近编辑</li>'
            '<li>本地 SQLite 数据存储</li>'
            '</ul>'
            '<p>版本 1.0.0</p>'
        )
    
    def closeEvent(self, event):
        current_note = self.center_panel.get_current_note()
        if current_note:
            editor_content = self.center_panel.editor.toPlainText()
            editor_title = self.center_panel.title_edit.text().strip()
            
            if editor_content != current_note.content or editor_title != current_note.title:
                reply = QMessageBox.question(
                    self,
                    '未保存的更改',
                    '当前笔记有未保存的更改，是否保存？',
                    QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
                    QMessageBox.Save
                )
                
                if reply == QMessageBox.Save:
                    try:
                        self.note_service.update_note(
                            current_note,
                            title=editor_title,
                            content=editor_content
                        )
                    except ValueError as e:
                        QMessageBox.warning(self, '保存失败', str(e))
                        event.ignore()
                        return
                elif reply == QMessageBox.Cancel:
                    event.ignore()
                    return
        
        event.accept()
    
    def showEvent(self, event):
        super().showEvent(event)
        self.left_panel.refresh_all()
    
    def _import_markdown(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            '导入 Markdown 文件',
            '',
            'Markdown 文件 (*.md);;所有文件 (*.*)'
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            file_name = os.path.basename(file_path)
            title = os.path.splitext(file_name)[0]
            
            existing_note = self.note_service.db_ops.get_note_by_title(title)
            if existing_note:
                reply = QMessageBox.question(
                    self,
                    '笔记已存在',
                    f'已存在标题为 "{title}" 的笔记。\n\n是否覆盖现有笔记？',
                    QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                    QMessageBox.Cancel
                )
                
                if reply == QMessageBox.Cancel:
                    return
                elif reply == QMessageBox.Yes:
                    self.note_service.update_note(existing_note, content=content)
                    self._on_note_selected(existing_note.id)
                    self.left_panel.select_note_by_id(existing_note.id)
                    QMessageBox.information(self, '导入成功', f'笔记 "{title}" 已成功更新。')
                    return
            
            note = self.note_service.create_note(title, content)
            self._on_note_selected(note.id)
            self.left_panel.select_note_by_id(note.id)
            QMessageBox.information(self, '导入成功', f'笔记 "{title}" 已成功导入。')
            
        except Exception as e:
            QMessageBox.warning(self, '导入失败', f'导入文件时发生错误：\n{str(e)}')
    
    def _export_current_note(self):
        if not self._current_note_id:
            QMessageBox.information(self, '提示', '请先选择要导出的笔记')
            return
        
        note = self.note_service.get_note(self._current_note_id)
        if not note:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            '导出笔记',
            f'{note.title}.md',
            'Markdown 文件 (*.md);;所有文件 (*.*)'
        )
        
        if not file_path:
            return
        
        try:
            editor_content = self.center_panel.editor.toPlainText()
            editor_title = self.center_panel.title_edit.text().strip()
            
            if editor_content != note.content or editor_title != note.title:
                reply = QMessageBox.question(
                    self,
                    '未保存的更改',
                    '当前笔记有未保存的更改。\n\n是否保存后再导出？',
                    QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                    QMessageBox.Yes
                )
                
                if reply == QMessageBox.Cancel:
                    return
                elif reply == QMessageBox.Yes:
                    try:
                        self.note_service.update_note(
                            note,
                            title=editor_title,
                            content=editor_content
                        )
                    except ValueError as e:
                        QMessageBox.warning(self, '保存失败', str(e))
                        return
            
            export_content = f'# {note.title}\n\n{note.content}'
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(export_content)
            
            QMessageBox.information(self, '导出成功', f'笔记已成功导出到：\n{file_path}')
            
        except Exception as e:
            QMessageBox.warning(self, '导出失败', f'导出文件时发生错误：\n{str(e)}')
    
    def _export_all_notes(self):
        folder_path = QFileDialog.getExistingDirectory(
            self,
            '选择导出目录',
            ''
        )
        
        if not folder_path:
            return
        
        try:
            notes = self.note_service.get_all_notes()
            
            if not notes:
                QMessageBox.information(self, '提示', '没有可导出的笔记')
                return
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            export_folder = os.path.join(folder_path, f'knowledge_export_{timestamp}')
            os.makedirs(export_folder, exist_ok=True)
            
            exported_count = 0
            for note in notes:
                safe_title = "".join(c for c in note.title if c.isalnum() or c in (' ', '-', '_', '.')).strip()
                if not safe_title:
                    safe_title = f'note_{note.id}'
                
                file_path = os.path.join(export_folder, f'{safe_title}.md')
                
                counter = 1
                while os.path.exists(file_path):
                    file_path = os.path.join(export_folder, f'{safe_title}_{counter}.md')
                    counter += 1
                
                export_content = f'# {note.title}\n\n{note.content}'
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(export_content)
                
                exported_count += 1
            
            QMessageBox.information(
                self,
                '导出成功',
                f'已成功导出 {exported_count} 个笔记到：\n{export_folder}'
            )
            
        except Exception as e:
            QMessageBox.warning(self, '导出失败', f'导出文件时发生错误：\n{str(e)}')
