def get_stylesheet() -> str:
    return '''
    * {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
        font-size: 13px;
    }
    
    QMainWindow {
        background-color: #1a1a1a;
    }
    
    QWidget {
        background-color: #1e1e1e;
        color: #d4d4d4;
    }
    
    QMenuBar {
        background-color: #252525;
        border-bottom: 1px solid #333;
        padding: 2px;
    }
    
    QMenuBar::item {
        background-color: transparent;
        padding: 4px 12px;
        border-radius: 4px;
    }
    
    QMenuBar::item:selected {
        background-color: #3a3a3a;
    }
    
    QMenu {
        background-color: #252525;
        border: 1px solid #333;
        border-radius: 6px;
        padding: 4px;
    }
    
    QMenu::item {
        padding: 6px 24px 6px 28px;
        border-radius: 4px;
    }
    
    QMenu::item:selected {
        background-color: #3a3a3a;
    }
    
    QMenu::separator {
        height: 1px;
        background-color: #333;
        margin: 4px 8px;
    }
    
    QSplitter::handle {
        background-color: #333;
    }
    
    QSplitter::handle:horizontal {
        width: 1px;
    }
    
    QSplitter::handle:vertical {
        height: 1px;
    }
    
    QTabWidget::pane {
        border: none;
        background-color: #1e1e1e;
    }
    
    QTabBar::tab {
        background-color: #252525;
        border: 1px solid #333;
        border-bottom: none;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        padding: 8px 16px;
        margin-right: 2px;
    }
    
    QTabBar::tab:selected {
        background-color: #1e1e1e;
        border-bottom: 1px solid #1e1e1e;
    }
    
    QTabBar::tab:hover:!selected {
        background-color: #2d2d2d;
    }
    
    QLineEdit {
        background-color: #252525;
        border: 1px solid #333;
        border-radius: 6px;
        padding: 8px 12px;
        selection-background-color: #264f78;
    }
    
    QLineEdit:focus {
        border-color: #0078d4;
    }
    
    QTextEdit, QPlainTextEdit {
        background-color: #1e1e1e;
        border: none;
        selection-background-color: #264f78;
        font-family: 'Consolas', 'Fira Code', monospace;
        font-size: 14px;
        line-height: 1.6;
    }
    
    QTextEdit:focus, QPlainTextEdit:focus {
        border: none;
    }
    
    QListWidget {
        background-color: #1e1e1e;
        border: none;
        outline: none;
    }
    
    QListWidget::item {
        padding: 8px 12px;
        border-radius: 4px;
        margin: 2px 4px;
    }
    
    QListWidget::item:selected {
        background-color: #264f78;
        color: #ffffff;
    }
    
    QListWidget::item:hover:!selected {
        background-color: #2a2d2e;
    }
    
    QPushButton {
        background-color: #252525;
        border: 1px solid #333;
        border-radius: 6px;
        padding: 8px 16px;
        min-width: 80px;
    }
    
    QPushButton:hover {
        background-color: #2d2d2d;
        border-color: #444;
    }
    
    QPushButton:pressed {
        background-color: #333;
    }
    
    QPushButton:checked {
        background-color: #0078d4;
        border-color: #0078d4;
        color: white;
    }
    
    QToolButton {
        background-color: transparent;
        border: none;
        border-radius: 4px;
        padding: 6px;
    }
    
    QToolButton:hover {
        background-color: #2a2d2e;
    }
    
    QToolButton:pressed {
        background-color: #333;
    }
    
    QToolButton:checked {
        background-color: #264f78;
    }
    
    QScrollBar:vertical {
        background-color: #1e1e1e;
        width: 10px;
        border-radius: 5px;
    }
    
    QScrollBar::handle:vertical {
        background-color: #424242;
        border-radius: 5px;
        min-height: 30px;
    }
    
    QScrollBar::handle:vertical:hover {
        background-color: #555;
    }
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
        background-color: transparent;
    }
    
    QScrollBar:horizontal {
        background-color: #1e1e1e;
        height: 10px;
        border-radius: 5px;
    }
    
    QScrollBar::handle:horizontal {
        background-color: #424242;
        border-radius: 5px;
        min-width: 30px;
    }
    
    QScrollBar::handle:horizontal:hover {
        background-color: #555;
    }
    
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }
    
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
        background-color: transparent;
    }
    
    QGroupBox {
        border: 1px solid #333;
        border-radius: 6px;
        margin-top: 12px;
        padding-top: 12px;
        font-weight: 600;
    }
    
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 12px;
        padding: 0 6px;
        color: #888;
    }
    
    QLabel {
        color: #d4d4d4;
        background-color: transparent;
    }
    
    QStatusBar {
        background-color: #252525;
        border-top: 1px solid #333;
    }
    
    QStatusBar::item {
        border: none;
    }
    
    QComboBox {
        background-color: #252525;
        border: 1px solid #333;
        border-radius: 6px;
        padding: 6px 12px;
        min-width: 100px;
    }
    
    QComboBox:hover {
        border-color: #444;
    }
    
    QComboBox::drop-down {
        border: none;
        width: 24px;
    }
    
    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 5px solid #888;
        margin-right: 8px;
    }
    
    QComboBox QAbstractItemView {
        background-color: #252525;
        border: 1px solid #333;
        border-radius: 6px;
        selection-background-color: #264f78;
    }
    
    QMessageBox {
        background-color: #1e1e1e;
    }
    
    QMessageBox QLabel {
        color: #d4d4d4;
    }
    
    QInputDialog {
        background-color: #1e1e1e;
    }
    
    QHeaderView::section {
        background-color: #252525;
        color: #d4d4d4;
        padding: 8px;
        border: none;
        border-bottom: 1px solid #333;
    }
    
    QTableView {
        background-color: #1e1e1e;
        border: 1px solid #333;
        gridline-color: #333;
        selection-background-color: #264f78;
    }
    
    QTableView::item:hover {
        background-color: #2a2d2e;
    }
    
    QToolBar {
        background-color: #252525;
        border-bottom: 1px solid #333;
        padding: 4px;
        spacing: 4px;
    }
    
    QToolBar::separator {
        background-color: #333;
        width: 1px;
        margin: 0 8px;
    }
    
    QDockWidget {
        background-color: #1e1e1e;
        border: 1px solid #333;
        titlebar-close-icon: none;
    }
    
    QDockWidget::title {
        background-color: #252525;
        padding: 8px;
        border-bottom: 1px solid #333;
    }
    
    QCheckBox {
        spacing: 8px;
    }
    
    QCheckBox::indicator {
        width: 16px;
        height: 16px;
        border: 1px solid #333;
        border-radius: 3px;
        background-color: #252525;
    }
    
    QCheckBox::indicator:checked {
        background-color: #0078d4;
        border-color: #0078d4;
    }
    
    QRadioButton {
        spacing: 8px;
    }
    
    QRadioButton::indicator {
        width: 16px;
        height: 16px;
        border: 1px solid #333;
        border-radius: 8px;
        background-color: #252525;
    }
    
    QRadioButton::indicator:checked {
        background-color: #0078d4;
        border-color: #0078d4;
    }
    
    QProgressBar {
        border: 1px solid #333;
        border-radius: 4px;
        text-align: center;
        background-color: #252525;
    }
    
    QProgressBar::chunk {
        background-color: #0078d4;
        border-radius: 3px;
    }
    
    QSlider::groove:horizontal {
        height: 4px;
        background-color: #333;
        border-radius: 2px;
    }
    
    QSlider::handle:horizontal {
        background-color: #0078d4;
        width: 14px;
        height: 14px;
        border-radius: 7px;
        margin: -5px 0;
    }
    
    QSlider::add-page:horizontal {
        background-color: #333;
    }
    
    QSlider::sub-page:horizontal {
        background-color: #0078d4;
    }
    '''


def get_note_list_item_style() -> str:
    return '''
    QWidget {
        background-color: transparent;
    }
    
    QLabel#titleLabel {
        font-size: 14px;
        font-weight: 600;
        color: #e0e0e0;
    }
    
    QLabel#metaLabel {
        font-size: 11px;
        color: #888;
    }
    
    QLabel#previewLabel {
        font-size: 12px;
        color: #aaa;
    }
    '''
