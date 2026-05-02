class ThemeColors:
    BG_PRIMARY = '#fafafa'
    BG_SECONDARY = '#f5f5f5'
    BG_TERTIARY = '#f0f0f0'
    BG_HOVER = '#e8e8e8'
    BG_ACTIVE = '#e0e0e0'
    
    TEXT_PRIMARY = '#1a1a2e'
    TEXT_SECONDARY = '#4a4a5e'
    TEXT_MUTED = '#8a8a9e'
    TEXT_ACCENT = '#2563eb'
    
    ACCENT_PRIMARY = '#2563eb'
    ACCENT_SECONDARY = '#059669'
    ACCENT_WARNING = '#d97706'
    ACCENT_ERROR = '#dc2626'
    ACCENT_ORANGE = '#ea580c'
    ACCENT_PURPLE = '#7c3aed'
    ACCENT_TEAL = '#0d9488'
    
    BORDER_SUBTLE = '#e5e7eb'
    BORDER_MEDIUM = '#d1d5db'
    BORDER_STRONG = '#9ca3af'
    
    OVERLAY = 'rgba(0, 0, 0, 0.5)'
    SHADOW = 'rgba(0, 0, 0, 0.1)'
    CARD_SHADOW = 'rgba(0, 0, 0, 0.05)'
    HOVER_SHADOW = 'rgba(0, 0, 0, 0.1)'


class ThemeSpacing:
    XS = '2px'
    SM = '4px'
    MD = '8px'
    LG = '12px'
    XL = '16px'
    XXL = '24px'
    XXXL = '32px'


class ThemeRadius:
    SM = '4px'
    MD = '6px'
    LG = '8px'
    XL = '12px'
    FULL = '9999px'


class ThemeFont:
    FAMILY = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, 'Helvetica Neue', Arial, sans-serif"
    MONO_FAMILY = "'JetBrains Mono', 'Fira Code', 'Consolas', monospace"
    
    SIZE_XS = '11px'
    SIZE_SM = '12px'
    SIZE_MD = '13px'
    SIZE_LG = '14px'
    SIZE_XL = '16px'
    SIZE_2XL = '18px'
    SIZE_3XL = '24px'
    
    WEIGHT_NORMAL = '400'
    WEIGHT_MEDIUM = '500'
    WEIGHT_SEMIBOLD = '600'
    WEIGHT_BOLD = '700'


def get_stylesheet() -> str:
    c = ThemeColors
    s = ThemeSpacing
    r = ThemeRadius
    f = ThemeFont
    
    return f'''
    * {{
        font-family: {f.FAMILY};
        font-size: {f.SIZE_MD};
        color: {c.TEXT_PRIMARY};
        outline: none;
    }}
    
    QMainWindow {{
        background-color: {c.BG_PRIMARY};
    }}
    
    QWidget {{
        background-color: transparent;
        color: {c.TEXT_PRIMARY};
    }}
    
    QMenuBar {{
        background-color: {c.BG_PRIMARY};
        border-bottom: 1px solid {c.BORDER_SUBTLE};
        padding: {s.SM} {s.MD};
    }}
    
    QMenuBar::item {{
        background-color: transparent;
        padding: {s.SM} {s.LG};
        border-radius: {r.MD};
        font-size: {f.SIZE_SM};
        color: {c.TEXT_SECONDARY};
    }}
    
    QMenuBar::item:selected {{
        background-color: {c.BG_HOVER};
        color: {c.TEXT_PRIMARY};
    }}
    
    QMenu {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        padding: {s.SM};
    }}
    
    QMenu::item {{
        padding: {s.MD} {s.XL} {s.MD} {s.XXXL};
        border-radius: {r.MD};
        font-size: {f.SIZE_SM};
        color: {c.TEXT_SECONDARY};
        min-height: 16px;
    }}
    
    QMenu::item:selected {{
        background-color: {c.BG_HOVER};
        color: {c.TEXT_PRIMARY};
    }}
    
    QMenu::separator {{
        height: 1px;
        background-color: {c.BORDER_SUBTLE};
        margin: {s.SM} {s.LG};
    }}
    
    QSplitter::handle {{
        background-color: {c.BORDER_SUBTLE};
    }}
    
    QSplitter::handle:horizontal {{
        width: 1px;
    }}
    
    QSplitter::handle:vertical {{
        height: 1px;
    }}
    
    QSplitter::handle:hover {{
        background-color: {c.ACCENT_PRIMARY};
    }}
    
    QTabWidget::pane {{
        border: none;
        background-color: {c.BG_PRIMARY};
    }}
    
    QTabBar::tab {{
        background-color: transparent;
        border: none;
        border-bottom: 2px solid transparent;
        padding: {s.MD} {s.LG};
        margin-right: {s.XS};
        color: {c.TEXT_MUTED};
        font-size: {f.SIZE_SM};
        font-weight: {f.WEIGHT_MEDIUM};
    }}
    
    QTabBar::tab:selected {{
        color: {c.TEXT_PRIMARY};
        border-bottom: 2px solid {c.ACCENT_PRIMARY};
        background-color: transparent;
    }}
    
    QTabBar::tab:hover:!selected {{
        color: {c.TEXT_SECONDARY};
    }}
    
    QLineEdit {{
        background-color: {c.BG_SECONDARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        padding: {s.LG} {s.XL};
        color: {c.TEXT_PRIMARY};
        font-size: {f.SIZE_LG};
        selection-background-color: {c.ACCENT_PRIMARY};
        selection-color: {c.BG_PRIMARY};
        transition: all 0.2s ease;
    }}
    
    QLineEdit:hover {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_MEDIUM};
    }}
    
    QLineEdit:focus {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.ACCENT_PRIMARY};
    }}
    
    QLineEdit::placeholder {{
        color: {c.TEXT_MUTED};
    }}
    
    QTextEdit, QPlainTextEdit, QTextBrowser {{
        background-color: {c.BG_PRIMARY};
        border: none;
        selection-background-color: {c.ACCENT_PRIMARY};
        selection-color: {c.BG_PRIMARY};
        font-family: {f.MONO_FAMILY};
        font-size: {f.SIZE_LG};
        line-height: 1.8;
        padding: {s.XXL};
    }}
    
    QTextEdit:focus, QPlainTextEdit:focus, QTextBrowser:focus {{
        border: none;
    }}
    
    QTextBrowser {{
        font-family: {f.FAMILY};
    }}
    
    QListWidget {{
        background-color: transparent;
        border: none;
        outline: none;
        padding: {s.MD};
    }}
    
    QListWidget::item {{
        background-color: transparent;
        border-radius: {r.LG};
        margin: {s.SM} 0;
        padding: 0;
        border: 1px solid transparent;
    }}
    
    QListWidget::item:selected {{
        background-color: {c.BG_HOVER};
        border: 1px solid {c.ACCENT_PRIMARY};
    }}
    
    QListWidget::item:hover:!selected {{
        background-color: {c.BG_SECONDARY};
        border: 1px solid {c.BORDER_SUBTLE};
    }}
    
    QPushButton {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        padding: {s.MD} {s.XL};
        min-width: 60px;
        color: {c.TEXT_SECONDARY};
        font-size: {f.SIZE_SM};
        font-weight: {f.WEIGHT_MEDIUM};
        transition: all 0.2s ease;
    }}
    
    QPushButton:hover {{
        background-color: {c.BG_HOVER};
        border-color: {c.BORDER_MEDIUM};
        color: {c.TEXT_PRIMARY};
    }}
    
    QPushButton:pressed {{
        background-color: {c.BG_ACTIVE};
    }}
    
    QPushButton:checked {{
        background-color: {c.ACCENT_PRIMARY};
        border-color: {c.ACCENT_PRIMARY};
        color: {c.BG_PRIMARY};
    }}
    
    QPushButton[class="primary"] {{
        background-color: {c.ACCENT_PRIMARY};
        border-color: {c.ACCENT_PRIMARY};
        color: {c.BG_PRIMARY};
        font-weight: {f.WEIGHT_SEMIBOLD};
    }}
    
    QPushButton[class="primary"]:hover {{
        background-color: {c.ACCENT_SECONDARY};
        border-color: {c.ACCENT_SECONDARY};
    }}
    
    QPushButton[class="danger"] {{
        background-color: {c.ACCENT_ERROR};
        border-color: {c.ACCENT_ERROR};
        color: {c.BG_PRIMARY};
    }}
    
    QPushButton[class="danger"]:hover {{
        background-color: #ef4444;
        border-color: #ef4444;
    }}
    
    QPushButton[class="ghost"] {{
        background-color: transparent;
        border: 1px solid transparent;
        color: {c.TEXT_SECONDARY};
    }}
    
    QPushButton[class="ghost"]:hover {{
        background-color: {c.BG_HOVER};
        color: {c.TEXT_PRIMARY};
    }}
    
    QToolButton {{
        background-color: transparent;
        border: none;
        border-radius: {r.MD};
        padding: {s.SM};
        color: {c.TEXT_SECONDARY};
    }}
    
    QToolButton:hover {{
        background-color: {c.BG_HOVER};
        color: {c.TEXT_PRIMARY};
    }}
    
    QToolButton:pressed {{
        background-color: {c.BG_ACTIVE};
    }}
    
    QToolButton:checked {{
        background-color: {c.BG_HOVER};
        color: {c.ACCENT_PRIMARY};
    }}
    
    QScrollBar:vertical {{
        background-color: transparent;
        width: 6px;
        margin: {s.SM};
    }}
    
    QScrollBar::handle:vertical {{
        background-color: {c.BORDER_MEDIUM};
        border-radius: 3px;
        min-height: 40px;
    }}
    
    QScrollBar::handle:vertical:hover {{
        background-color: {c.BORDER_STRONG};
    }}
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background-color: transparent;
    }}
    
    QScrollBar:horizontal {{
        background-color: transparent;
        height: 6px;
        margin: {s.SM};
    }}
    
    QScrollBar::handle:horizontal {{
        background-color: {c.BORDER_MEDIUM};
        border-radius: 3px;
        min-width: 40px;
    }}
    
    QScrollBar::handle:horizontal:hover {{
        background-color: {c.BORDER_STRONG};
    }}
    
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}
    
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
        background-color: transparent;
    }}
    
    QLabel {{
        color: {c.TEXT_PRIMARY};
        background-color: transparent;
    }}
    
    QStatusBar {{
        background-color: {c.BG_PRIMARY};
        border-top: 1px solid {c.BORDER_SUBTLE};
        padding: {s.SM} {s.LG};
    }}
    
    QStatusBar::item {{
        border: none;
        padding: 0 {s.MD};
    }}
    
    QComboBox {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        padding: {s.MD} {s.LG};
        min-width: 100px;
        color: {c.TEXT_SECONDARY};
        font-size: {f.SIZE_SM};
    }}
    
    QComboBox:hover {{
        border-color: {c.BORDER_MEDIUM};
        color: {c.TEXT_PRIMARY};
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 20px;
    }}
    
    QComboBox::down-arrow {{
        image: none;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-top: 4px solid {c.TEXT_MUTED};
        margin-right: {s.SM};
    }}
    
    QComboBox QAbstractItemView {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        selection-background-color: {c.BG_HOVER};
        selection-color: {c.TEXT_PRIMARY};
        padding: {s.SM};
    }}
    
    QComboBox QAbstractItemView::item {{
        padding: {s.MD} {s.LG};
        border-radius: {r.MD};
        min-height: 16px;
    }}
    
    QMessageBox {{
        background-color: {c.BG_PRIMARY};
    }}
    
    QMessageBox QLabel {{
        color: {c.TEXT_PRIMARY};
        font-size: {f.SIZE_LG};
    }}
    
    QMessageBox QPushButton {{
        min-width: 80px;
    }}
    
    QInputDialog {{
        background-color: {c.BG_PRIMARY};
    }}
    
    QGroupBox {{
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        margin-top: {s.XL};
        padding-top: {s.XXL};
        background-color: {c.BG_SECONDARY};
    }}
    
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: {s.LG};
        padding: 0 {s.SM};
        color: {c.TEXT_MUTED};
        font-size: {f.SIZE_SM};
        font-weight: {f.WEIGHT_SEMIBOLD};
        background-color: {c.BG_SECONDARY};
    }}
    
    QCheckBox {{
        spacing: {s.MD};
        color: {c.TEXT_SECONDARY};
    }}
    
    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border: 2px solid {c.BORDER_MEDIUM};
        border-radius: {r.MD};
        background-color: transparent;
    }}
    
    QCheckBox::indicator:hover {{
        border-color: {c.ACCENT_PRIMARY};
    }}
    
    QCheckBox::indicator:checked {{
        background-color: {c.ACCENT_PRIMARY};
        border-color: {c.ACCENT_PRIMARY};
    }}
    
    QCheckBox::indicator:checked:hover {{
        background-color: {c.ACCENT_SECONDARY};
        border-color: {c.ACCENT_SECONDARY};
    }}
    
    QRadioButton {{
        spacing: {s.MD};
        color: {c.TEXT_SECONDARY};
    }}
    
    QRadioButton::indicator {{
        width: 18px;
        height: 18px;
        border: 2px solid {c.BORDER_MEDIUM};
        border-radius: {r.FULL};
        background-color: transparent;
    }}
    
    QRadioButton::indicator:hover {{
        border-color: {c.ACCENT_PRIMARY};
    }}
    
    QRadioButton::indicator:checked {{
        background-color: {c.ACCENT_PRIMARY};
        border-color: {c.ACCENT_PRIMARY};
    }}
    
    QFrame[class="card"] {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.XL};
    }}
    
    QFrame[class="card"]:hover {{
        border-color: {c.BORDER_MEDIUM};
        background-color: {c.BG_SECONDARY};
    }}
    
    QFrame[class="card"][selected="true"] {{
        background-color: {c.BG_SECONDARY};
        border-color: {c.ACCENT_PRIMARY};
    }}
    
    QFrame[class="divider"] {{
        background-color: {c.BORDER_SUBTLE};
        border: none;
    }}
    
    QFrame[class="divider-vertical"] {{
        background-color: {c.BORDER_SUBTLE};
        border: none;
    }}
    '''


def get_modal_stylesheet() -> str:
    c = ThemeColors
    s = ThemeSpacing
    r = ThemeRadius
    f = ThemeFont
    
    return f'''
    QDialog {{
        background-color: {c.BG_PRIMARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.XL};
    }}
    
    QLabel#modalTitle {{
        font-size: {f.SIZE_XL};
        font-weight: {f.WEIGHT_SEMIBOLD};
        color: {c.TEXT_PRIMARY};
    }}
    
    QLabel#modalDescription {{
        font-size: {f.SIZE_SM};
        color: {c.TEXT_MUTED};
    }}
    
    QLineEdit#modalInput {{
        background-color: {c.BG_SECONDARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        padding: {s.LG} {s.XL};
        font-size: {f.SIZE_LG};
        min-height: 24px;
    }}
    
    QLineEdit#modalInput:focus {{
        border-color: {c.ACCENT_PRIMARY};
        background-color: {c.BG_PRIMARY};
    }}
    
    QPushButton#modalPrimary {{
        background-color: {c.ACCENT_PRIMARY};
        border: none;
        border-radius: {r.LG};
        padding: {s.MD} {s.XL};
        min-width: 80px;
        font-weight: {f.WEIGHT_SEMIBOLD};
        color: white;
    }}
    
    QPushButton#modalPrimary:hover {{
        background-color: {c.ACCENT_SECONDARY};
    }}
    
    QPushButton#modalSecondary {{
        background-color: {c.BG_SECONDARY};
        border: 1px solid {c.BORDER_SUBTLE};
        border-radius: {r.LG};
        padding: {s.MD} {s.XL};
        min-width: 80px;
        font-weight: {f.WEIGHT_MEDIUM};
        color: {c.TEXT_SECONDARY};
    }}
    
    QPushButton#modalSecondary:hover {{
        background-color: {c.BG_HOVER};
        color: {c.TEXT_PRIMARY};
    }}
    
    QPushButton#modalDanger {{
        background-color: {c.ACCENT_ERROR};
        border: none;
        border-radius: {r.LG};
        padding: {s.MD} {s.XL};
        min-width: 80px;
        font-weight: {f.WEIGHT_SEMIBOLD};
        color: white;
    }}
    
    QPushButton#modalDanger:hover {{
        background-color: #ef4444;
    }}
    '''


def get_theme_colors() -> ThemeColors:
    return ThemeColors()


def get_theme_spacing() -> ThemeSpacing:
    return ThemeSpacing()


def get_theme_radius() -> ThemeRadius:
    return ThemeRadius()


def get_theme_font() -> ThemeFont:
    return ThemeFont()
