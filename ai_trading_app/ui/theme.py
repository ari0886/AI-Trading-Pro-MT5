"""
Dark Theme Styles for AI Trading Application
Professional trading interface with modern aesthetics.
"""

DARK_THEME = """
/* ==================== GLOBAL STYLES ==================== */
QMainWindow, QWidget {
    background-color: #0d1117;
    color: #e6edf3;
    font-family: 'Segoe UI', 'Roboto', sans-serif;
    font-size: 10pt;
}

QLabel {
    color: #e6edf3;
    background-color: transparent;
}

QPushButton {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #30363d;
    border: 1px solid #58a6ff;
}

QPushButton:pressed {
    background-color: #161b22;
}

QPushButton:disabled {
    background-color: #161b22;
    color: #484f58;
    border: 1px solid #21262d;
}

/* Primary Action Button (Green) */
QPushButton#btn_start {
    background-color: #238636;
    border: 1px solid #2ea043;
    color: #ffffff;
}

QPushButton#btn_start:hover {
    background-color: #2ea043;
}

QPushButton#btn_start:disabled {
    background-color: #21262d;
    color: #484f58;
}

/* Stop/Danger Button (Red) */
QPushButton#btn_stop {
    background-color: #da3633;
    border: 1px solid #f85149;
    color: #ffffff;
}

QPushButton#btn_stop:hover {
    background-color: #f85149;
}

/* Accent Button (Blue) */
QPushButton#btn_accent {
    background-color: #1f6feb;
    border: 1px solid #58a6ff;
    color: #ffffff;
}

QPushButton#btn_accent:hover {
    background-color: #58a6ff;
}

/* ==================== GROUP BOXES ==================== */
QGroupBox {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    margin-top: 10px;
    padding: 12px;
    padding-top: 20px;
    font-weight: 600;
}

QGroupBox::title {
    color: #58a6ff;
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    background-color: #161b22;
    border-radius: 4px;
}

/* ==================== LINE EDITS ==================== */
QLineEdit {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 6px 10px;
    selection-background-color: #58a6ff;
}

QLineEdit:focus {
    border: 1px solid #58a6ff;
}

/* ==================== COMBO BOX ==================== */
QComboBox {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 6px 10px;
}

QComboBox:hover {
    border: 1px solid #58a6ff;
}

QComboBox::drop-down {
    border: none;
    width: 25px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #8b949e;
}

QComboBox QAbstractItemView {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    selection-background-color: #1f6feb;
}

/* ==================== TABS ==================== */
QTabWidget::pane {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 4px;
}

QTabBar::tab {
    background-color: #21262d;
    color: #8b949e;
    border: 1px solid #30363d;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: #1f6feb;
    color: #ffffff;
    border: 1px solid #58a6ff;
}

QTabBar::tab:hover:!selected {
    background-color: #30363d;
    color: #e6edf3;
}

/* ==================== TABLE WIDGET ==================== */
QTableWidget {
    background-color: #0d1117;
    alternate-background-color: #161b22;
    color: #e6edf3;
    gridline-color: #21262d;
    border: 1px solid #30363d;
    border-radius: 4px;
}

QTableWidget::item {
    padding: 8px;
}

QTableWidget::item:selected {
    background-color: #1f6feb;
    color: #ffffff;
}

QHeaderView::section {
    background-color: #21262d;
    color: #e6edf3;
    border: none;
    border-bottom: 2px solid #30363d;
    padding: 8px;
    font-weight: 600;
}

/* ==================== TEXT EDIT / LOG ==================== */
QTextEdit, QPlainTextEdit {
    background-color: #0d1117;
    color: #e6edf3;
    border: 1px solid #30363d;
    border-radius: 4px;
    selection-background-color: #58a6ff;
}

QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #58a6ff;
}

/* ==================== SCROLL BAR ==================== */
QScrollBar:vertical {
    background-color: #161b22;
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background-color: #30363d;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #484f58;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #161b22;
    height: 12px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal {
    background-color: #30363d;
    border-radius: 6px;
    min-width: 30px;
}

/* ==================== PROGRESS BAR ==================== */
QProgressBar {
    background-color: #21262d;
    border: none;
    border-radius: 4px;
    height: 20px;
    text-align: center;
    color: #ffffff;
}

QProgressBar::chunk {
    background-color: #238636;
    border-radius: 4px;
}

/* ==================== SLIDER ==================== */
QSlider::groove:horizontal {
    border: 1px solid #30363d;
    height: 6px;
    background-color: #21262d;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background-color: #58a6ff;
    border: none;
    width: 18px;
    margin: -6px 0;
    border-radius: 9px;
}

QSlider::sub-page:horizontal {
    background-color: #1f6feb;
    border-radius: 3px;
}

/* ==================== MENU ==================== */
QMenuBar {
    background-color: #161b22;
    color: #e6edf3;
    border-bottom: 1px solid #30363d;
}

QMenuBar::item:selected {
    background-color: #21262d;
}

QMenu {
    background-color: #161b22;
    color: #e6edf3;
    border: 1px solid #30363d;
}

QMenu::item:selected {
    background-color: #1f6feb;
}

/* ==================== STATUS BAR ==================== */
QStatusBar {
    background-color: #161b22;
    color: #8b949e;
    border-top: 1px solid #30363d;
}

QStatusBar::item {
    border: none;
}

/* ==================== TOOL TIP ==================== */
QToolTip {
    background-color: #21262d;
    color: #e6edf3;
    border: 1px solid #30363d;
    padding: 4px;
    border-radius: 4px;
}

/* ==================== SPLITTER ==================== */
QSplitter::handle {
    background-color: #30363d;
}

QSplitter::handle:horizontal {
    width: 2px;
}

QSplitter::handle:vertical {
    height: 2px;
}

/* ==================== DIALOG ==================== */
QDialog {
    background-color: #0d1117;
}
"""

# Color definitions for signal indicators
COLORS = {
    'bullish': '#238636',      # Green for buy signals
    'bearish': '#da3633',      # Red for sell signals
    'neutral': '#8b949e',      # Gray for neutral
    'warning': '#d29922',      # Yellow/Orange for warning
    'info': '#58a6ff',         # Blue for info
    'profit': '#3fb950',       # Bright green for profit
    'loss': '#f85149',         # Bright red for loss
    'gold': '#ffd700',         # Gold color
    'primary': '#1f6feb',      # Primary blue
    'success': '#238636',      # Success green
}

# Font sizes
FONTS = {
    'title': '14pt',
    'heading': '12pt',
    'normal': '10pt',
    'small': '9pt',
    'tiny': '8pt',
}
