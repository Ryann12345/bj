from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QApplication
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QCursor
from .styles import ThemeColors, ThemeSpacing, ThemeRadius, ThemeFont, get_modal_stylesheet


class BaseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setModal(True)
        self.setMinimumWidth(400)
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet(get_modal_stylesheet())
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        self.container = QFrame()
        self.container.setObjectName('dialogContainer')
        self.container.setMinimumWidth(360)
        self.container.setStyleSheet(f'''
            #dialogContainer {{
                background-color: {ThemeColors.BG_SECONDARY};
                border: 1px solid {ThemeColors.BORDER_MEDIUM};
                border-radius: {ThemeRadius.XL};
            }}
        ''')
        
        self.content_layout = QVBoxLayout(self.container)
        self.content_layout.setContentsMargins(24, 24, 24, 24)
        self.content_layout.setSpacing(16)
        
        main_layout.addWidget(self.container)
    
    def center_on_parent(self):
        if self.parent():
            parent_geometry = self.parent().geometry()
            self_geometry = self.geometry()
            x = parent_geometry.center().x() - self_geometry.width() // 2
            y = parent_geometry.center().y() - self_geometry.height() // 2
            self.move(x, y)
    
    def showEvent(self, event):
        super().showEvent(event)
        self.center_on_parent()


class NewNoteDialog(BaseDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(420)
        self._setup_content()
    
    def _setup_content(self):
        title_label = QLabel('新建笔记')
        title_label.setObjectName('modalTitle')
        title_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XL};
            font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            color: {ThemeColors.TEXT_PRIMARY};
        ''')
        self.content_layout.addWidget(title_label)
        
        desc_label = QLabel('为您的新笔记输入一个标题')
        desc_label.setObjectName('modalDescription')
        desc_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        self.content_layout.addWidget(desc_label)
        
        self.title_input = QLineEdit()
        self.title_input.setObjectName('modalInput')
        self.title_input.setPlaceholderText('输入笔记标题...')
        self.title_input.setStyleSheet(f'''
            QLineEdit {{
                background-color: {ThemeColors.BG_TERTIARY};
                border: 1px solid {ThemeColors.BORDER_SUBTLE};
                border-radius: {ThemeRadius.LG};
                padding: 12px 16px;
                font-size: {ThemeFont.SIZE_LG};
                min-height: 20px;
            }}
            QLineEdit:focus {{
                border-color: {ThemeColors.ACCENT_PRIMARY};
                background-color: {ThemeColors.BG_SECONDARY};
            }}
        ''')
        self.title_input.returnPressed.connect(self._on_accept)
        self.content_layout.addWidget(self.title_input)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f'background-color: {ThemeColors.BORDER_SUBTLE};')
        separator.setFixedHeight(1)
        self.content_layout.addWidget(separator)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton('取消')
        self.cancel_btn.setObjectName('modalSecondary')
        self.cancel_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.BG_HOVER};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 10px 20px;
                min-width: 80px;
                font-weight: {ThemeFont.WEIGHT_MEDIUM};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_SECONDARY};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.BG_ACTIVE};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
        ''')
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.create_btn = QPushButton('创建')
        self.create_btn.setObjectName('modalPrimary')
        self.create_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_PRIMARY};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 10px 20px;
                min-width: 80px;
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.BG_PRIMARY};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_SECONDARY};
            }}
        ''')
        self.create_btn.setCursor(Qt.PointingHandCursor)
        self.create_btn.clicked.connect(self._on_accept)
        button_layout.addWidget(self.create_btn)
        
        self.content_layout.addLayout(button_layout)
    
    def _on_accept(self):
        if self.title_input.text().strip():
            self.accept()
    
    def get_title(self) -> str:
        return self.title_input.text().strip()
    
    def showEvent(self, event):
        super().showEvent(event)
        self.title_input.setFocus()


class EditTitleDialog(BaseDialog):
    def __init__(self, current_title: str, parent=None):
        super().__init__(parent)
        self._current_title = current_title
        self.setMinimumWidth(420)
        self._setup_content()
    
    def _setup_content(self):
        title_label = QLabel('编辑标题')
        title_label.setObjectName('modalTitle')
        title_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_XL};
            font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            color: {ThemeColors.TEXT_PRIMARY};
        ''')
        self.content_layout.addWidget(title_label)
        
        desc_label = QLabel('修改笔记标题')
        desc_label.setObjectName('modalDescription')
        desc_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_SM};
            color: {ThemeColors.TEXT_MUTED};
        ''')
        self.content_layout.addWidget(desc_label)
        
        self.title_input = QLineEdit()
        self.title_input.setObjectName('modalInput')
        self.title_input.setText(self._current_title)
        self.title_input.selectAll()
        self.title_input.setStyleSheet(f'''
            QLineEdit {{
                background-color: {ThemeColors.BG_TERTIARY};
                border: 1px solid {ThemeColors.BORDER_SUBTLE};
                border-radius: {ThemeRadius.LG};
                padding: 12px 16px;
                font-size: {ThemeFont.SIZE_LG};
                min-height: 20px;
            }}
            QLineEdit:focus {{
                border-color: {ThemeColors.ACCENT_PRIMARY};
                background-color: {ThemeColors.BG_SECONDARY};
            }}
        ''')
        self.title_input.returnPressed.connect(self._on_accept)
        self.content_layout.addWidget(self.title_input)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f'background-color: {ThemeColors.BORDER_SUBTLE};')
        separator.setFixedHeight(1)
        self.content_layout.addWidget(separator)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton('取消')
        self.cancel_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.BG_HOVER};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 10px 20px;
                min-width: 80px;
                font-weight: {ThemeFont.WEIGHT_MEDIUM};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_SECONDARY};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.BG_ACTIVE};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
        ''')
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton('保存')
        self.save_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_PRIMARY};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 10px 20px;
                min-width: 80px;
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.BG_PRIMARY};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.ACCENT_SECONDARY};
            }}
        ''')
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.clicked.connect(self._on_accept)
        button_layout.addWidget(self.save_btn)
        
        self.content_layout.addLayout(button_layout)
    
    def _on_accept(self):
        if self.title_input.text().strip():
            self.accept()
    
    def get_title(self) -> str:
        return self.title_input.text().strip()
    
    def showEvent(self, event):
        super().showEvent(event)
        self.title_input.setFocus()


class ConfirmDialog(BaseDialog):
    def __init__(self, message: str, description: str = '', action_text: str = '确认', parent=None):
        super().__init__(parent)
        self._message = message
        self._description = description
        self._action_text = action_text
        self.setMinimumWidth(400)
        self._setup_content()
    
    def _setup_content(self):
        icon_label = QLabel('⚠️')
        icon_label.setStyleSheet('font-size: 32px;')
        icon_label.setAlignment(Qt.AlignCenter)
        self.content_layout.addWidget(icon_label)
        
        message_label = QLabel(self._message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet(f'''
            font-size: {ThemeFont.SIZE_LG};
            font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
            color: {ThemeColors.TEXT_PRIMARY};
        ''')
        message_label.setAlignment(Qt.AlignCenter)
        self.content_layout.addWidget(message_label)
        
        if self._description:
            desc_label = QLabel(self._description)
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet(f'''
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_MUTED};
            ''')
            desc_label.setAlignment(Qt.AlignCenter)
            self.content_layout.addWidget(desc_label)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f'background-color: {ThemeColors.BORDER_SUBTLE};')
        separator.setFixedHeight(1)
        self.content_layout.addWidget(separator)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(8)
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton('取消')
        self.cancel_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.BG_HOVER};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 10px 20px;
                min-width: 80px;
                font-weight: {ThemeFont.WEIGHT_MEDIUM};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.TEXT_SECONDARY};
            }}
            QPushButton:hover {{
                background-color: {ThemeColors.BG_ACTIVE};
                color: {ThemeColors.TEXT_PRIMARY};
            }}
        ''')
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        self.confirm_btn = QPushButton(self._action_text)
        self.confirm_btn.setStyleSheet(f'''
            QPushButton {{
                background-color: {ThemeColors.ACCENT_ERROR};
                border: none;
                border-radius: {ThemeRadius.LG};
                padding: 10px 20px;
                min-width: 80px;
                font-weight: {ThemeFont.WEIGHT_SEMIBOLD};
                font-size: {ThemeFont.SIZE_SM};
                color: {ThemeColors.BG_PRIMARY};
            }}
            QPushButton:hover {{
                background-color: #f5c2e7;
            }}
        ''')
        self.confirm_btn.setCursor(Qt.PointingHandCursor)
        self.confirm_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.confirm_btn)
        
        self.content_layout.addLayout(button_layout)
